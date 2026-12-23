"""backup.py: fresh copy of everything the install replaces -> work/before_install/, every copy compared with its original. Refuses to overwrite an older backup.
Old source GLB, old cooked GLB with the textures it names, both actors.yml (only for a diff: other agents change these files too, never put them back whole; restore.py puts back our rows)."""
import hashlib, json, shutil, struct, sys
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); B = R / 'level_generation/creatures/mm8_m620_opus/work/before_install'
if B.exists(): sys.exit(f'{B} exists: look at it first, make the new one beside it by hand')
M = R / 'assets_dev/worlds/mm8/models'; b = (M / 'mm8_m620.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n])
files = {'source/mm8_m620.glb': R / 'assets_source/worlds/mm8/models/mm8_m620.glb', 'cooked/mm8_m620.glb': M / 'mm8_m620.glb',
         'actors_mm8.yml': M / 'actors.yml', 'actors_xeen.yml': R / 'assets_dev/worlds/xeen/models/actors.yml'}
for i in d['images']: files['cooked/' + i['uri']] = M / i['uri']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); sums = {}
for name, p in files.items():
    q = B / name; q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, q); sums[name] = sha(q); assert sums[name] == sha(p), f'{name} differs'
(B / 'sha256.json').write_text(json.dumps({k: dict(sha256=v, original=str(files[k])) for k, v in sums.items()}, indent=1))
print(f'BACKUP {len(files)} files, all equal to their originals, {sum(p.stat().st_size for p in B.rglob("*") if p.is_file()) / 1e6:.1f} MB')
