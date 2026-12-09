# One command for media/script-result.webm: fresh demo copy, record raw PNG frames with VHS, encode them ourselves.
# The rainbow hue cycles every 2s, so we cut the clip where the last frame matches the first: seamless loop.
#   py tapes/script-result.py   [--keep-frames]
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parent.parent
TAPE = ROOT / "tapes/script-result.tape"
FRAMES = ROOT / "tapes/_frames/script-result"
OUT = ROOT / "media/script-result.webm"
BG = (23, 23, 23)  # VHS default theme background

tape = TAPE.read_text()
setting = lambda name: int(re.search(rf"^Set {name} (\d+)", tape, re.M)[1])
W, H, PAD, FPS = setting("Width"), setting("Height"), setting("Padding"), setting("Framerate")


def frame(i):
    im = Image.new("RGB", (W, H), BG)
    im.paste(Image.open(FRAMES / f"frame-text-{i:05d}.png").convert("RGB"), (PAD, PAD))
    cursor = Image.open(FRAMES / f"frame-cursor-{i:05d}.png").convert("RGBA")
    im.paste(cursor, (PAD, PAD), cursor)
    return im


def diff(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)


if __name__ == "__main__":
    os.environ["PATH"] = r"C:\_INSTALLS\vhs" + os.pathsep + os.environ["PATH"]
    shutil.rmtree(FRAMES, ignore_errors=True)
    subprocess.run([sys.executable, "tapes/setup.py", "script"], cwd=ROOT, check=True)
    subprocess.run(["vhs", str(TAPE.relative_to(ROOT))], cwd=ROOT, check=True)

    n = len(list(FRAMES.glob("frame-text-*.png")))
    start = FPS  # skip the first second (startup)
    first = frame(start).reduce(4)
    end = min(range(start + 3 * FPS, n + 1), key=lambda i: diff(first, frame(i).reduce(4)))

    ffmpeg = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-crf", "8", "-b:v", "0",
        "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-an", str(OUT),
    ], stdin=subprocess.PIPE)
    for i in range(start, end):  # frame `end` ~= frame `start`, so stop just before it
        ffmpeg.stdin.write(frame(i).tobytes())
    ffmpeg.stdin.close()
    assert ffmpeg.wait() == 0
    if "--keep-frames" not in sys.argv:
        shutil.rmtree(FRAMES)
    print(f"{OUT.name}: frames {start}..{end} of {n}, {(end - start) / FPS:.1f}s, {OUT.stat().st_size / 1e6:.1f} MB")
