"""Layout of a right-side attachment from its left twin's layout: the right part's LOD0 goes into the left part's
frame through the body's rest pose mirrored across the centre plane (x -> -x), and every right triangle takes the
left LOD0 chart under it (tp_apply.lod1_uvs: nearest surface point within one chart). The right meshes are separate
exports (own vertex order and triangulation), so their own LOD0 keeps its geometry.
Usage: mirror_layout.py <body glb> <left lod0 npz> <left layout npz> <right lod0 npz> <left node> <right node> <out npz>"""
import sys
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import tp_common as C  # noqa: E402
import texture_quality as TQ  # noqa: E402

sys.modules.setdefault('pymeshlab', types.ModuleType('pymeshlab'))
from tp_apply import lod1_uvs  # noqa: E402

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

body, l_npz, l_lay, r_npz, l_node, r_node, out = sys.argv[1:8]
g = glb_pose.Glb(body)
m = glb_pose.Model(g)
world = m.world({})
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
WL, WR = world[names[l_node]], world[names[r_node]]
M = np.diag([-1.0, 1, 1, 1])
T = np.linalg.inv(WL) @ M @ WR                           # right local -> left local (mirrored)
Ld, LL, Rd = np.load(l_npz), np.load(l_lay), np.load(r_npz)
rp = Rd['pos'] @ T[:3, :3].T + T[:3, 3]
# refine: rigid ICP (the two exports are not exact mirror twins in the rest pose)
from scipy.spatial import cKDTree
tree = cKDTree(Ld['pos'])
for _ in range(30):
    _, nn = tree.query(rp)
    q = Ld['pos'][nn]
    a0, b0 = rp.mean(0), q.mean(0)
    U, _, Vt = np.linalg.svd((rp - a0).T @ (q - b0))
    R = (U @ Vt).T
    if np.linalg.det(R) < 0:
        Vt[-1] *= -1
        R = (U @ Vt).T
    rp = (rp - a0) @ R.T + b0
d, _ = tree.query(rp)
print(f'ICP residual median {np.median(d) * 1000:.1f} mm, max {d.max() * 1000:.1f} mm')
rf = Rd['tri'][:, [0, 2, 1]]                              # reflection: flip winding for the normal test
chart = TQ.islands(LL['uv'], Ld['pos'][Ld['tri']])
uv, worst = lod1_uvs(Ld['pos'], Ld['tri'], LL['uv'], chart, rp, rf)
uv = uv[:, [0, 2, 1]]                                     # back to the right part's corner order
np.savez(out, uv=uv, tri=Rd['tri'], xyz=Rd['pos'][Rd['tri']], prim=Rd['prim'])
print('MIRROR', out, len(uv), f'worst {worst * 1000:.1f} mm')
