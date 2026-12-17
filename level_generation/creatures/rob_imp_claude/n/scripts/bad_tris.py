"""Bad triangles of a pose (motion_audit's rule: in-plane stretch s1 > 1.6 or squash s2 < 0.55) by dominant joint,
with the bind-space centroid of each joint's bad triangles (Blender coords). Args: <glb> <clip> <time> [joint regex]"""
import sys, re
from pathlib import Path
from collections import defaultdict
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); clip, t = sys.argv[2], float(sys.argv[3])
rx = re.compile(sys.argv[4] if len(sys.argv) > 4 else '.')
nodes = m.glb.json['nodes']; prim = m.primitives[0]; T = prim['triangles']; B = prim['positions']
P = m.skinned_positions(m.world(m.sample(clip, t)))[0][0]
dom = prim['joints'][np.arange(len(B)), prim['weights'].argmax(1)]
names = [nodes[m.joints[j]].get('name') for j in range(len(m.joints))]


def frame(X):
    a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
    e1 = b - a; e2 = c - a
    u = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
    n = np.cross(e1, e2); area = np.linalg.norm(n, axis=1)
    v = np.cross(n / np.maximum(area[:, None], 1e-12), u)
    M = np.stack([np.stack([(e1 * u).sum(1), (e2 * u).sum(1)], 1), np.stack([(e1 * v).sum(1), (e2 * v).sum(1)], 1)], 1)
    return M, area


M0, a0 = frame(B); M1, _ = frame(P)
ok = a0 > 1e-10
A = np.einsum('nij,njk->nik', M1[ok], np.linalg.inv(M0[ok]))
s = np.linalg.svd(A, compute_uv=False)
bad = np.zeros(len(T), bool); bad[np.nonzero(ok)[0]] = (s[:, 0] > 1.6) | (s[:, 1] < 0.55)
tdom = np.array([np.bincount(dom[tri], minlength=len(names)).argmax() for tri in T])
agg = defaultdict(lambda: [0, 0, 0.0, np.zeros(3)])
for i in range(len(T)):
    n = names[tdom[i]]
    agg[n][1] += a0[i]
    if bad[i]:
        agg[n][0] += 1; agg[n][2] += a0[i]; agg[n][3] += B[T[i]].mean(0) * a0[i]
for n, (k, at, ab, c) in sorted(agg.items(), key=lambda x: -x[1][2]):
    if k and rx.search(n):
        c = c / ab
        print('BAD %-18s tris %4d area %5.1f%%  at (%.2f %.2f %.2f)' % (n, k, 100 * ab / at, c[0], -c[2], c[1]))
