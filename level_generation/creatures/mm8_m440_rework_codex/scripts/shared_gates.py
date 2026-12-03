"""Lease-guarded Blender entry point for the shared gates."""
from pathlib import Path
import runpy

project = Path(__file__).resolve().parents[1]
runpy.run_path(str(project.parent/'claude_shared/gates/run_gates.py'),run_name='__main__')
