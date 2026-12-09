import ex6
from ex6 import Context
from _ex6.agents import MAIN_SYSTEM_PROMPT, MAIN_TOOLS, OPUS, SOL
from _ex6.tools import ENV_PROMPT, AGENTS_MD


def setup(app: ex6.App):
    messages = [MAIN_SYSTEM_PROMPT.with_tools(MAIN_TOOLS), ENV_PROMPT, AGENTS_MD]
    for preset in [OPUS, SOL]:
        app.tui.add_context(Context(app, **preset, messages=messages))
    app.tui.current = app.tui.favorite = app.tui.contexts[0]
