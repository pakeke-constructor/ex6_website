# One command for media/subagents.webm: fresh demo copy, record raw PNG frames with VHS, encode them ourselves.
# VHS's own webm encode is soft; compositing its text/cursor layers and encoding near-lossless keeps the text crisp.
# Deterministic (scripted LLMs in demo/agents/_ex6/demo.py).
#   py tapes/agents-sub.py   [--keep-frames]
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TAPE = ROOT / "tapes/agents-sub.tape"
FRAMES = ROOT / "tapes/_frames/subagents"
OUT = ROOT / "media/subagents.webm"
BG = (23, 23, 23)  # VHS default theme background

tape = TAPE.read_text()
setting = lambda name: int(re.search(rf"^Set {name} (\d+)", tape, re.M)[1])
W, H, PAD, FPS = setting("Width"), setting("Height"), setting("Padding"), setting("Framerate")


def frame(i):
    im = Image.new("RGB", (W, H), BG)
    im.paste(Image.open(FRAMES / f"frame-text-{i:05d}.png").convert("RGB"), (PAD, PAD))
    cursor = Image.open(FRAMES / f"frame-cursor-{i:05d}.png").convert("RGBA")
    im.paste(cursor, (PAD, PAD), cursor)
    return im.tobytes()


if __name__ == "__main__":
    os.environ["PATH"] = r"C:\_INSTALLS\vhs" + os.pathsep + os.environ["PATH"]
    shutil.rmtree(FRAMES, ignore_errors=True)
    FRAMES.parent.mkdir(exist_ok=True)  # vhs only creates the last path component
    subprocess.run([sys.executable, "tapes/setup.py", "agents"], cwd=ROOT, check=True)
    subprocess.run(["vhs", str(TAPE.relative_to(ROOT))], cwd=ROOT, check=True)

    n = len(list(FRAMES.glob("frame-text-*.png")))
    ffmpeg = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-crf", "8", "-b:v", "0",
        "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-an", str(OUT),
    ], stdin=subprocess.PIPE)
    with ProcessPoolExecutor() as pool:
        for data in pool.map(frame, range(1, n + 1), chunksize=8):
            ffmpeg.stdin.write(data)
    ffmpeg.stdin.close()
    assert ffmpeg.wait() == 0
    if "--keep-frames" not in sys.argv:
        shutil.rmtree(FRAMES.parent)
    print(f"{OUT.name}: {n} frames, {n / FPS:.1f}s, {OUT.stat().st_size / 1e6:.1f} MB")
