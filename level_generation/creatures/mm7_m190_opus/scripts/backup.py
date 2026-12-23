"""backup.py: the installed soldier before the install -> work/before_install/ (source GLB, cooked GLB with every texture it names, axe, actors.yml, his three rows), read back and compared by SHA-256.
Refuses to run over an existing backup. backup.py check compares the backup with its own manifest."""
import hashlib, json, re, shutil, struct, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; M = 'worlds/mm7/models'; sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1:] == ['check']: d = json.loads((O / 'manifest.json').read_text()); bad = [k for k, v in d.items() if sha(O / k) != v]; print(len(d), 'files, different:', bad); raise SystemExit(bool(bad))
assert not O.exists() or not (O / 'manifest.json').exists(), 'a backup exists'
g = R / 'assets_dev' / M / 'mm7_m190.glb'; b = g.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; names = sorted({x for x in re.findall(r'"((?:textures/)?[0-9a-f]{32}\.oytex)"', b[20:20 + n].decode())}); tex = [g.parent / x if '/' in x else g.parent / 'textures' / x for x in names]; assert tex and all(x.is_file() for x in tex), names
fs = [R / 'assets_source' / M / 'mm7_m190.glb', R / 'assets_source' / M / 'mm7_m190_axe.glb', g, g.with_name('mm7_m190_axe.glb'), g.with_name('actors.yml'), R / 'assets_dev/engine/layers/rise_of_baa/actors.yml', *tex]; man = {}
for f in fs: r = f.relative_to(R); t = O / r; t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, t); assert sha(t) == sha(f), r; man[str(r)] = sha(t)
rows = [x for x in re.split(r'(?m)^(?=- descriptor: )', g.with_name('actors.yml').read_text()) if 'model: worlds/mm7/models/mm7_m190.glb' in x]; assert len(rows) == 3; t = O / 'rows.yml'; t.write_text(''.join(rows)); man['rows.yml'] = sha(t); (O / 'manifest.json').write_text(json.dumps(man, indent=1)); print('backed up and compared', len(man), 'files,', len(tex), 'textures'); print(*[x.split('\n')[0] for x in rows], sep='\n')
