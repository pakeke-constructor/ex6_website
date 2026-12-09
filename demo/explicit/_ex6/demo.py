import ex6
from ex6 import Context
from _ex6 import models
from _ex6.provider_openrouter import invoke_openrouter


def setup(app: ex6.App):
    system = ex6.Message("system", "You are a helpful assistant.")
    ctx = Context(app, "opus", model=models.OPUS_LATEST, reasoning="low", messages=[system], invoke_llm=invoke_openrouter)
    app.tui.add_context(ctx)
    app.tui.current = app.tui.favorite = ctx


@ex6.override
def render_context_window_bar(tui, buf, ctx, x, y, bar_w):
    # stock shows "0k" under 1000 tokens; show the exact count
    ex6.render_context_window_bar(tui, buf, ctx, x, y, bar_w)
    n = ctx.token_count()
    if n >= 1000:
        return
    th = tui.app.theme
    approx = "~" if ctx.is_token_count_estimate() else ""
    used = f" {approx}{n} tokens"
    rest = f" / {ctx.max_tokens//1000}k"
    buf.puts(x + bar_w, y, used, txt_color=th.accent_alt)
    buf.puts(x + bar_w + len(used), y, rest + "      ", txt_color=th.muted)
