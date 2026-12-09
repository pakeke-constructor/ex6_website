import ex6
from ex6 import Context
from _ex6.agents import READ, WRITE, SHELL, SUBAGENTS
from _ex6.tools import ENV_PROMPT
from _ex6.provider_openrouter import invoke_openrouter

SYSTEM = ex6.Message("system", """\
You are a coding agent in a small python repo. Be terse: plain text, no markdown headers.
Do the task directly, check your work (tests: `py -m unittest -q`), then reply in 1-3 lines.""", overview="system")

AGENTS = [
    ("opus", "anthropic/claude-opus-5.5"),
    ("sonnet", "anthropic/claude-sonnet-5.5"),
    ("sol", "openai/gpt-6.2-sol"),
    ("gemini", "google/gemini-3.8-flash"),
]


def setup(app: ex6.App):
    tools = READ + WRITE + SHELL + SUBAGENTS
    for name, model in AGENTS:
        ctx = Context(app, name, model=model, reasoning="low", messages=[SYSTEM.with_tools(tools), ENV_PROMPT], invoke_llm=invoke_openrouter)
        ctx.yolo = True
        app.tui.add_context(ctx)
    app.tui.current = app.tui.favorite = app.tui.contexts[0]
