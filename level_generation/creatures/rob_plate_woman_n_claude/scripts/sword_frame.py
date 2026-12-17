"""The sword handle's direction in the hand frame at rest and in a few clip frames: fwd h (wrist -> MCP centroid),
across a (little -> index MCP, orthogonal to h), palmar n = a x h (a right hand on B_R_* names; Bip01 L is her right
hand, the same handedness as the B_R_* copy), the angle of the blade-ward handle axis to a, its tilt toward h and n,
the blade's width direction against h, and the handle's offset from the palm channel (kn - 1.2 cm h).
Args: <body glb> <prop glb (sword_ref.py)> <hand prefix e.g. 'Bip01 L '> [clip t ...]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model

unit = lambda v: v / np.linalg.norm(v)  # noqa: E731
bg = Glb(sys.argv[1]); m = Model(bg); names = [n.get('name') for n in bg.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
pg = Glb(sys.argv[2]); P = pg.accessor(pg.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
pre = sys.argv[3]
c = P.mean(0); ax, b1, b2 = np.linalg.svd(P - c, full_matrices=False)[2]
if (P @ ax).max() + (P @ ax).min() < 0: ax = -ax
hsel = np.abs(P @ ax + 0.01) < 0.07  # the handle span read from review/sword_a_profile.png
hc = P[hsel].mean(0); hax = np.linalg.svd(P[hsel] - hc, full_matrices=False)[2][0]
if hax @ ax < 0: hax = -hax


def report(label, W):
    wr = W[ni[pre + 'Hand']][:3, 3]
    mcp = np.array([W[ni[pre + f]][:3, 3] for f in ('Index1', 'Middle1', 'Ring1', 'Pinky1')])
    kn = mcp.mean(0); h = unit(kn - wr); a = mcp[0] - mcp[-1]; a = unit(a - h * (a @ h)); n = np.cross(a, h)
    S = W[ni['Sword']]; A = unit(S[:3, :3] @ hax); B1 = unit(S[:3, :3] @ b1); C = S[:3, :3] @ hc + S[:3, 3]
    ch = kn - 0.012 * h; d = C - ch; d = d - A * (d @ A)
    print(f'{label:18s} axis.a {np.degrees(np.arccos(np.clip(A @ a, -1, 1))):5.1f} deg  (h {A @ h:+.2f} n {A @ n:+.2f} a {A @ a:+.2f})'
          f'  width.h {abs(B1 @ h):.2f}  handle off channel h {d @ h * 100:+.1f} a {d @ a * 100:+.1f} n {d @ n * 100:+.1f} cm'
          f'  kn along handle {(kn - C) @ A * 100:+.1f} cm')


report('rest', m.world({}))
args = sys.argv[4:]

for i in range(0, len(args), 2):
    t = float(args[i + 1])
    report(f'{args[i]} {t:.2f}', m.world(m.sample(args[i], t)))
