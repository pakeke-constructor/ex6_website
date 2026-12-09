# Regenerates media/ from tapes/*.tape. Repeatable: every run starts from a fresh copy of the demo and overwrites its outputs.
#   py tapes/record.py                 all tapes
#   py tapes/record.py pong doom       just these (other demos' copies are untouched, so it's safe to run in parallel)
#   --keep-frames                      keep tapes/_frames/<name>/ for inspection
#
# Per tape <name>:
# 1. copies demo/<demo>/ to %TEMP%/ex6-demo/<demo>/ (outside any repo) + git init. <demo> = the dir the tape cd's into.
#    If demo/<demo>.patch exists: commit, then apply it (uncommitted changes, eg for `git diff`).
#    Tapes that run claude-code also get %TEMP%/ex6-demo/claude-clean: stock config (no CLAUDE.md, plugins, statusline,
#    synced skills), with only the current OAuth access token (no refresh token, so your real login is never rotated).
# 2. vhs tapes/<name>.tape. Every tape writes raw PNG frames to tapes/_frames/<name>/.
# 3. tapes with `Screenshot media/<name>.png`: that png is the output. Others: frames -> media/<name>.webm, encoded
#    near-lossless (VHS's own webm is soft).
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parent.parent
DEMO = Path(tempfile.gettempdir()) / "ex6-demo"
BG = (23, 23, 23)  # VHS default theme background
SPEED = {"doom": 2}  # playback speed-up
LOOP = {"script-result"}  # rainbow hue is periodic: cut where the last frame matches the first, for a seamless loop


def setup_demo(demo):
    dst = DEMO / demo
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(ROOT / "demo" / demo, dst, ignore=shutil.ignore_patterns("__pycache__"))
    git = lambda *args: subprocess.run(["git", "-c", "user.name=demo", "-c", "user.email=demo@ex6", *args], cwd=dst, check=True)
    git("init", "-q")
    patch = ROOT / f"demo/{demo}.patch"
    if patch.exists():  # uncommitted work for the demo to show
        git("add", "-A")
        git("commit", "-qm", "init")
        git("apply", str(patch))


def setup_claude():
    clean = DEMO / "claude-clean"
    shutil.rmtree(clean, ignore_errors=True)
    clean.mkdir(parents=True)
    creds = json.loads((Path.home() / ".claude" / ".credentials.json").read_text())
    oauth = creds["claudeAiOauth"]
    oauth.pop("refreshToken", None)
    oauth.pop("refreshTokenExpiresAt", None)
    mins = (oauth["expiresAt"] / 1000 - time.time()) / 60
    assert mins > 15, f"access token expires in {mins:.0f} min; run `claude` once to refresh it, then re-run"
    (clean / ".credentials.json").write_text(json.dumps(creds))
    version = subprocess.run("claude --version", shell=True, capture_output=True, text=True).stdout.split()[0]
    (clean / ".claude.json").write_text(json.dumps({
        "hasCompletedOnboarding": True,
        "lastOnboardingVersion": version,
        "lastReleaseNotesSeen": version,
        "theme": "dark",
        "projects": {p.as_posix(): {"hasTrustDialogAccepted": True} for p in DEMO.iterdir() if p.is_dir()},
    }))
    # no account-synced claude.ai skills/plugins (tapes also set ENABLE_CLAUDEAI_MCP_SERVERS=false for connectors)
    (clean / "settings.json").write_text(json.dumps({
        "syncClaudeAiSkills": False,
        "syncClaudeAiPlugins": False,
        "permissions": {"defaultMode": "default"},
    }))


def frame(frames, size, pad, i):
    im = Image.new("RGB", size, BG)
    im.paste(Image.open(frames / f"frame-text-{i:05d}.png").convert("RGB"), (pad, pad))
    cursor = Image.open(frames / f"frame-cursor-{i:05d}.png").convert("RGBA")
    im.paste(cursor, (pad, pad), cursor)
    return im


def frame_bytes(*args):
    return frame(*args).tobytes()


