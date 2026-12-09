import ex6
from ex6 import Context
from _ex6 import models
from _ex6.provider_openrouter import invoke_openrouter


def setup(app: ex6.App):
    messages = [
        ex6.Message("system", "You are a helpful assistant."),
        ex6.Message("user", "fix the bugs in todo.py, store.py and test_todo.py"),
        ex6.Message("assistant", "Fixed all 3 files. Tests pass. Review with /diff."),
    ]
    ctx = Context(app, "opus", model=models.OPUS_LATEST, reasoning="low", messages=messages, invoke_llm=invoke_openrouter)
    app.tui.add_context(ctx)
    app.tui.current = app.tui.favorite = ctx
