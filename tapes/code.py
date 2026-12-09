# Syntax-highlights the SRCS files into their code blocks in index.html (classes styled in style.css: .code .k etc).
#   py tapes/code.py
import builtins
import html
import io
import keyword
import re
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRCS = {"_ex6/team.py": "demo/team/_ex6/team.py", "_ex6/rainbow.py": "demo/script/_ex6/rainbow.py"}  # block title -> file
PAGE = ROOT / "index.html"
BUILTINS = set(dir(builtins))


def highlight(src):
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    off = lambda pos: starts[pos[0] - 1] + pos[1]

    spans, prev_name, deco = [], None, None
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        cls = None
        if deco is not None:
            if t.type == tokenize.NEWLINE:
                spans.append((deco, off(t.start), "d"))
                deco = None
        elif t.type == tokenize.OP and t.string == "@" and not t.line[:t.start[1]].strip():
            deco = off(t.start)
        elif t.type == tokenize.COMMENT:
            cls = "c"
        elif t.type in (tokenize.STRING, tokenize.FSTRING_START, tokenize.FSTRING_MIDDLE, tokenize.FSTRING_END):
            cls = "s"
        elif t.type == tokenize.NUMBER:
            cls = "n"
        elif t.type == tokenize.NAME:
            if keyword.iskeyword(t.string):
                cls = "k"
            elif prev_name in ("def", "class"):
                cls = "f"
            elif t.string in BUILTINS:
                cls = "b"
        if cls:
            spans.append((off(t.start), off(t.end), cls))
        prev_name = t.string if t.type == tokenize.NAME else None

    out, i = [], 0
    for a, b, cls in spans:
        out.append(html.escape(src[i:a], quote=False))
        out.append(f'<i class="{cls}">{html.escape(src[a:b], quote=False)}</i>')
        i = b
    out.append(html.escape(src[i:], quote=False))
    return "".join(out).rstrip("\n")


page = new = PAGE.read_text(encoding="utf-8")
for title, src in SRCS.items():
    code = highlight((ROOT / src).read_text(encoding="utf-8"))
    new, n = re.subn(rf'(<span class="title">{re.escape(title)}</span><pre class="screen code">).*?(</pre>)',
                     lambda m: m[1] + code + m[2], new, flags=re.S)
    assert n == 1, f"{title} code block not found in index.html"
PAGE.write_bytes(new.encode("utf-8"))
print("updated" if new != page else "unchanged")
