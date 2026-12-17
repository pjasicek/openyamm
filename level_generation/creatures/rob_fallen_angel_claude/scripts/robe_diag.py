"""Where robe and leg triangles cross: at rest and at a clip time, the crossing robe faces' heights (y) and whether
they are robe or lining faces, and the leg joints. Usage: robe_diag.py <glb> <parts npz> [clip time]"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
RV = np.load(sys.argv[2])['RV']
clip = sys.argv[3] if len(sys.argv) > 3 else None
t = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
m = body.model
P0 = m.primitives[0]['positions']
n0 = len(P0)
T, tj, names = body.tris, body.tri_joint, body.names
d, _ = cKDTree(RV).query(P0)
in0 = (T < n0).all(1)
robe = in0 & (d < 0.008)[np.minimum(T, n0 - 1)].all(1)
lining = robe & (d > 0.002)[np.minimum(T, n0 - 1)].all(1)
legj = np.array([any(k in names[j] for k in ('Thigh', 'Calf', 'Foot', 'Toe')) for j in tj])
leg = in0 & ~robe & legj
ri, li = np.where(robe)[0], np.where(leg)[0]
V = body.posed(clip, t)[0] if clip else P0
pairs = []
cl = V[T[li]].mean(1)
tree = cKDTree(cl)
for a in ri:
    c = V[T[a]].mean(0)
    for b in tree.query_ball_point(c, 0.08):
        pairs.append((a, li[b]))
pairs = np.array(pairs)
h = ecg.seg_tri(V, T[pairs[:, 0]], T[pairs[:, 1]]) | ecg.seg_tri(V, T[pairs[:, 1]], T[pairs[:, 0]])
hp = pairs[h]
print('crossings', len(hp), 'of which lining faces', int(lining[hp[:, 0]].sum()))
ys = V[T[hp[:, 0]]].mean(1)[:, 1]
print('robe-face y (rest-frame posed) percentiles', np.round(np.percentile(ys, [0, 25, 50, 75, 100]), 3) if len(ys) else [])
js = [names[tj[b]] for b in hp[:, 1]]
print('leg joints', {j: js.count(j) for j in set(js)})
yl = V[T[hp[:, 1]]].mean(1)[:, 1]
print('leg-face y', np.round(np.percentile(yl, [0, 50, 100]), 3) if len(yl) else [])
