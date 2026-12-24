"""backup.py: the installed bandit (source, cooked model with its textures, his three rows) -> work/before_install/, once; then verifies the copy (of actors.yml only his rows: other rows change every day).
backup.py restore puts model and rows back; mm7_m226_sword_opus.glb then lies unused beside the old falchion, which this character never changes."""
import hashlib, json, os, re, shutil, struct, sys
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); O = R / 'level_generation/creatures/mm7_m226_opus/work/before_install'
G = ['assets_source/worlds/mm7/models/mm7_m226.glb', 'assets_dev/worlds/mm7/models/mm7_m226.glb']; Y = 'assets_dev/worlds/mm7/models/actors.yml'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def put(src, dst): dst.parent.mkdir(parents=True, exist_ok=True); t = dst.with_name(dst.name + '.tmpB'); shutil.copy2(src, t); os.replace(t, dst)
def blocks(s): return re.split(r'(?m)^(?=- descriptor: )', s)
def mine(b): return re.match(r'- descriptor: Fighter Leather [ABC]\n  model: worlds/mm7/models/mm7_m226\.glb\n', b)
def rows(f): r = {b.split('\n')[0]: b for b in blocks(f.read_text()) if mine(b)}; assert len(r) == 3, (f, len(r)); return r
if 'restore' in sys.argv:
    for f in json.loads((O / 'list.json').read_text()):
        if f != Y: put(O / f, R / f)
    old = rows(O / Y); t = R / (Y + '.tmpB'); t.write_text(''.join(old[b.split('\n')[0]] if mine(b) else b for b in blocks((R / Y).read_text()))); os.replace(t, R / Y); print('restored'); sys.exit()
if not O.exists():
    b = (R / G[1]).read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); tex = [os.path.normpath('assets_dev/worlds/mm7/models/' + i['uri']) for i in d.get('images', []) if 'uri' in i]
    L = sorted(set(G + [Y] + tex)); [put(R / f, O / f) for f in L]; (O / 'list.json').write_text(json.dumps(L, indent=1))
L = json.loads((O / 'list.json').read_text()); assert all(sha(O / f) == sha(R / f) for f in L if f != Y) and rows(O / Y) == rows(R / Y), 'installed files differ from the backup'; print('backup ok', len(L), 'files')
