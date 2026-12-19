"""One-time snapshot of the stage 2 review and its measurement inputs."""
from pathlib import Path
import shutil
p=Path(__file__).resolve().parents[1]
r,w=p/'review',p/'work'
a,b=r/'before_2b',w/'before_2b'
if not a.exists():
    shutil.copytree(p/'scripts',b/'scripts')
    for f in w.iterdir():
        if f.suffix in ('.glb','.blend','.npz','.json','.npy'):shutil.copy2(f,b/f.name)
    a.mkdir()
    for f in r.iterdir():
        if f.name in ['videos','strips'] or f.suffix in ('.png','.csv','.json','.txt'):f.rename(a/f.name)
assert (a/'rig_gate.json').is_file() and (b/'candidate.glb').is_file()
