"""backup.py: copies everything the install replaces to work/before_install/ (sources, cooked models and their textures, actors.yml with the three goblin blocks) and compares the
copies byte for byte. Refuses to overwrite an existing backup."""
import hashlib, json, re, shutil, struct; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; M = 'worlds/mm7/models'; assert not O.exists(), O
files = [R / a / M / f'{n}.glb' for a in ('assets_source', 'assets_dev') for n in ('mm7_m246', 'mm7_m246_sword')] + [R / 'assets_dev' / M / 'actors.yml']; tex = set()
for f in files[2:4]:
    b = f.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex |= set(re.findall(r'textures/[0-9a-f]{32}\.oytex', b[20:20 + n].decode()))
files += [R / 'assets_dev' / M / t for t in sorted(tex)]; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); out = {}
for f in files: q = O / f.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q); assert H(f) == H(q) and q.stat().st_nlink == 1, f; out[str(f.relative_to(R))] = [H(q), q.stat().st_size]
blocks = [b for b in re.split(r'(?m)^(?=- descriptor: )', files[4].read_text()) if f'model: {M}/mm7_m246.glb' in b]; assert len(blocks) == 3; (O / 'goblin_blocks.yml').write_text(''.join(blocks)); (O / 'sha256.json').write_text(json.dumps(out, indent=1)); print(len(out), 'files verified,', len(tex), 'textures, blocks', [b.split('\n')[0] for b in blocks])
