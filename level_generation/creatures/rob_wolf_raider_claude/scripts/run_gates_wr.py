"""Run the shared gate runner (claude_shared/gates/run_gates.py) inside this project's B.sh Blender (lease, project
lock, heavy slot). Args after --: as run_gates.py (<glb> --config <json> --out <dir>)."""
import runpy
import sys
from pathlib import Path

G = Path(__file__).resolve().parents[2] / 'claude_shared' / 'gates'
sys.path.insert(0, str(G))
runpy.run_path(str(G / 'run_gates.py'), run_name='__main__')
