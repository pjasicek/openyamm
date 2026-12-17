"""Which body part a run_gates penetration row hits: the scimitar's real mesh (node-frame glTF vertices) or a body
vertex, posed by the dump FK at a time (30 fps keys, linear between), against the nearest body vertices.
Usage: python3 contact_probe.py <clips npz> <time s> [prop vertex ids...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'gates'))
import rider_fk as F  # noqa: E402
import rider_clips_solve as S  # noqa: E402
import run_gates as G  # noqa: E402

R = S.R
I = R.i
C = np.load(sys.argv[1], allow_pickle=True)
t = float(sys.argv[2])
ids = [int(x) for x in sys.argv[3:]]
clip = 'AttackMelee'
x = t * R.fps
i = min(int(np.floor(x)), R.nframes(clip) - 2)
u = x - i


def lerp(A_, B_, u):
    O = A_.copy()
    for k in range(len(A_)):
        O[k][:3, :3] = F.slerp_R(A_[k][:3, :3], B_[k][:3, :3], u)
        O[k][:3, 3] = (1 - u) * A_[k][:3, 3] + u * B_[k][:3, 3]
    return O


b0, b1 = R.carry.copy(), R.carry.copy()
b0[R.rider] = C['basis_' + clip][i]
b1[R.rider] = C['basis_' + clip][i + 1]
P = R.fk(lerp(R.wolf_pose(clip, i), R.wolf_pose(clip, i + 1), u), lerp(b0, b1, u))
prop = G.Glb(HERE.parent / 'export' / 'check' / 'rider_scimitar_tex_v1.glb')
mesh = [m for m in G.load_meshes(prop) if '/colour0' in m.label][0]
pv = G.transform(np.linalg.inv(G.C), mesh.rest)
M = P[I('Sword')]
world = (M[:3, :3] @ pv.T).T + M[:3, 3]
V = R.skin(P)
names = np.array(R.names)
dom = names[R.W.argmax(1)]
tree = cKDTree(V)
d, j = tree.query(world)
k = int(d.argmin())
print(f't {t:.4f} prop nearest body: prop v{k} node {np.round(pv[k], 3)} -> {dom[j[k]]} group {R.group[j[k]]} '
      f'{d[k] * 100:.1f} cm')
ws = S.WolfSurf(P).signed(world)
print(f'prop vs wolf surface signed min {ws.min() * 100:.1f} cm at v{int(ws.argmin())} node {np.round(pv[int(ws.argmin())], 3)}')
for v in ids:
    print(f'prop v{v} node {np.round(pv[v], 3)} nearest {dom[j[v]]} group {R.group[j[v]]} {d[v] * 100:.1f} cm, '
          f'wolf signed {ws[v] * 100:.1f} cm')
