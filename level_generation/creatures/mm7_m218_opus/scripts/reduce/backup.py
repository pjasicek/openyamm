"""backup.py: the installed heavier body (source, cooked file, its textures) -> work/before_reduce/, once, verified. backup.py restore: puts it back (temp file and rename). backup.py check: spear files and actors.yml against the record of before the install."""
import hashlib, json, os, shutil, struct, sys; from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); O = R / 'level_generation/creatures/mm7_m218_opus/work/before_reduce'; W = 'worlds/mm7/models/'; G = [f'{d}/{W}mm7_m218.glb' for d in ('assets_source', 'assets_dev')]; K = [f'{d}/{W}{n}.glb' for d in ('assets_source', 'assets_dev') for n in ('mm7_m218_spear', 'mm7_m218_spear_opus')] + [f'assets_dev/{W}actors.yml']; sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def put(a, b): b.parent.mkdir(parents=True, exist_ok=True); t = b.with_name(b.name + '.tmpR'); shutil.copy2(a, t); os.replace(t, b)
def tex(g): b = (R / g).read_bytes(); d = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return [os.path.normpath(f'assets_dev/{W}' + i['uri']) for i in d.get('images', []) if 'uri' in i]
m = sys.argv[1] if len(sys.argv) > 1 else ''
if m == 'restore': [put(O / f, R / f) for f in json.loads((O / 'list.json').read_text())]; print('restored')
elif m == 'check': k = json.loads((O / 'others.json').read_text()); bad = [f for f in k if sha(R / f) != k[f]]; print('changed', bad); T = tex(G[1]); print('textures named', len(T), 'missing', [t for t in T if not (R / t).exists()], 'no longer named', sorted(set(json.loads((O / 'list.json').read_text())) - set(T) - set(G)))
else:
    assert sha(R / G[0]).startswith('36d15cd422e6') and sha(R / G[1]).startswith('ef5f37517ec2'), 'not the installed files of 2026-12-24'
    if not O.exists(): L = G + sorted(set(tex(G[1]))); [put(R / f, O / f) for f in L]; (O / 'list.json').write_text(json.dumps(L, indent=1)); (O / 'others.json').write_text(json.dumps({f: sha(R / f) for f in K}, indent=1))
    L = json.loads((O / 'list.json').read_text()); assert all(sha(O / f) == sha(R / f) for f in L); print('backup ok', len(L), 'files')
