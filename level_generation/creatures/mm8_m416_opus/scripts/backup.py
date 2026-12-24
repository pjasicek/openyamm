"""backup.py: the four installed files (source and cooked, with their textures) and actors.yml -> work/before_install/, once; then verifies the copy.
backup.py restore: puts the four files, their textures and my six rows back (every other row of actors.yml stays as it is now); run it through ../opus_wave/shared.sh."""
import hashlib, json, os, re, shutil, struct, sys
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); O = R / 'level_generation/creatures/mm8_m416_opus/work/before_install'; M = 'worlds/mm8/models/'
N = ['mm8_m416', 'mm8_m416_crossbow', 'mm8_m416_bolt', 'mm8_m416_quiver']; Y = 'assets_dev/' + M + 'actors.yml'
G = [f'{a}/{M}{n}.glb' for n in N for a in ('assets_source', 'assets_dev')]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def put(src, dst): dst.parent.mkdir(parents=True, exist_ok=True); t = dst.with_name(dst.name + '.tmp416'); shutil.copy2(src, t); os.replace(t, dst)
blocks = lambda s: re.split(r'(?m)^(?=- descriptor: )', s); mine = lambda b: re.match(r'- descriptor: (Wimpy )?Pirate Crossbowman \(Female\) [ABC]\n', b)
def textures(p): b = p.read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return [os.path.normpath('assets_dev/' + M + i['uri']) for i in d.get('images', []) if 'uri' in i]
if 'restore' in sys.argv:
    for f in json.loads((O / 'list.json').read_text()):
        if f != Y: put(O / f, R / f)
    old = {b.split('\n')[0]: b for b in blocks((O / Y).read_text()) if mine(b)}; new = blocks((R / Y).read_text()); assert len(old) == 6 == sum(bool(mine(b)) for b in new)
    t = R / (Y + '.tmp416'); t.write_text(''.join(old[b.split('\n')[0]] if mine(b) else b for b in new)); shutil.copymode(R / Y, t); os.replace(t, R / Y); print('restored'); sys.exit()
if not O.exists():
    L = sorted(set(G + [Y] + [t for g in G if g.startswith('assets_dev') for t in textures(R / g)])); [put(R / f, O / f) for f in L]; (O / 'list.json').write_text(json.dumps(L, indent=1))
L = json.loads((O / 'list.json').read_text()); bad = [f for f in L if sha(O / f) != sha(R / f)]; assert not bad, bad; print('backup ok', len(L), 'files')
