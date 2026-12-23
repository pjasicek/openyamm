"""backup_2.py [verify|restore]: work/before_install_2/ = the goblin as installed on 23 December 00:49, before the belt and boot repair of LOD2 and LOD3: source and cooked GLB and the textures the cooked GLB names, with sha256.json.
restore puts them back (temporary file and rename, because assets_dev files are hard-linked). work/before_install/ holds the original goblin and is not touched."""
import hashlib, json, os, re, shutil, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install_2'; M = 'worlds/mm7/models'; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest(); mode = sys.argv[1] if len(sys.argv) > 1 else 'make'
if mode == 'make':
    assert not O.exists(), 'backup exists'; c = R / 'assets_dev' / M / 'mm7_m246.glb'; tex = sorted(set(re.findall(rb'[0-9a-f]{32}\.oytex', c.read_bytes()))); L = ['assets_source/' + M + '/mm7_m246.glb', 'assets_dev/' + M + '/mm7_m246.glb'] + ['assets_dev/' + M + '/textures/' + t.decode() for t in tex]; assert len(tex) > 5, len(tex); J = {}
    for k in L: (O / k).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(R / k, O / k); J[k] = H(R / k)
    (O / 'sha256.json').write_text(json.dumps(J, indent=1))
J = json.loads((O / 'sha256.json').read_text()); bad = [k for k, h in J.items() if H(O / k) != h]; assert not bad, bad
if mode == 'restore':
    for k in J: t = R / (k + '.tmp_m246'); shutil.copyfile(O / k, t); os.chmod(t, 0o644); os.replace(t, R / k)
print(mode, len(J), 'files, all good; live files that differ:', [k for k, h in J.items() if not (R / k).exists() or H(R / k) != h])
