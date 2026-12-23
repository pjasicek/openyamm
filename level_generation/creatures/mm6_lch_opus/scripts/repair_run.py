"""lod_repair_claude/scripts/repair.py with build_far.py and transfer_far.py in place of build_lods.py and transfer_textures.py (same arguments)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts'))
import repair
plain = repair.run
MINE = {'build_lods.py': 'build_far.py', 'transfer_textures.py': 'transfer_far.py'}
def run(command, *a, **k): return plain([P / 'scripts' / MINE[Path(str(c)).name] if Path(str(c)).name in MINE and 'lod_repair' in str(c) else c for c in command], *a, **k)
repair.run = run; repair.main()
