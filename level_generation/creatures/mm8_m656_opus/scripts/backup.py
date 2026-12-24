"""backup.py: the installed mercenary (source, cooked model with its textures, actors.yml) -> work/before_install/, once; then verifies the copy. backup.py restore puts model and rows back."""
import json, os, shutil, struct, sys, hashlib, re
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); O = R / 'level_generation/creatures/mm8_m656_opus/work/before_install'
M = ['mm8_m656', 'mm8_m656_sword', 'mm8_m656_scabbard']; G = [f'{d}/worlds/mm8/models/{m}.glb' for d in ('assets_source', 'assets_dev') for m in M]; Y = 'assets_dev/worlds/mm8/models/actors.yml'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def put(src, dst): dst.parent.mkdir(parents=True, exist_ok=True); t = dst.with_name(dst.name + '.tmpB'); shutil.copy2(src, t); os.replace(t, dst)
def blocks(s): return re.split(r'(?m)^(?=- descriptor: )', s)
mine = lambda b: re.match(r'- descriptor: Human Mercenary [ABC]\n', b)
if 'restore' in sys.argv:
    for f in json.loads((O / 'list.json').read_text()):
        if f != Y: put(O / f, R / f)
    old = {b.split('\n')[0]: b for b in blocks((O / Y).read_text()) if mine(b)}; new = blocks((R / Y).read_text()); assert len(old) == 3
    t = R / (Y + '.tmpB'); t.write_text(''.join(old[b.split('\n')[0]] if mine(b) else b for b in new)); os.replace(t, R / Y); print('restored'); sys.exit()
if not O.exists():
    tex = []
    for g in G[3:]: b = (R / g).read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); tex += [os.path.normpath('assets_dev/worlds/mm8/models/' + i['uri']) for i in d.get('images', []) if 'uri' in i]
    L = sorted(set(G + [Y] + tex)); [put(R / f, O / f) for f in L]; (O / 'list.json').write_text(json.dumps(L, indent=1))
L = json.loads((O / 'list.json').read_text()); assert all(sha(O / f) == sha(R / f) for f in L), 'installed files differ from the backup'; print('backup ok', len(L), 'files')
