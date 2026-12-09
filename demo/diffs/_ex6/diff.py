import subprocess
import ex6


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


@ex6.command
def diff(tui):
    'Uncommitted changes, one file per page. h/l to flick, ESC to close.'
    files = git("diff", "--name-only").split()
    diffs = [git("diff", "-U2", f).splitlines()[4:] for f in files]
    page = [0]

    def draw(buf, inpt, r):
        th = tui.app.theme
        if inpt.consume("l", "KEY_RIGHT"): page[0] = (page[0] + 1) % len(files)
        if inpt.consume("h", "KEY_LEFT"): page[0] = (page[0] - 1) % len(files)
        buf.fill(r, " ")
        buf.rect_line(r, txt_color=th.accent)
        x = r.x + 2
        for i, f in enumerate(files):  # tabs
            buf.puts(x, r.y, f" {f} ", txt_color=th.text if i == page[0] else th.muted,
                     bg_color=th.selection if i == page[0] else None)
            x += len(f) + 3
        body = r.shrink(2, 2)
        for y, line in enumerate(diffs[page[0]][:body.h]):
            color = {"+": th.success, "-": th.error, "@": th.accent_alt}.get(line[:1], th.text)
            bg = {"+": th.diff_add_bg, "-": th.diff_del_bg}.get(line[:1])
            if bg: buf.fill_bg(body.x, body.y + y, body.w, 1, bg)
            buf.puts(body.x, body.y + y, line[:body.w], txt_color=color, bg_color=bg)

    tui.ui_panel_stack.append(draw)
