"""Mount Android-cooked Harpy maps over the signed desktop root without modifying any linked file."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

p=Path(__file__).resolve().parents[2];repo=p.parents[2]
r=Path('worlds/mm6/models/mm6_hrp.glb')
root=p/'work/roots/mobile';overlay=p/'work/review1/android'
subprocess.run([sys.executable,repo/'tools/cook_models.py','--profile','android','--source',p/'work/cook_source',
                '--output',overlay,'--only',str(r)],check=True)
if not root.exists():
    root.mkdir()
    subprocess.run(['cp','-al',str(p/'work/roots/after')+'/.',root],check=True)
maps=json.loads((p/'review/game/root_after.json').read_text())
hashes={}
for name in maps:
    if name.endswith('.oytex'):
        target=root/name;tmp=target.with_suffix('.private-tmp')
        shutil.copyfile(overlay/name,tmp);tmp.replace(target)
        assert not target.samefile(p/'work/roots/after'/name)
        hashes[name]=hashlib.sha256(target.read_bytes()).hexdigest()
assert hashes
(p/'review/review1/android-maps.json').write_text(json.dumps(hashes,indent=2))
