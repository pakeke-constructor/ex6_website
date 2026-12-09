# With ex6, you define every agent you use.
# There is no "default-agent". You must be explicit about everything.

from ex6 import Context, Message
from _ex6.models import OPUS_LATEST, SOL_LATEST
# (_ex6 folder is the plugins folder)

WRITER = Message("system", "You write code. Keep it simple.")
REVIEWER = Message("system", "You review code. Be brutal.")

def setup(app):
    t = app.tui
    t.add_context(Context(app, "opus-writer", OPUS_LATEST, messages=[WRITER]))
    t.add_context(Context(app, "opus-reviewer", OPUS_LATEST, messages=[REVIEWER]))
    t.add_context(Context(app, "sol-writer", SOL_LATEST, messages=[WRITER]))
    t.add_context(Context(app, "sol-reviewer", SOL_LATEST, messages=[REVIEWER]))
