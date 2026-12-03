from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[2]/'claude_shared/gates/run_gates.py'),run_name='__main__')
