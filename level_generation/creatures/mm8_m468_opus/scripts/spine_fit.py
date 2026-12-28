"""Which way the webbing's spines must leave the arm at rest so that they point as on the sprite in Standing: prints angle round the arm and lean for parts.SP. Directions read off sa0 (front) and sa2 (side)."""
import rt, parts, numpy as np
from geo import P, un
r = rt.Rig('work/rig.npz'); c = np.load(P / 'work/clips.npz'); R, p = c['Standing|R'][0], c['Standing|p'][0]
WANT = {1: (8, 17, -5), 2: (17, 22, -17), 3: (11, 2, -13)}      # outwards, back, up (px)
for s, sd in (('L', 1), ('R', -1)):
    w = parts.Web(sd)
    for k, d in WANT.items():
        i, j = r.ix[f'B_{s}_Web{k}1'], r.par[r.ix[f'B_{s}_Web{k}1']]; M = R[j] @ r.BR[j].T; now = -R[i][:, 0]; d0 = M.T @ un(np.array([d[0] * sd, d[1], d[2]], float)); T, f, b = w.L.frame(w.x(parts.SP[k][0])); l = d0 @ T; q = d0 - T * l; print(s, k, 'now', now.round(2), 'wanted angle', round(float(np.degrees(np.arctan2(q @ b, q @ f))) * sd, 1), 'lean', round(float(l / np.linalg.norm(q)), 2), 'has', parts.SP[k][1:3])
