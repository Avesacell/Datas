import subprocess
import sys
from pathlib import Path

for script in sorted(Path(__file__).resolve().parent.glob("0*/analysis.py")):
    print(f"Running {script.parent.name}", flush=True)
    subprocess.run([sys.executable, str(script)], check=True)
