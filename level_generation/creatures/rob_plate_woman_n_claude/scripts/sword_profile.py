"""Profile of a sword prop GLB (from sword_ref.py) along its main axis, measured from the socket origin: per 1 cm
slice the extents across (two PCA directions), so the handle, guard and pommel can be read; plus where the hand
centre (the MCP centroid at rest, from the body GLB) falls along the axis. Args: <prop glb> [<body glb> <hand joint>]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model

g = Glb(sys.argv[1]); P = g.accessor(g.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
c = P.mean(0); U, S, Vt = np.linalg.svd(P - c, full_matrices=False); ax, b1, b2 = Vt
if (P @ ax).max() + (P @ ax).min() < 0: ax = -ax  # the blade is the long side; flip so +axis goes to the blade
s = P @ ax; u = P @ b1; v = P @ b2
print('AXIS', ax.round(3).tolist(), 'extent along axis from socket', round(s.min(), 3), round(s.max(), 3))
for a in np.arange(np.floor(s.min() * 100) / 100, s.max(), 0.01):
    m = (s >= a) & (s < a + 0.01)
    if not m.any(): continue
    print(f'{a:+.2f} w {(u[m].max() - u[m].min()) * 100:5.1f} t {(v[m].max() - v[m].min()) * 100:5.1f} '
          f'centre ({u[m].mean() * 100:+.1f}, {v[m].mean() * 100:+.1f}) cm n {int(m.sum())}')
if len(sys.argv) > 3:
    bg = Glb(sys.argv[2]); md = Model(bg); names = [n.get('name') for n in bg.json['nodes']]
    W = md.world({}); ni = {n: i for i, n in enumerate(names)}
    side = sys.argv[3]
    sock = W[ni['Sword']]; inv = np.linalg.inv(sock)
    for f in ('Index1', 'Middle1', 'Ring1', 'Pinky1', 'Thumb1'):
        k = ni.get(f'{side}{f}')
        if k is None: continue
        p = (inv @ W[k][:, 3])[:3]
        print(f'{f:8s} along {p @ ax:+.3f} across ({p @ b1 * 100:+.1f}, {p @ b2 * 100:+.1f}) cm')
    p = (inv @ W[ni[side + 'Hand']][:, 3])[:3]; print(f'wrist    along {p @ ax:+.3f} across ({p @ b1 * 100:+.1f}, {p @ b2 * 100:+.1f}) cm')
