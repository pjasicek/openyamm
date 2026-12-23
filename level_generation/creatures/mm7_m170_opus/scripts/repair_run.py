"""lod_repair_claude/scripts/repair.py with build_far.py and unwrap_far.py in place of build_lods.py and unwrap_lods.py (same arguments)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts'))
import repair
plain = repair.run
def run(command, *a, **k): return plain([P / 'scripts/build_far.py' if str(c).endswith('/build_lods.py') else P / 'scripts/unwrap_far.py' if str(c).endswith('/unwrap_lods.py') else c for c in command], *a, **k)
repair.run = run; repair.main()
