# Prepares %TEMP%/ex6-demo for recording. Run before `vhs`: py tapes/setup.py [demo ...]
# - copies demo/<name>/ to ex6-demo/<name>/ (outside any repo) + git init. Default: all demos.
#   Pass names to only reset those (safe while other demos are recording).
# - writes ex6-demo/claude-clean: stock claude-code config (no CLAUDE.md, plugins, statusline, synced skills).
#   Copies only the current OAuth access token (no refresh token, so your real login is never rotated).
#   Re-run when the token expires.
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = Path(tempfile.gettempdir()) / "ex6-demo"

names = sys.argv[1:] or [p.name for p in (ROOT / "demo").iterdir() if p.is_dir()]
for name in names:
    dst = DEMO / name
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(ROOT / "demo" / name, dst)
    subprocess.run(["git", "init", "-q"], cwd=dst, check=True)

clean = DEMO / "claude-clean"
clean.mkdir(parents=True, exist_ok=True)

creds = json.loads((Path.home() / ".claude" / ".credentials.json").read_text())
oauth = creds["claudeAiOauth"]
oauth.pop("refreshToken", None)
oauth.pop("refreshTokenExpiresAt", None)
mins = (oauth["expiresAt"] / 1000 - time.time()) / 60
assert mins > 15, f"access token expires in {mins:.0f} min; run `claude` once to refresh it, then re-run"
(clean / ".credentials.json").write_text(json.dumps(creds))

all_demos = [p for p in DEMO.iterdir() if p.is_dir() and p.name != "claude-clean"]
version = subprocess.run("claude --version", shell=True, capture_output=True, text=True).stdout.split()[0]
(clean / ".claude.json").write_text(json.dumps({
    "hasCompletedOnboarding": True,
    "lastOnboardingVersion": version,
    "lastReleaseNotesSeen": version,
    "theme": "dark",
    "projects": {p.as_posix(): {"hasTrustDialogAccepted": True} for p in all_demos},
}))
# no account-synced claude.ai skills/plugins (tapes also set ENABLE_CLAUDEAI_MCP_SERVERS=false for connectors)
(clean / "settings.json").write_text(json.dumps({
    "syncClaudeAiSkills": False,
    "syncClaudeAiPlugins": False,
    "permissions": {"defaultMode": "default"},
}))
print(f"ready: {DEMO} {names} (token valid {mins:.0f} min)")
