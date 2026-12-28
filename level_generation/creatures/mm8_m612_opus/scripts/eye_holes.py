"""eye_holes.py [rig.npz]: rays on to both eyes from the front and with the head turned (yaw to 30, pitch to 15): area through which one looks past every front face, and where the ball comes out over the lid. mm2."""
import sys
from rt import *
r = Rig(sys.argv[1]) if len(sys.argv) > 1 else Rig(); T = r.V[r.F]; part = np.array(r.PN)[r.part][r.F[:, 0]]; k = (np.linalg.norm(T.mean(1) - [0, -.05, 1.55], axis=1) < .28); T, part = T[k], part[k]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; tot = 0
for yaw in (0, 20, -20, 30, -30):
    for pit in (0, 8, -8, 15):
        d = rz(np.radians(yaw))[0] @ rx(np.radians(pit))[0] @ np.array([0, 1., 0]); u = unit(np.cross(d, [0, 0, 1.])); w = np.cross(u, d); s = .001; g = np.arange(-.026, .0261, s); o = []
        for c in ([.036, -.15, 1.57], [-.036, -.15, 1.57]):
            O = np.array(c) - d * .4 + (np.stack(np.meshgrid(g, g), -1).reshape(-1, 2) @ np.stack([u, w])); h = np.cross(d, e2); a = (e1 * h).sum(1); m = a > 1e-12; H, A, E1, E2, T0 = h[m], a[m], e1[m], e2[m], T[m, 0]; hit = np.zeros(len(O), bool)
            for i in range(0, len(O), 2000): q = O[i:i + 2000, None] - T0; uu = (q * H).sum(2) / A; Q = np.cross(q, E1); vv = (Q @ d) / A; tt = (Q * E2).sum(2) / A; hit[i:i + 2000] = ((uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 0)).any(1)
            o.append(round(float((~hit).sum() * s * s * 1e6), 1))
        tot += sum(o); print(f'yaw {yaw:4d} pitch {pit:3d}: open left {o[0]}, right {o[1]}')
print('sum', round(tot, 1))
