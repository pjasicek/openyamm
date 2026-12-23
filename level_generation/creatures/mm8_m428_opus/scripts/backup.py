"""backup.py: fresh copy of everything the install replaces -> work/before_install/, every copy compared with its original. --to=before_install_2: another folder under work/. Refuses to overwrite an older backup. verify: every backup file against its recorded sum.
Old source GLB, old cooked GLB with the textures it names, the dagger the rows use, actors.yml (only for a comparison: other agents change it too, never put it back whole; restore.py puts back our three rows)."""
import hashlib, json, shutil, struct, sys
from pathlib import Path
R = Path(__file__).resolve().parents[4]; to = [a[5:] for a in sys.argv if a.startswith('--to=')]; sys.argv = [a for a in sys.argv if not a.startswith('--to=')]; B = Path(__file__).resolve().parents[1] / 'work' / (to[0] if to else 'before_install'); M = R / 'assets_dev/worlds/mm8/models'; sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1:] == ['verify']:
    d = json.loads((B / 'sha256.json').read_text()); bad = [k for k, v in d.items() if sha(B / k) != v['sha256']]; print('backup files', len(d), 'damaged', bad, '| live files that differ now:', [k for k, v in d.items() if not Path(v['original']).exists() or sha(Path(v['original'])) != v['sha256']]); sys.exit(bool(bad))
if B.exists(): sys.exit(f'{B} exists: look at it first, make the new one beside it by hand')
b = (M / 'mm8_m428.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n])
files = {'assets_source/worlds/mm8/models/mm8_m428.glb': R / 'assets_source/worlds/mm8/models/mm8_m428.glb', 'assets_dev/worlds/mm8/models/mm8_m428.glb': M / 'mm8_m428.glb', 'assets_dev/worlds/mm8/models/mm8_m424_dagger.glb': M / 'mm8_m424_dagger.glb', 'assets_dev/worlds/mm8/models/actors.yml': M / 'actors.yml'}
for i in d['images']: files['assets_dev/worlds/mm8/models/' + i['uri']] = M / i['uri']
sums = {}
for name, p in files.items(): q = B / name; q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, q); sums[name] = sha(q); assert sums[name] == sha(p), f'{name} differs'
(B / 'sha256.json').write_text(json.dumps({k: dict(sha256=v, original=str(files[k])) for k, v in sums.items()}, indent=1)); print(f'BACKUP {len(files)} files, all equal to their originals, {sum(p.stat().st_size for p in B.rglob("*") if p.is_file()) / 1e6:.1f} MB'); print(*files, sep='\n')
