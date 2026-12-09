# One command for media/subagents.webm: fresh demo copy, record, done. Deterministic (scripted LLM in demo/agents/_ex6/demo.py).
#   py tapes/agents-sub.py
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ["PATH"] = r"C:\_INSTALLS\vhs" + os.pathsep + os.environ["PATH"]
subprocess.run([sys.executable, "tapes/setup.py", "agents"], cwd=ROOT, check=True)
subprocess.run(["vhs", "tapes/agents-sub.tape"], cwd=ROOT, check=True)
