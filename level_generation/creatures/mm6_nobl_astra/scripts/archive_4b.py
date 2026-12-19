"""Preserve the accepted local files and previous review once, before grading."""
import shutil
from pathlib import Path
p=Path(__file__).resolve().parents[1]
w=p/'work/before_4b'
r=p/'review/before_4b'
for f in (p/'export').glob('*.glb'):
    assert f.read_bytes()==(p.parents[2]/'assets_source/worlds/mm6/models'/f.name.replace('_astra','')).read_bytes()
w.mkdir()
r.mkdir()
for name in ['scripts','textures','export']:
    shutil.copytree(p/name,w/name)
for name in ['s4','lods']:
    shutil.copytree(r.parent/name,r/name)
for f in r.parent.glob('*.png'):
    shutil.copy2(f,r/f.name)
for f in (r.parent/'viewer').glob('*.png'):
    (r/'viewer').mkdir(exist_ok=True)
    shutil.copy2(f,r/'viewer'/f.name)
shutil.copy2(r.parent/'STAGE4_REPORT.md',r)
assert (r/'head_pairs.png').exists()
