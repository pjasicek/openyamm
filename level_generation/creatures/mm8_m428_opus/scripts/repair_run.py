"""lod_repair_claude/scripts/repair.py with build_far.py, unwrap_far.py and transfer_far.py in place of the shared steps (same arguments)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts'))
import repair
OWN = {'build_lods.py': 'build_far.py', 'unwrap_lods.py': 'unwrap_far.py', 'transfer_textures.py': 'transfer_far.py'}; plain = repair.run
def run(command, *a, **k): return plain([P / 'scripts' / OWN[Path(str(c)).name] if Path(str(c)).name in OWN else c for c in command], *a, **k)
repair.run = run; repair.main()
