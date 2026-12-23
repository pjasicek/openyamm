"""backup.py: copies what the install replaces to work/before_install/ (source and cooked mm8_m424.glb, its textures, the installed dagger, MM8's actors.yml) and compares the copies byte for byte.
Refuses to overwrite a backup. backup.py verify: the copies against sha256.json, and what differs in the live files."""
import hashlib, json, re, shutil, struct, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; M = 'worlds/mm8/models'; ROWS = f'assets_dev/{M}/actors.yml'; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); rows = lambda s: [b for b in re.split(r'(?m)^(?=- descriptor: )', s) if re.search(r'(?m)^  model: worlds/mm8/models/mm8_m424\.glb$', b)]
if sys.argv[1:] == ['verify']:
    J = json.loads((O / 'sha256.json').read_text()); bad = [k for k, (h, n) in J.items() if not (O / k).exists() or H(O / k) != h or (O / k).stat().st_size != n]; print(len(J), 'files, damaged in the backup:', bad); print('live files that differ from it:', [k for k in J if not (R / k).exists() or H(R / k) != J[k][0]])
    print('live rows equal the backup:', rows((R / ROWS).read_text()) == rows((O / ROWS).read_text())); sys.exit(bool(bad))
assert not (O / 'sha256.json').exists(), 'there is a backup'; out = {}; fs = [R / ROWS]
for g in ('mm8_m424.glb', 'mm8_m424_dagger.glb'):
    dev = R / 'assets_dev' / M / g; b = dev.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex = sorted(set(re.findall(r'textures/[0-9a-f]{32}\.oytex', b[20:20 + n].decode()))); print(g, len(tex), 'textures'); fs += [R / 'assets_source' / M / g, dev, *(R / 'assets_dev' / M / t for t in tex)]
for f in dict.fromkeys(fs): q = O / f.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q); assert H(f) == H(q) and q.stat().st_nlink == 1, f; out[str(f.relative_to(R))] = [H(q), q.stat().st_size]
k = rows((O / ROWS).read_text()); assert len(k) == 3; print([x.split('\n')[0] for x in k]); (O / 'sha256.json').write_text(json.dumps(out, indent=1)); print(len(out), 'files verified')
