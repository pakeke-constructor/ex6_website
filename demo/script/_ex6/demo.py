import ex6
from ex6 import Context
from _ex6 import models
from _ex6.provider_openrouter import invoke_openrouter

POEM = """\
Two modes, one quiet screen,
insert to write, escape to clean.
hjkl, the fingers stay,
the mouse forgotten, far away.

A dot repeats what came before,
a count, a motion, nothing more.
And when at last the work is through:
:wq"""


def setup(app: ex6.App):
    messages = [
        ex6.Message("system", "You are a helpful assistant."),
        ex6.Message("user", "write a short poem about vim. plain text, no title."),
        ex6.Message("assistant", POEM),
    ]
    ctx = Context(app, "opus", model=models.OPUS_LATEST, reasoning="low", messages=messages, invoke_llm=invoke_openrouter)
    app.tui.add_context(ctx)
    app.tui.current = app.tui.favorite = ctx
