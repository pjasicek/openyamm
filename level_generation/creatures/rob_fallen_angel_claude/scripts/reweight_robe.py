"""Robe weights copied from the legs (the robe stays outside the legs when they bend or split): every outer robe vertex
below the hips (rest y < TOP) takes a Gaussian mix (sigma SIGMA m over its K nearest leg vertices) of the legs' skin
weights, blended with its built weights (pelvis and legs by height, build_parts.py) by a smoothstep from TOP (built)
to FULL (legs only); lining vertices copy their nearest outer robe vertex. Top four influences, normalised.
Robe vertices: within 2 mm (outer) or 8 mm (lining) of work/parts_<rev>.npz's robe vertices.
Usage: reweight_robe.py <body glb> <parts npz> <out glb> [sigma 0.06] [k 24] [top 0.95] [full 0.78]"""
import sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

src, parts, out = sys.argv[1:4]
SIGMA = float(sys.argv[4]) if len(sys.argv) > 4 else 0.06
K = int(sys.argv[5]) if len(sys.argv) > 5 else 24
TOP = float(sys.argv[6]) if len(sys.argv) > 6 else 0.95
FULL = float(sys.argv[7]) if len(sys.argv) > 7 else 0.78
E = Glb(src)
ed = E.doc
names = [n.get('name') for n in ed['nodes']]
jn = [names[i] for i in ed['skins'][0]['joints']]
prim = ed['meshes'][0]['primitives'][0]
a = prim['attributes']
P = E.accessor(a['POSITION']).astype(float)
J = E.accessor(a['JOINTS_0']).astype(int)
W = E.accessor(a['WEIGHTS_0']).astype(float)
n, nj = len(P), len(jn)
full = np.zeros((n, nj))
np.add.at(full, (np.repeat(np.arange(n), 4), J.ravel()), W.ravel())
full /= np.maximum(full.sum(1, keepdims=True), 1e-9)
RV = np.load(parts)['RV']
d, _ = cKDTree(RV).query(P)
outer = (d < 0.002) & (P[:, 1] < TOP)
lining = (d >= 0.002) & (d < 0.008) & (P[:, 1] < TOP)
legj = np.array([any(k in nm for k in ('Thigh', 'Calf', 'Foot', 'Toe')) for nm in jn])
dom = full.argmax(1)
src_v = (d > 0.03) & legj[dom]
print('outer', int(outer.sum()), 'lining', int(lining.sum()), 'leg sources', int(src_v.sum()))
tree = cKDTree(P[src_v])
dist, idx = tree.query(P[outer], k=K)
g = np.exp(-0.5 * ((dist - dist[:, :1]) / SIGMA) ** 2)
legw = (g[:, :, None] * full[src_v][idx]).sum(1) / g.sum(1, keepdims=True)
y = P[outer, 1]
s = np.clip((TOP - y) / (TOP - FULL), 0, 1)
s = s * s * (3 - 2 * s)
new = full.copy()
new[outer] = s[:, None] * legw + (1 - s[:, None]) * full[outer]
oi = np.where(outer)[0]
_, near = cKDTree(P[oi]).query(P[lining])
new[lining] = new[oi[near]]
changed = outer | lining
top4 = np.argsort(-new, axis=1)[:, :4]
w4 = np.take_along_axis(new, top4, 1)
w4 /= np.maximum(w4.sum(1, keepdims=True), 1e-9)
J2, W2 = J.copy(), W.copy()
J2[changed] = top4[changed]
W2[changed] = w4[changed]
E.set_accessor(a['JOINTS_0'], J2)
E.set_accessor(a['WEIGHTS_0'], W2.astype(np.float32))
E.save(out)
lf = [jn[j] for j in top4[oi, 0]]
print('REWEIGHTED', out, 'dominant on outer robe', {k: lf.count(k) for k in sorted(set(lf))})
