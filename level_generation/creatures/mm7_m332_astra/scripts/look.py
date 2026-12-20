"""Launch the shared Cycles check within this job's four-thread CPU budget."""
from pathlib import Path
src=Path(__file__).resolve().parents[2]/'claude_shared/look_check.py'
program=src.read_text().replace('scene.render.threads = 6','scene.render.threads = 4')
exec(compile(program,str(src),'exec'))
