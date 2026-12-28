"""Replace selected hard links atomically, before opening the private tree for use."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]/'work/claude/private_game/assets'
for p in root.rglob('*'):
    if p.is_file() and (p.suffix in ('.lua','.txt','.yml') or p.name.startswith('mm7_m470')):
        dest=p.with_suffix(p.suffix+'.priv')
        assert not dest.exists() and not p.is_symlink()
        shutil.copy2(p,dest)
        dest.replace(p)
        assert p.stat().st_nlink==1
