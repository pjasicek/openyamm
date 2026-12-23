"""backup.py: copies everything the install replaces to work/before_install/ (source and cooked model with its textures, both actors.yml, the nine rows of each) and compares the copies byte for byte.
Refuses to overwrite a backup. `--to before_install_2` names another folder under work/ (the first install, before the LOD fix). `backup.py verify` checks the backup against sha256.json and lists live files that differ from it."""
import hashlib, json, re, shutil, struct, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work' / (sys.argv.pop(sys.argv.index('--to') + 1) if '--to' in sys.argv else 'before_install'); M = 'worlds/mm7/models'; TAG = f'\n  model: {M}/mm7_m312.glb\n'; BIND = dict(mm7=f'assets_dev/{M}/actors.yml', rise_of_baa='assets_dev/engine/layers/rise_of_baa/actors.yml')
H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); cut = lambda s: [b for b in re.split(r'(?m)^(?=- descriptor: )', s) if TAG in b]
if __name__ == '__main__':
    sys.argv = [a for a in sys.argv if a != '--to']
    if sys.argv[1:] == ['verify']:
        J = json.loads((O / 'sha256.json').read_text()); bad = [k for k, (h, n) in J.items() if not (O / k).exists() or H(O / k) != h]; print(len(J), 'files, damaged in the backup:', bad); print('live files that differ:', [k for k in J if not (R / k).exists() or H(R / k) != J[k][0]])
        for n, f in BIND.items(): print(n, 'live rows equal the backup:', ''.join(cut((R / f).read_text())) == (O / f'rows_{n}.yml').read_text())
        assert not bad; sys.exit()
    assert not O.exists(), O; files = [R / a / M / 'mm7_m312.glb' for a in ('assets_source', 'assets_dev')]; b = files[1].read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; tex = sorted(set(re.findall(r'textures/[0-9a-f]{32}\.oytex', b[20:20 + n].decode()))); assert tex
    files += [R / 'assets_dev' / M / t for t in tex] + [R / f for f in BIND.values()]; out = {}
    for f in files: q = O / f.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, q); assert H(f) == H(q) and q.stat().st_nlink == 1, f; out[str(f.relative_to(R))] = [H(q), q.stat().st_size]
    for n, f in BIND.items(): rows = cut((O / f).read_text()); assert len(rows) == 9, (n, len(rows)); (O / f'rows_{n}.yml').write_text(''.join(rows))
    (O / 'sha256.json').write_text(json.dumps(out, indent=1)); print(len(out), 'files copied and compared,', len(tex), 'textures, 9 rows of each actors.yml')
