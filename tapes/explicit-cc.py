# Regenerates media/explicit-cc.png: fresh demo + clean claude config, VHS, then cuts out
# claude-code's startup notices (server-fed, can't be disabled) between the header and the prompt.
# Usage: py tapes/explicit-cc.py
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PNG = ROOT / "media/explicit-cc.png"
HEADER_END = 177  # px: logo/version header + one blank row, at FontSize 30 / Padding 20

os.environ["PATH"] = r"C:\_INSTALLS\vhs" + os.pathsep + os.environ["PATH"]
subprocess.run([sys.executable, "tapes/setup.py", "explicit"], cwd=ROOT, check=True)
subprocess.run(["vhs", "tapes/explicit-cc.tape"], cwd=ROOT, check=True)
(ROOT / "media/explicit-cc.webm").unlink(missing_ok=True)

im = Image.open(PNG).convert("RGB")
w, h = im.size
bg = im.getpixel((w // 2, h // 2))
# the submitted prompt is the first full-width highlight bar below the header
x = w - 60
bar = next(y for y in range(HEADER_END, h) if im.getpixel((x, y)) != bg and all(im.getpixel((x, y + i)) == im.getpixel((x, y)) for i in range(20)))
cut = bar - HEADER_END
if cut:
    out = Image.new("RGB", (w, h), bg)
    out.paste(im.crop((0, 0, w, HEADER_END)), (0, 0))
    out.paste(im.crop((0, bar, w, h - 200)), (0, HEADER_END))  # transcript moves up
    out.paste(im.crop((0, h - 200, w, h)), (0, h - 200))  # input box stays at the bottom
    out.save(PNG)
print(f"{PNG.name}: cut {cut}px of notices")
