import functools, itertools, time
from types import SimpleNamespace
import ex6
from ex6 import Context, LLMResult, ResponseChunk
from _ex6 import tools as T
from _ex6.agents import READ, WRITE, SHELL
from _ex6.tools import ENV_PROMPT

# Scripted LLM: every run plays the same turns (tools still run for real), so the recording is repeatable.

SYSTEM = ex6.Message("system", """\
You are a coding agent in a small python repo. Be terse: plain text, no markdown headers.
Do the task directly, check your work (tests: `py -m unittest -q`), then reply in 1-3 lines.""", overview="system")

TASKS = {
    "todo.py": "Review todo.py for bugs. Reply with a short list.",
    "store.py": "Review store.py for bugs. Reply with a short list.",
    "test_todo.py": "Review test_todo.py for bugs. Run the tests. Reply with a short list.",
}

# per file: (delay, tool_name, args) turns, then (delay, final reply). Timed so the subagents are still busy while j/k inspects them.
SUB_SCRIPT = {
    "todo.py": [
        (1.5, "read_file", {"path": "todo.py"}),
        (2.0, "search", {"pattern": "done", "file_glob": "**/*.py"}),
        (5.5, "- `done` crashes on a bad or missing index\n- `main` re-saves on plain `list`"),
    ],
    "store.py": [
        (2.5, "read_file", {"path": "store.py"}),
        (4.0, "search", {"pattern": "PATH", "file_glob": "**/*.py"}),
        (3.0, "- `save` isn't atomic: a crash corrupts todo.json\n- files are never closed\n- PATH is relative to cwd"),
    ],
    "test_todo.py": [
        (2.0, "read_file", {"path": "test_todo.py"}),
        (3.0, "bash", {"command": "py -m unittest -q"}),
        (3.0, "- `test_done_is_one_based` fails: `done` is 0-based\n- no tests for store.py"),
    ],
}

MAIN_REPLY = """\
3 reviewers done:
- test_todo.py: `test_done_is_one_based` fails, `done` is 0-based
- store.py: `save` isn't atomic, files never closed
- todo.py: `done` crashes on a bad index"""


README = """\
# todo

Tiny todo list, stored in todo.json.

    py todo.py add buy milk
    py todo.py done 0
    py todo.py

Tests: `py -m unittest -q`
"""

# other top-level agents, started together with opus. name: (model, prompt, steps)
AGENTS = {
    "kimi_K3": ("moonshotai/kimi-k3", "write a short README for this repo", [
        (2.5, "glob", {"pattern": "*.py"}),
        (3.0, "read_headers", {"file": "todo.py"}),
        (4.0, "write_file", {"file": "README.md", "content": README}),
        (4.0, "Wrote README.md: usage + how to run the tests."),
    ]),
}

# idle agents: a finished chat from earlier, never invoked. name: (model, prompt, reply)
IDLE = {
    "gpt_SOL": ("openai/gpt-sol", "add a `rm <n>` command to todo.py", "Added `rm <n>`: `py todo.py rm 0` removes the first item."),
    "GLM_53": ("z-ai/glm-5.3", "write tests for store.py", "Added test_store.py: missing file + save/load roundtrip. Both pass."),
    "gemini_3": ("google/gemini-3.5-pro", "where does todo.json get written?",
                 "`store.save` writes `todo.json` relative to the current directory, "
                 "so running todo.py from another folder makes a second, empty list there."),
}
ASTRA = ("astra/astra-1", "what does this repo do?", "A tiny CLI todo list: todo.py (commands), store.py (todo.json load/save), test_todo.py (tests).")


def play(step):
    time.sleep(step[0])
    if len(step) == 2:
        yield from stream(step[1])
        yield LLMResult()
    else:
        yield call(*step[1:])


def stream(text):
    for word in text.split(" "):
        time.sleep(0.04)
        yield ResponseChunk("text", word + " ")


def turns_since_user(ctx):
    msgs = ctx.get_messages()
    i = max(n for n, m in enumerate(msgs) if m.role == "user")
    return sum(m.role == "assistant" for m in msgs[i:]), msgs[i]


def call(name, args):
    return LLMResult(tool_calls=[{"id": f"{name}-{time.time_ns()}", "name": name, "args": args}], finish_reason="tool_calls")


def invoke_scripted(ctx):
    n, user = turns_since_user(ctx)
    if "tools:subagent_depth" in ctx.data:
        f = next(f for f, task in TASKS.items() if task in str(user.content))
        yield from play(SUB_SCRIPT[f][n])
    elif ctx.name in AGENTS:
        yield from play(AGENTS[ctx.name][2][n])
    elif n == 0:
        for c in ctx.app.tui.contexts:
            if c.name in AGENTS:
                c.invoke(AGENTS[c.name][1])
        time.sleep(1.0)
        yield from stream("One reviewer per file.")
        yield LLMResult(tool_calls=[{"id": f"sub-{f}", "name": "subagent", "args": {"msg": t, "fork": False}} for f, t in TASKS.items()], finish_reason="tool_calls")
    else:
        time.sleep(1.0)
        yield from stream(MAIN_REPLY)
        yield LLMResult()


# fixed subagent ids, spawned in a fixed order (tool calls run on parallel threads; newest is listed first)
_ids = itertools.cycle(["e91", "7c2", "a3f"])
T.uuid = SimpleNamespace(uuid4=lambda: SimpleNamespace(hex=next(_ids)))


@functools.wraps(T.subagent)
def subagent(ctx, msg, fork=True):
    time.sleep(0.15 * (2 - list(TASKS.values()).index(msg)))
    return T.subagent(ctx, msg, fork)


def setup(app: ex6.App):
    tools = READ + WRITE + SHELL + [subagent]

    def agent(name, model, history=()):
        c = Context(app, name, model=model, reasoning="low", invoke_llm=invoke_scripted,
                    messages=[SYSTEM.with_tools(tools), ENV_PROMPT, *history])
        c.yolo = True
        return app.tui.add_context(c)

    def idle(name, model, prompt, reply):
        agent(name, model, [ex6.Message("user", prompt), ex6.Message("assistant", reply)]).yolo = False

    idle("ASTRA", *ASTRA)
    ctx = agent("opus", "anthropic/claude-opus-5.5")
    for name, spec in IDLE.items():
        idle(name, *spec)
    for name, (model, _, _) in AGENTS.items():
        agent(name, model)
    app.tui.current = app.tui.favorite = ctx
