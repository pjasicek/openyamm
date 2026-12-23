"""Where the spell leaves: palm.py [clip] [release s]: palm socket against the visible hand on the mesh, frames round the release: distance of the socket to the nearest hand
surface, height, reach in front, angle between the palm's own normal and straight ahead (-Y)."""
import sys, numpy as np, gate as g
cl = sys.argv[1] if len(sys.argv) > 1 else 'Cast'; f0 = round(float(sys.argv[2] if len(sys.argv) > 2 else .633) * 30); NM = g.NM; s = 'L'
for f in range(f0 - 3, f0 + 5):
    X = g.pose(cl, f); p = g.c[cl + '|p'][f]; k = NM.index('Socket_Palm_Left'); q = p[k]; i, l, h, m = (p[NM.index(f'B_L_{n}')] for n in ('Finger1', 'Finger4', 'Hand', 'Finger22')); n = np.cross(i - h, l - h); n /= np.linalg.norm(n); n *= np.sign(n @ (q - (i + l + h) / 3)) or 1      # towards the socket
    d = np.linalg.norm(X[g.HAND[s].v] - q, axis=1).min(); print(f, round(f / 30, 3), 'socket to hand mm', round(d * 1000), 'z', q[2].round(2), 'in front m', round(-q[1], 2), 'x', q[0].round(2), 'palm normal', n.round(2), 'off ahead deg', round(float(np.degrees(np.arccos(np.clip(-n[1], -1, 1))))), '<- release' if f == f0 else '')
