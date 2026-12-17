"""Skin weight differences between the base LOD0 and the variant LOD0 at the same bind positions (vertices further
than 1 mm apart are skipped: the bald head). Per vertex: the L1 distance of the joint-name weight dictionaries; prints
counts over thresholds and the worst vertices with their dominant joints. Also counts base vertices that share a
position but carry different weights (welded by make_bald.py). Usage: weight_diff.py <base glb> <variant glb>"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model


def load(path):
    g = Glb(Path(path)); m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    jn = [names[j] for j in m.joints]
    p = m.primitives[0]
    W = []
    for j, w in zip(p['joints'], p['weights']):
        d = {}
        for a, b in zip(j, w):
            if b > 0:
                d[jn[a]] = d.get(jn[a], 0) + b
        W.append(d)
    return p['positions'], W


def l1(a, b):
    return sum(abs(a.get(k, 0) - b.get(k, 0)) for k in set(a) | set(b))


bp, bw = load(sys.argv[1])
vp, vw = load(sys.argv[2])
d, i = cKDTree(bp).query(vp)
diffs = np.array([l1(vw[k], bw[i[k]]) if d[k] < 1e-3 else 0 for k in range(len(vp))])
print('variant verts', len(vp), 'matched', int((d < 1e-3).sum()))
for t in (0.05, 0.2, 0.5, 1.0):
    print(f'  diff > {t}: {(diffs > t).sum()}')
for k in np.argsort(-diffs)[:12]:
    top_v = sorted(vw[k].items(), key=lambda kv: -kv[1])[:3]
    top_b = sorted(bw[i[k]].items(), key=lambda kv: -kv[1])[:3]
    print('  ', k, round(float(diffs[k]), 3), np.round(vp[k], 3), 'variant', [(a, round(b, 2)) for a, b in top_v],
          'base', [(a, round(b, 2)) for a, b in top_b])
# base: coincident vertices with different weights
groups = cKDTree(bp).query_pairs(1e-6)
diff_pairs = [(a, b) for a, b in groups if l1(bw[a], bw[b]) > 0.05]
print('base coincident pairs', len(groups), 'with different weights', len(diff_pairs))