def diff(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)


def encode(name, tape, frames):
    setting = lambda key: int(re.search(rf"^Set {key} (\d+)", tape, re.M)[1])
    size, pad, fps = (setting("Width"), setting("Height")), setting("Padding"), setting("Framerate")
    get = partial(frame, frames, size, pad)
    n = len(list(frames.glob("frame-text-*.png")))
    start, end = 1, n + 1
    if name in LOOP:
        start = fps  # skip the first second (startup)
        first = get(start).reduce(4)
        end = min(range(start + 3 * fps, n + 1), key=lambda i: diff(first, get(i).reduce(4)))  # frame `end` ~= `start`
    out = ROOT / f"media/{name}.webm"
    ffmpeg = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps * SPEED.get(name, 1)), "-i", "-",
        "-r", str(fps), "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-crf", "8", "-b:v", "0",
        "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-an", str(out),
    ], stdin=subprocess.PIPE)
    with ProcessPoolExecutor() as pool:
        for data in pool.map(partial(frame_bytes, frames, size, pad), range(start, end), chunksize=8):
            ffmpeg.stdin.write(data)
    ffmpeg.stdin.close()
    assert ffmpeg.wait() == 0
    return f"frames {start}..{end - 1} of {n}, {(end - start) / fps / SPEED.get(name, 1):.1f}s, {out.stat().st_size / 1e6:.1f} MB"


def crop_cc_notices(png):
    # cut claude-code's startup notices (server-fed, can't be disabled) between the header and the prompt
    header_end = 177  # px: logo/version header + one blank row, at FontSize 30 / Padding 20
    im = Image.open(png).convert("RGB")
    w, h = im.size
    bg = im.getpixel((w // 2, h // 2))
    # the submitted prompt is the first full-width highlight bar below the header
    x = w - 60
    bar = next(y for y in range(header_end, h) if im.getpixel((x, y)) != bg and all(im.getpixel((x, y + i)) == im.getpixel((x, y)) for i in range(20)))
    if bar > header_end:
        out = Image.new("RGB", (w, h), bg)
        out.paste(im.crop((0, 0, w, header_end)), (0, 0))
        out.paste(im.crop((0, bar, w, h - 200)), (0, header_end))  # transcript moves up
        out.paste(im.crop((0, h - 200, w, h)), (0, h - 200))  # input box stays at the bottom
        out.save(png)
    return f"cut {bar - header_end}px of notices"


def record(name):
    tape_path = ROOT / f"tapes/{name}.tape"
    tape = tape_path.read_text() + (ROOT / "tapes/_settings.tape").read_text()
    demo = re.search(r"cd /d %TEMP%\\ex6-demo\\(\w+)", tape)[1]
    frames = ROOT / f"tapes/_frames/{name}"
    assert f"Output tapes/_frames/{name}/" in tape, f"{name}.tape must have: Output tapes/_frames/{name}/"
    shutil.rmtree(frames, ignore_errors=True)
    frames.parent.mkdir(exist_ok=True)  # vhs only creates the last path component
    setup_demo(demo)
    if "CLAUDE_CONFIG_DIR" in tape:
        setup_claude()
    subprocess.run(["vhs", str(tape_path.relative_to(ROOT))], cwd=ROOT, check=True)

    png = ROOT / f"media/{name}.png"
    if f"Screenshot media/{name}.png" in tape:
        info = crop_cc_notices(png) if name == "explicit-cc" else "screenshot"
        out = png
    else:
        info = encode(name, tape, frames)
        out = ROOT / f"media/{name}.webm"
    if "--keep-frames" not in sys.argv:
        shutil.rmtree(frames)
    print(f"{out.relative_to(ROOT)}: {info}")


if __name__ == "__main__":
    os.environ["PATH"] = r"C:\_INSTALLS\vhs" + os.pathsep + os.environ["PATH"]
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in names or sorted(p.stem for p in (ROOT / "tapes").glob("*.tape") if not p.stem.startswith("_")):
        record(name)
