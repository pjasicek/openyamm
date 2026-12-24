"""install_reduced.py f163d347 | back: installs work/reduce/set/mm8_m416.glb (body GLB only, never actors.yml) after a backup in work/before_reduce/; "back" puts the source, the cooked file, its textures and the export of that backup back.
Run it alone: ../opus_wave/shared.sh python3 -B scripts/reduce/install_reduced.py f163d347"""
import hashlib, json, os, shutil, struct, subprocess, sys
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm8_m416_opus'; B = P / 'work/before_reduce'; M = 'worlds/mm8/models/'; S, D, E = f'assets_source/{M}mm8_m416.glb', f'assets_dev/{M}mm8_m416.glb', 'level_generation/creatures/mm8_m416_opus/export/mm8_m416.glb'; Y = f'assets_dev/{M}actors.yml'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); new = P / 'work/reduce/set/mm8_m416.glb'
def put(a, b): b.parent.mkdir(parents=True, exist_ok=True); t = b.with_name(b.name + '.tmp416'); shutil.copy2(a, t); os.replace(t, b)
def tex(p): b = p.read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return sorted({os.path.normpath('assets_dev/' + M + i['uri']) for i in d.get('images', []) if 'uri' in i})
if sys.argv[1] == 'back':
    L = json.loads((B / 'sha256.json').read_text()); assert all(sha(B / f) == h for f, h in L.items()); [put(B / f, R / f) for f in L]; print('put back', len(L)); sys.exit()
assert sha(new).startswith(sys.argv[1]) and len(sys.argv[1]) >= 8; assert sha(R / S) == sha(R / E) == '2000d0e5341788e33b49b7ab019da708b4944734b59059fe830cc61c3e2110c6', 'the installed file is not the one the candidate was measured against'
if not B.exists(): L = [S, D, E] + tex(R / D); [put(R / f, B / f) for f in L]; (B / 'sha256.json').write_text(json.dumps({f: sha(R / f) for f in L}, indent=1))
L = json.loads((B / 'sha256.json').read_text()); assert all(sha(B / f) == h == sha(R / f) for f, h in L.items()); print('backup ok', len(L), 'files', *L, sep='\n  '); y = sha(R / Y)
put(new, R / E); q = subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '8', 'python3', str(R / 'tools/install_model.py'), str(R / E), '--world', 'mm8'], capture_output=True, text=True); print((q.stdout + q.stderr)[-500:]); assert q.returncode == 0
assert sha(R / S) == sha(new); print('actors.yml unchanged', y == sha(R / Y)); print(sha(R / S), S); print(sha(R / D), D); now = tex(R / D); print('textures', len(now), 'missing', [f for f in now if not (R / f).exists()], 'no longer used', sorted(set(L) - {S, D, E} - set(now)))
