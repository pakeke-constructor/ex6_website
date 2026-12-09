import functools, itertools, random, time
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


# Spoofed earlier history, so agents aren't blank: past chats about the same todo repo, mostly edit_file calls.
PAST_PROMPTS = [
    "make `done` validate the index", "add a `--json` flag to list", "rename `show` to `render`", "add due dates to items",
    "make save atomic", "add an `undo` command", "sort done items last", "add `edit <n> <text>`", "add priorities (high/low)",
    "close the file handles in store.py", "write tests for show()", "colour done items green", "support a TODO_PATH env var",
    "add `clear` to drop done items", "fix the failing test", "add type hints everywhere", "make `add` reject empty text",
]
PAST_REPLIES = [
    "Done. Tests pass.", "Done: 3 files changed, all tests green.", "Added, plus a test for it.", "Fixed. `py -m unittest -q` passes.",
    "Done. Also tidied `main`'s arg parsing.", "Implemented; README updated too.", "Done, behaviour unchanged otherwise.",
]
PAST_NOTES = ["", "", "", "Reading the code first.", "Small change.", "Now the tests.", "Fixing that.", "Checking callers.", "One more spot."]
EDITS = [
    ("todo.py", "def done(items, n):\n    items[n][\"done\"] = True",
     "def done(items, n):\n    if not 0 <= n < len(items):\n        raise SystemExit(f\"no item {n}\")\n    items[n][\"done\"] = True"),
    ("todo.py", "    elif cmd == \"done\":\n        done(items, int(argv[2]))",
     "    elif cmd == \"done\":\n        done(items, int(argv[2]))\n    elif cmd == \"rm\":\n        items.pop(int(argv[2]))\n    elif cmd == \"clear\":\n        items[:] = [i for i in items if not i[\"done\"]]"),
    ("todo.py", "def add(items, text):\n    items.append({\"text\": text, \"done\": False})",
     "def add(items, text, due=None, prio=\"low\"):\n    if not text.strip():\n        raise SystemExit(\"empty todo\")\n    items.append({\"text\": text, \"done\": False, \"due\": due, \"prio\": prio})"),
    ("todo.py", "        mark = \"x\" if item[\"done\"] else \" \"", "        mark = GREEN + \"x\" + RESET if item[\"done\"] else \" \""),
    ("todo.py", "def show(items):", "def render(items):"),
    ("todo.py", "import sys\n", "import json\nimport sys\n\nGREEN, RESET = \"\\033[32m\", \"\\033[0m\"\n"),
    ("store.py", "PATH = \"todo.json\"", "PATH = os.environ.get(\"TODO_PATH\", \"todo.json\")"),
    ("store.py", "    return json.load(open(PATH))", "    with open(PATH) as f:\n        return json.load(f)"),
    ("store.py", "def save(items):\n    json.dump(items, open(PATH, \"w\"))",
     "def save(items):\n    tmp = PATH + \".tmp\"\n    with open(tmp, \"w\") as f:\n        json.dump(items, f, indent=2)\n    os.replace(tmp, PATH)"),
    ("test_todo.py", "        done(items, 1)\n        self.assertTrue(items[0][\"done\"])", "        done(items, 1)\n        self.assertTrue(items[1][\"done\"])"),
    ("test_todo.py", "if __name__ == \"__main__\":",
     "    def test_clear_drops_done(self):\n        items = [{\"text\": \"a\", \"done\": True}, {\"text\": \"b\", \"done\": False}]\n        clear(items)\n        self.assertEqual([i[\"text\"] for i in items], [\"b\"])\n\n\nif __name__ == \"__main__\":"),
    ("test_todo.py", "from todo import add, done", "from todo import add, clear, done, render"),
]
BASH = [
    ("py -m unittest -q", "----------------------------------------------------------------------\nRan 4 tests in 0.003s\n\nOK"),
    ("py -m unittest -q", "F.\n======================================================================\nFAIL: test_done_is_one_based\n----------------------------------------------------------------------\nRan 2 tests in 0.002s\n\nFAILED (failures=1)"),
    ("git diff --stat", " store.py | 9 ++++++---\n todo.py  | 6 ++++--\n 2 files changed, 11 insertions(+), 4 deletions(-)"),
    ("py todo.py add buy milk", "0. [ ] buy milk"),
    ("git status --short", " M todo.py\n M test_todo.py"),
]


def fake_history(rng, exchanges):
    msgs, ids = [], itertools.count()

    def step():
        kind = rng.choices(["edit_file", "read_file", "bash", "search"], [6, 2, 2, 1])[0]
        if kind == "edit_file":
            f, s, r = rng.choice(EDITS)
            args, result = {"file": f, "search": s, "replace": r}, f"Updated {f}"
        elif kind == "read_file":
            f = rng.choice(["todo.py", "store.py", "test_todo.py"])
            args, result = {"path": f}, open(f).read()
        elif kind == "bash":
            cmd, result = rng.choice(BASH)
            args = {"command": cmd}
        else:
            pat = rng.choice(["done", "PATH", "save", "items"])
            args, result = {"pattern": pat, "file_glob": "**/*.py"}, f"todo.py:\n 10: {pat}"
        return {"id": f"past-{next(ids)}", "name": kind, "args": args}, result

    for _ in range(exchanges):
        msgs.append(ex6.Message("user", rng.choice(PAST_PROMPTS)))
        for _ in range(rng.randint(2, 5)):
            calls = list({repr(c["args"]): (c, r) for c, r in (step() for _ in range(rng.choice([1, 1, 2, 3])))}.values())
            msgs.append(ex6.Message("assistant", rng.choice(PAST_NOTES), tool_calls=[c for c, _ in calls]))
            msgs += [ex6.Message("tool", r, tool_call_id=c["id"]) for c, r in calls]
        msgs.append(ex6.Message("assistant", rng.choice(PAST_REPLIES)))
    return msgs


# each agent's context is a fixed random 0-100k: spoofed history above, padded with an invisible base. Subagents inherit the base (ctx.data is copied on fork).
_sizes = random.Random(6)
_history = random.Random(1)
_token_count = Context.token_count
Context.token_count = lambda self: self.data.get("demo:base_tokens", 0) + _token_count(self)


def setup(app: ex6.App):
    tools = READ + WRITE + SHELL + [subagent]

    def agent(name, model, history=()):
        size = _sizes.randrange(100_000)
        c = Context(app, name, model=model, reasoning="low", invoke_llm=invoke_scripted,
                    messages=[SYSTEM.with_tools(tools), ENV_PROMPT, *fake_history(_history, 2 + size // 10_000), *history])
        c.data["demo:base_tokens"] = max(0, size - _token_count(c))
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
