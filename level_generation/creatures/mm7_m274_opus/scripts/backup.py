"""backup.py: copies everything the install replaces to work/before_install/ (source and cooked model with its textures, both staff files, actors.yml with the three Mage blocks) and compares
the copies byte for byte. `before_install_2` as an argument: the same for the first rebuild (c6) before the LOD fix. Refuses to overwrite a backup. `backup.py verify` checks the backup against sha256.json and lists live files that differ from it."""
import hashlib, json, re, shutil, struct, sys; from pathlib import Path
OUT = next((sys.argv.pop(i) for i, a in enumerate(sys.argv) if a.startswith('before_')), 'before_install')
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work' / OUT; M = 'worlds/mm7/models'; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); TAG = f'model: {M}/mm7_m274.glb'; cut = lambda s: [b for b in re.split(r'(?m)^(?=- descriptor: )', s) if TAG in b]
if sys.argv[1:] == ['verify']:
    J = json.loads((O / 'sha256.json').read_text()); bad = [k for k, (h, n) in J.items() if not (O / k).exists() or H(O / k) != h or (O / k).stat().st_size != n]; print(len(J), 'files, damaged in the backup:', bad); print('live files that differ:', [k for k in J if not (R / k).exists() or H(R / k) != J[k][0]])
    print('live Mage blocks equal the backup:', ''.join(cut((R / 'assets_dev' / M / 'actors.yml').read_text())) == (O / 'mage_blocks.yml').read_text()); assert not bad; sys.exit()
assert not O.exists(), O; files = [R / a / M / f'{n}.glb' for a in ('assets_source', 'assets_dev') for n in (('mm7_m274', 'mm7_m274_staff') if OUT == 'before_install' else ('mm7_m274', 'mm7_m274_staff_opus'))] + [R / 'assets_dev' / M / 'actors.yml']; tex = set()
for f in files[2:4]: b = f.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex |= set(re.findall(r'textures/[0-9a-f]{32}\.oytex', b[20:20 + n].decode()))
files += [R / 'assets_dev' / M / t for t in sorted(tex)]; out = {}
for f in files: q = O / f.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q); assert H(f) == H(q) and q.stat().st_nlink == 1, f; out[str(f.relative_to(R))] = [H(q), q.stat().st_size]
blocks = cut(files[4].read_text()); assert len(blocks) == 3; (O / 'mage_blocks.yml').write_text(''.join(blocks)); (O / 'sha256.json').write_text(json.dumps(out, indent=1)); print(len(out), 'files verified,', len(tex), 'textures, blocks', [b.split('\n')[0] for b in blocks])
