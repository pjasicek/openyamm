"""Shared creature gates (claude_shared/gates/run_gates.py) inside headless Blender, for tools/run_creature_blender.sh,
which only runs scripts inside a project. Arguments after -- are run_gates.py's own, paths absolute.
Usage: tools/run_creature_blender.sh --token T <this> <body glb> --config <gates.json> --out <dir>"""
import runpy
import sys
from pathlib import Path

GATES = Path(__file__).resolve().parents[2] / 'claude_shared' / 'gates' / 'run_gates.py'
sys.argv = [str(GATES), '--'] + sys.argv[sys.argv.index('--') + 1:]
runpy.run_path(str(GATES), run_name='__main__')
