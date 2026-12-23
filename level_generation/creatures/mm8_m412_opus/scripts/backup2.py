"""backup2.py [verify] [to=<folder in work/>, default before_install_2; before_install_3 = the repaired model of 23 December, before the head movement was calmed]: the installed state of 2026-12-22 (second paint, closed sleeves) -> work/before_install_2/: source and cooked models with their textures, the six rows of actors.yml,
and the working files that made it. Never touches work/before_install/. Refuses to overwrite. verify: checks the copies and lists live files that differ."""
import hashlib, json, re, shutil, struct, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; TO = next((x[3:] for x in sys.argv[1:] if x.startswith('to=')), 'before_install_2'); assert TO != 'before_install'; O = P / 'work' / TO; M = 'worlds/mm8/models'; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); TAG = f'model: {M}/mm8_m412.glb'
cut = lambda s: [b for b in re.split(r'(?m)^(?=- descriptor: )', s) if TAG in b]
if 'verify' in sys.argv[1:]:
    J = json.loads((O / 'sha256.json').read_text()); bad = [k for k, h in J.items() if not (O / k).exists() or H(O / k) != h]; print(len(J), 'files, damaged in the backup:', bad); print('live files that differ:', [k for k in J if not (R / k).exists() or H(R / k) != J[k]])
    print('live pirate rows equal the backup:', ''.join(cut((R / 'assets_dev' / M / 'actors.yml').read_text())) == (O / 'pirate_rows.yml').read_text()); sys.exit(bool(bad))
assert not O.exists(), O; files = [R / a / M / f'{n}.glb' for a in ('assets_source', 'assets_dev') for n in ('mm8_m412', 'mm8_m412_cutlass')]; tex = set()
for f in files[2:]: b = f.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex |= set(re.findall(r'textures/[0-9a-f]{32}\.oytex', b[20:20 + n].decode()))
files += [R / 'assets_dev' / M / t for t in sorted(tex)] + [P / x for x in ('export/mm8_m412.glb', 'work/rig.npz', 'work/clips.npz', 'work/lod0.glb', 'work/lod0_base.glb', 'work/lod/lods.glb', 'scripts/clips.py', 'scripts/tune.json', 'scripts/export.py', 'scripts/build_far.py', 'scripts/plant.py')]
files += sorted((P / 'work/maps').glob('m412*')) + [P / 'work/maps/ramps.json']; out = {}
for f in files: q = O / f.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q); assert H(f) == H(q) and q.stat().st_nlink == 1, f; out[str(f.relative_to(R))] = H(q)
rows = cut((R / 'assets_dev' / M / 'actors.yml').read_text()); assert len(rows) == 6, len(rows); (O / 'pirate_rows.yml').write_text(''.join(rows)); (O / 'sha256.json').write_text(json.dumps(out, indent=1)); print(len(out), 'files,', len(tex), 'textures,', len(rows), 'rows'); print('\n'.join(out))
