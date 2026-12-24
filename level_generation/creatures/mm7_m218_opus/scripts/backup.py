"""backup.py: the installed Elf Spearman (source, cooked model with its textures, actors.yml of mm7) -> work/before_install/, once; verifies the copy. mm7_m218_spear.glb is only recorded and never written.
backup.py spear: compares the old spear's checksums with the record. backup.py restore: puts model and the three rows back (other rows stay as they are now)."""
import json, os, shutil, struct, sys, hashlib, re
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); O = R / 'level_generation/creatures/mm7_m218_opus/work/before_install'; W = 'worlds/mm7/models/'
G = [f'{d}/{W}mm7_m218.glb' for d in ('assets_source', 'assets_dev')]; S = [f'{d}/{W}mm7_m218_spear.glb' for d in ('assets_source', 'assets_dev')]; Y = f'assets_dev/{W}actors.yml'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def put(src, dst): dst.parent.mkdir(parents=True, exist_ok=True); t = dst.with_name(dst.name + '.tmpB'); shutil.copy2(src, t); os.replace(t, dst)
def blocks(s): return re.split(r'(?m)^(?=- descriptor: )', s)
mine = lambda b: re.match(r'- descriptor: Elf Spearman [ABC]\n', b)
def textures(g): b = (R / g).read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return [os.path.normpath(f'assets_dev/{W}' + i['uri']) for i in d.get('images', []) if 'uri' in i]
def spear(): old = json.loads((O / 'spear.json').read_text()); bad = [f for f in S + textures(S[1]) if sha(R / f) != old.get(f)]; print('old spear', 'CHANGED ' + str(bad) if bad else f'unchanged, {len(old)} files'); sys.exit(bool(bad))
if 'spear' in sys.argv: spear()
if 'restore' in sys.argv:
    for f in json.loads((O / 'list.json').read_text()):
        if f != Y: put(O / f, R / f)
    old = {b.split('\n')[0]: b for b in blocks((O / Y).read_text()) if mine(b)}; new = blocks((R / Y).read_text()); assert len(old) == 3
    t = R / (Y + '.tmpB'); t.write_text(''.join(old[b.split('\n')[0]] if mine(b) else b for b in new)); os.replace(t, R / Y); print('restored'); sys.exit()
if not O.exists():
    L = sorted(set(G + [Y] + textures(G[1]))); [put(R / f, O / f) for f in L]; (O / 'list.json').write_text(json.dumps(L, indent=1)); (O / 'spear.json').write_text(json.dumps({f: sha(R / f) for f in S + textures(S[1])}, indent=1))
L = json.loads((O / 'list.json').read_text()); assert all(sha(O / f) == sha(R / f) for f in L), 'installed files differ from the backup'; print('backup ok', len(L), 'files')
