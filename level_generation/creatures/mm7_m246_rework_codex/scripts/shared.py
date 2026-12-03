from pathlib import Path
import runpy
shared=Path(__file__).resolve().parents[2]/'claude_shared/gates/run_gates.py'
runpy.run_path(str(shared),run_name='__main__')
