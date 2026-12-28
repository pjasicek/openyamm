"""backs.py: collects the TRI lines of see_through.py on the levels (work/tmp/st_LOD<i>_*.txt) into work/lod/backs.json: the faces whose back a ray meets first. pack2.py gives them a reversed copy. Adds to what is there; delete the file after far_mesh.py ran again (other faces)."""
import json, glob, re, numpy as np; from pathlib import Path; from motion import C
P = Path(__file__).resolve().parents[1]; f = P / 'work/lod/backs.json'; o = json.loads(f.read_text()) if f.exists() else {}
for i in (1, 2, 3):
    z = np.load(P / f'work/lod/lod{i}.npz'); c = z['v'][z['f']].mean(1) @ C; s = set(o.get(f'Merchant_LOD{i}', []))
    for t in glob.glob(str(P / f'work/tmp/st_LOD{i}_*.txt')):
        for q in re.findall(r'^TRI \S+ (\S+) (\S+) (\S+)', Path(t).read_text(), re.M): d = np.linalg.norm(c - np.array(q, float), axis=1); assert d.min() < 1e-4, d.min(); s.add(int(d.argmin()))
    o[f'Merchant_LOD{i}'] = sorted(s); print(i, len(s))
f.write_text(json.dumps(o))
