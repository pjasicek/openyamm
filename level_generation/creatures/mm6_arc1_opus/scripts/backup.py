"""[BACKUP=before_install_2] backup.py: copies what the install replaces to work/before_install/ (source and cooked mm6_arc1.glb with its textures, both actors.yml, and bow and arrow for comparison) and checks every copy byte for byte.
Refuses to overwrite a backup. backup.py verify: the copies against sha256.json, and what differs in the live files."""
import hashlib, json, os, re, shutil, struct, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work' / os.environ.get('BACKUP', 'before_install'); M = 'worlds/mm6/models'; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
if sys.argv[1:] == ['verify']:
    J = json.loads((O / 'sha256.json').read_text()); bad = [k for k, (h, n) in J.items() if not (O / k).exists() or H(O / k) != h or (O / k).stat().st_size != n]; print(len(J), 'files, damaged in the backup:', bad)
    print('live files that differ from it:', [k for k in J if not (R / k).exists() or H(R / k) != J[k][0]]); sys.exit(bool(bad))
assert not (O / 'sha256.json').exists(), 'there is a backup'; dev = R / 'assets_dev' / M / 'mm6_arc1.glb'; b = dev.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex = sorted(set(re.findall(r'textures/[0-9a-f]{32}\.oytex', b[20:20 + n].decode()))); out = {}; assert tex
for f in [R / a / M / f'mm6_arc1{x}.glb' for a in ('assets_source', 'assets_dev') for x in ('', '_bow', '_arrow')] + [R / 'assets_dev' / M / t for t in tex] + [R / f'assets_dev/worlds/{w}/models/actors.yml' for w in ('mm6', 'xeen')]:
    q = O / f.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q); assert H(f) == H(q) and q.stat().st_nlink == 1, f; out[str(f.relative_to(R))] = [H(q), q.stat().st_size]
(O / 'sha256.json').write_text(json.dumps(out, indent=1)); print(len(out), 'files verified,', len(tex), 'textures')
