"""Run the repository's culled switch-size renderer from the leased pilot Blender wrapper."""
from pathlib import Path
import runpy
shared=Path(__file__).resolve().parents[2]/'lod_repair_claude/scripts/lod_render.py'
runpy.run_path(str(shared),run_name='__main__')
