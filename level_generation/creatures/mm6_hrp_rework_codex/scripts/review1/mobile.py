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
maps=json.loads((p/'review/game/root_after.json').read_text())
hashes={name:hashlib.sha256((overlay/name).read_bytes()).hexdigest() for name in maps if name.endswith('.oytex')}
assert hashes
(p/'review/review1/android-maps.json').write_text(json.dumps(hashes,indent=2))
