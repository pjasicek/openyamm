"""backup.py: the installed archer before the install -> work/before_install/ (source GLB, cooked GLB with every texture it names, actors.yml, his three rows), read back and compared by SHA-256.
Refuses to run over an existing backup. backup.py check compares the backup with its own manifest."""
import hashlib, json, os, re, shutil, struct, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; M = 'worlds/mm7/models'; sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1:] == ['check']: d = json.loads((O / 'manifest.json').read_text()); bad = [k for k, v in d.items() if sha(O / k) != v]; print(len(d), 'files, different:', bad); raise SystemExit(bool(bad))
assert len(sys.argv) > 1 or not O.exists() or not (O / 'manifest.json').exists(), 'a backup exists'
if sys.argv[1:] == ['restore']:                          # the old body and its textures; the rows: rows.py restore
    for k in json.loads((O / 'manifest.json').read_text()):
        if k.endswith(('/mm7_m154.glb', '.oytex')): t = (R / k).with_name(f'.{(R / k).name}.{os.getpid()}.tmp'); shutil.copyfile(O / k, t); os.chmod(t, 0o644); os.replace(t, R / k)
    raise SystemExit('body restored')
g = R / 'assets_dev' / M / 'mm7_m154.glb'; N = ('mm7_m154.glb', 'mm7_m154_bow.glb', 'mm7_m154_arrow.glb'); tex = set()
for x in N:
    b = (g.parent / x).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex |= {(g.parent / i['uri']).resolve() for i in json.loads(b[20:20 + n]).get('images', []) if 'uri' in i}
tex = sorted(tex); assert tex and all(x.is_file() for x in tex), tex
fs = [*(R / 'assets_source' / M / x for x in N), *(g.parent / x for x in N), g.with_name('actors.yml'), *tex]; man = {}
for f in fs: r = f.relative_to(R); t = O / r; t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, t); assert sha(t) == sha(f), r; man[str(r)] = sha(t)
rows = [x for x in re.split(r'(?m)^(?=- descriptor: )', g.with_name('actors.yml').read_text()) if 'model: worlds/mm7/models/mm7_m154.glb' in x]; assert len(rows) == 3; t = O / 'rows.yml'; t.write_text(''.join(rows)); man['rows.yml'] = sha(t); (O / 'manifest.json').write_text(json.dumps(man, indent=1)); print('backed up and compared', len(man), 'files,', len(tex), 'textures'); print(*[x.split('\n')[0] for x in rows], sep='\n')
