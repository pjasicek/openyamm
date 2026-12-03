"""Run the shared numeric gates inside the project's leased Blender process."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[2]/'claude_shared/gates/run_gates.py'),run_name='__main__')
