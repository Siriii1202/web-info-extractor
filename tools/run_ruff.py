"""Run the lockfile-installed Ruff from the project's virtual environment."""

import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
executable = (
    root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
)
raise SystemExit(subprocess.call([str(executable), "-m", "ruff", *sys.argv[1:]]))
