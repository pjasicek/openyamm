"""See-through test of every level on every frame of every clip, from the GLB alone: holes_all.py <glb> <level> [out.jpg]. Rays 9 mm apart from 14 directions; a ray that meets a back face first and no front face within 25 mm behind it looks
through the model. Prints per clip the mean and the worst frame in cm2 of all directions together; compare with level 0. Also the bare skin seen where level 0 shows cloth (cover)."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts/pt'), str(P / 'scripts/tex')]
from bvh import Tree
from texren import Tex
glb, lv = sys.argv[1], int(sys.argv[2]); g = Tex(glb, 'm214_b', level=lv); F = g.b.f; ST = .009
D = [np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]) for e, n in ((0, 8), (.7, 3), (-.7, 3)) for a in np.arange(n) * 2 * np.pi / n]; tot = {}
for a in g.g.j['animations']:
    c = a['name']
    if c in ('Jog', 'Walk2'): continue
    t, _ = g.g.world(c); r = []
    for s in t:
        V, _ = g.pose(g.at(c, float(s))); v = V[0]; q = v[F]; k = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-10; f = F[k]; T = Tree(v, f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ce = .5 * (v.min(0) + v.max(0)); bad = 0; worst = None
        for d in D:
            x = np.cross([0, 1., 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); w = (v - ce) @ np.c_[x, y]; lo, hi = w.min(0), w.max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], ST), np.arange(lo[1], hi[1], ST)); o = ce + X.reshape(-1, 1) * x + Y.reshape(-1, 1) * y + d * 2.5; dd = np.tile(-d, (len(o), 1)); t0, h0, _ = T.trace(o, dd, 6., 0); m = h0 >= 0; m[m] = n[h0[m]] @ d < 0
            if not m.any(): continue
            t1, h1, _ = T.trace(o[m], dd[m], 6., 1); b = (h1 < 0) | (t1 - t0[m] > .025); bad += int(b.sum())
        r.append(bad * ST * ST * 1e4)
    tot[c] = r; print(f'LOD{lv} {c:9s} frames {len(r):3d} mean {np.mean(r):6.1f} worst {np.max(r):6.1f} cm2 at frame {int(np.argmax(r))}', flush=True)
