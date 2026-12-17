"""Right-arm edge stretch of two GLBs at one clip time, counted on welded positions (each geometric edge once) and on
the exported index pairs (seam copies counted separately), to tell a mesh change from a sampling difference.
Usage: edge_stretch.py <clip> <time> <glb> [<glb> ...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

clip, t = sys.argv[1], float(sys.argv[2])
for path in sys.argv[3:]:
    g = Glb(Path(path)); m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    jn = np.array([names[j] for j in m.joints])
    p = m.primitives[0]
    arm = np.zeros(len(p['positions']))
    for c in range(p['joints'].shape[1]):
        arm += np.where(np.isin(jn[p['joints'][:, c]], ['RightArm', 'RightForeArm', 'RightHand']), p['weights'][:, c], 0)
    sel = arm > 0.3
    rest = p['positions']
    posed = m.skinned_positions(m.world(m.sample(clip, t)))[0][0]
    tri = p['triangles']
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    e = e[sel[e].all(1)]
    _, wid = np.unique(np.round(rest, 6), axis=0, return_inverse=True)
    wid = wid.ravel()
    pairs = np.sort(e, 1)
    wpairs = np.sort(wid[e], 1)
    _, ui = np.unique(pairs, axis=0, return_index=True)
    _, wi = np.unique(wpairs, axis=0, return_index=True)

    def s(idx):
        ee = e[idx]
        r = np.linalg.norm(rest[ee[:, 0]] - rest[ee[:, 1]], axis=1)
        q = np.linalg.norm(posed[ee[:, 0]] - posed[ee[:, 1]], axis=1)
        ok = r > 1e-6
        st = q[ok] / r[ok]
        return len(st), np.percentile(st, 99), st.max()
    print(path.rsplit('/', 1)[-1], 'index pairs n/p99/max', np.round(s(ui), 3), 'welded n/p99/max', np.round(s(wi), 3))
