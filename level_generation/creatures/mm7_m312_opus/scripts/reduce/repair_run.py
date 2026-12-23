"""lod_repair_claude/scripts/repair.py with build_far.py, unwrap_far.py and transfer_far.py in place of the shared steps (same arguments)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts'))
import repair
plain = repair.run
def run(command, *a, **k): return plain([P / 'scripts/reduce/build_far.py' if str(c).endswith('/build_lods.py') else P / 'scripts/unwrap_far.py' if str(c).endswith('/unwrap_lods.py') else P / 'scripts/transfer_far.py' if str(c).endswith('/transfer_textures.py') else c for c in command], *a, **k)
repair.run = run; repair.main()
