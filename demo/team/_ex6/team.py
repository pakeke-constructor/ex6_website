import ex6
from _ex6.models import OPUS_LATEST, SOL_LATEST

# 2 models x 2 roles = 4 agents, on boot.

WRITER = ex6.Message("system", "You write code. Keep it simple.")
REVIEWER = ex6.Message("system", "You review code. Be brutal.")

MODELS = {"opus": OPUS_LATEST, "sol": SOL_LATEST}
ROLES = {"writer": WRITER, "reviewer": REVIEWER}

def setup(app):
    for name, model in MODELS.items():
        for role, prompt in ROLES.items():
            ctx = ex6.Context(app, f"{name}-{role}", model, messages=[prompt])
            app.tui.add_context(ctx)
