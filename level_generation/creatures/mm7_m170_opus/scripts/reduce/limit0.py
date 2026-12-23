"""limit0.py <config.json> <glb> <counts,...>: how many LOD0 triangles can go when no point of the surface may move more than 2 mm, turn its shading more than 15 degrees or slide its texture more than 2.5 mm. Runs mm7_m246_opus/scripts/reduce/near.py
(its collapse and guard) with this project's parts and seen.npy; triangles nobody sees are free. Head, hands, nails, hair and pendant stay exact."""
import json, sys, types, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; M = H.parents[2] / 'mm7_m246_opus/scripts/reduce'; conf, src, counts = sys.argv[1:4]; cfg = json.loads(Path(conf).read_text()); P = Path(cfg['project']); sys.path.insert(0, str(H)); import rd; rig = rd.Rig(cfg, src); hid = np.load(P / 'work/reduce/rd/seen.npy') <= cfg.get('unseen', 10); [sys.modules.pop(x, None) for x in ('glb',)]; sys.path.remove(str(H)); turn = [0]
def part_of(c):
    k = turn[0]; turn[0] += 1; m = rig.prim == k; assert np.abs(rig.X[rig.F[m]].mean(1) - c).max() < 1e-4; return rig.L[m].astype(str), hid[m].copy()
sys.modules['parts'] = types.SimpleNamespace(part_of=part_of); out = P / 'work/reduce/limit0.npz'; plan = P / 'work/reduce/limit0.json'; plan.write_text(json.dumps(dict(hidden=.05, blur=1.5, guard=dict(d=.002, deg=15, uv=.0025), exact=[dict(prim=1)] + [dict(prim=0, part=x) for x in ('Hand', 'nails', 'Pendant')])))
s = (M / 'near.py').read_text(); a = "cfg = json.loads((P / 'work/reduce/config.json').read_text())"; b = "g = np.load(P / 'work/rig.npz')"; assert s.count(a) == 1; s = s.replace(a, "cfg = CFG").replace(b, "g = None"); sys.argv = ['near.py', src, str(out), counts, str(plan)]
exec(compile(s, str(M / 'near.py'), 'exec'), {'__file__': str(M / 'near.py'), '__name__': '__main__', 'CFG': dict(node=cfg['node'], hz=4)})
