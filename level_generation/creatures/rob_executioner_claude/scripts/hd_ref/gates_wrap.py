"""Runs the shared numeric gates (claude_shared/gates/run_gates.py) inside this project's headless Blender wrapper
(tools/run_creature_blender.sh via scripts/B.sh), unchanged. Args as run_gates.py: <glb> --config <json> --out <dir>"""
import runpy, sys
from pathlib import Path
gates = Path(__file__).resolve().parents[2] / 'claude_shared' / 'gates' / 'run_gates.py'
sys.path.insert(0, str(gates.parent))
runpy.run_path(str(gates), run_name='__main__')
