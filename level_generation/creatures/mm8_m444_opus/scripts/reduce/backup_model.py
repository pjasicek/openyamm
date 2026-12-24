"""backup_model.py <world> <name> <folder> <project export>: source, cooked GLB, every cooked texture it names, export; each copy compared; sha256.json"""
import hashlib, json, re, shutil, sys; from pathlib import Path
w, n, o, ex = sys.argv[1:]; R = Path('/home/pjasicek/github/OpenYAMM'); O = Path(o); D = R / f'assets_dev/worlds/{w}/models'; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); J = O / 'sha256.json'; j = json.loads(J.read_text()) if J.exists() else {}
b = (D / f'{n}.glb').read_bytes(); k = int.from_bytes(b[12:16], 'little'); tex = sorted(set(re.findall(r'textures/[0-9a-zA-Z_.]+?\.oytex', b[20:20 + k].decode())))
fs = {f'source_{n}.glb': R / f'assets_source/worlds/{w}/models/{n}.glb', f'runtime_{n}.glb': D / f'{n}.glb', **{t: D / t for t in tex}}
if Path(ex).exists(): fs[f'export_{n}.glb'] = Path(ex)
for a, f in fs.items():
    q = O / a; q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, q); assert H(q) == H(f), a; j[a] = H(q)
J.write_text(json.dumps(j, indent=1)); print('backup', n, len(fs), 'files,', len(tex), 'textures')
