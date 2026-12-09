import random

import ex6
from ex6 import Context
from _ex6 import models
from _ex6.provider_openrouter import invoke_openrouter


def setup(app: ex6.App):
    random.seed(0)  # same serves every recording
    system = ex6.Message("system", "You are a helpful assistant.")
    ctx = Context(app, "opus", model=models.OPUS_LATEST, reasoning="low", messages=[system], invoke_llm=invoke_openrouter)
    app.tui.add_context(ctx)
    app.tui.current = app.tui.favorite = ctx
