import threading, time
import ex6
from ex6 import Context, LLMResult, ResponseChunk

# Scripted LLM: no network. /allstar spawns one agent per word, each says its word.

WORDS = ["somebody", "once", "told", "me", "the", "world", "was", "gonna", "roll", "me"]
IDLE = {
    "OPUS": "anthropic/claude-opus-5.5",
    "SONNET": "anthropic/claude-sonnet-5",
    "SOL": "openai/gpt-sol",
    "GLM": "z-ai/glm-5.3",
    "GEMINI": "google/gemini-3.5-pro",
    "KIMI": "moonshotai/kimi-k3",
}


def invoke_scripted(ctx):
    time.sleep(0.6)
    yield ResponseChunk("text", ctx.name)
    yield LLMResult()


def agent(app, name, model):
    c = Context(app, name, model=model, reasoning="low", invoke_llm=invoke_scripted,
                messages=[ex6.Message("system", "You are a helpful assistant.")])
    return app.tui.add_context(c)


@ex6.command
def allstar(tui):
    'Spawn an agent per word.'
    def spawn():
        for word in WORDS:
            c = agent(tui.app, word, "anthropic/claude-opus-5.5")
            tui.current = c
            c.invoke("say your name")
            time.sleep(0.9)
    threading.Thread(target=spawn, daemon=True).start()


def setup(app: ex6.App):
    for name, model in IDLE.items():
        agent(app, name, model)
    app.tui.current = app.tui.favorite = app.tui.contexts[0]
