"""The right arm in Death: the elbow's way round the line from shoulder to hand taken more slowly; hand, spear and everything else stay where they are."""
import os
from anim import *
def spin(R):
    j = ix['B_R_UpperArm']; ax_ = -R[:, j][:, :, 0]; o = [0.]
    for f in range(1, len(R)): o.append(float(Ro.from_matrix(R[f, j] @ R[f - 1, j].T).as_rotvec(degrees=True) @ ax_[f - 1]))
    return np.array(o)
def arm(R, p, most=11.):
    R0_ = R; n = len(R); u, f, h = (ix[f'B_R_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); S, H = p[:, u], p[:, h]; a = unit(H - S); e = p[:, f] - S; e = unit(e - a * (e * a).sum(1)[:, None]); g = [e[0]]
    for k in range(1, n): c = np.cross(a[k - 1], a[k]); l = np.linalg.norm(c); g.append(Ro.from_rotvec(c / max(l, 1e-9) * math.atan2(l, a[k - 1] @ a[k])).apply(g[-1]))
    g = np.array(g); b = np.cross(a, g); phi = np.unwrap(np.arctan2((e * b).sum(1), (e * g).sum(1))); x = phi.copy(); print('Death, right upper arm about its own axis before', np.abs(spin(R)).max().round(1), 'at', int(np.abs(spin(R)).argmax()))
    def make(x):
        po = g * np.cos(x)[:, None] + b * np.sin(x)[:, None]; Z = limb(R0_.copy(), p[:, 0], 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', H, po, .9999); T = twists(Z.copy())
        for j in ('B_R_ForearmTwist', 'B_R_UpperArmTwist'): Z[:, ix[j]] = T[:, ix[j]]
        for j in range(len(NM)): Z[0, j], Z[-1, j] = R0_[0, j], R0_[-1, j]
        return Z
    for it in range(400):                                      # the elbow gives way where the arm turns fastest, the frames beside it take their share
        Z = make(x); w = spin(Z); k = int(np.abs(w).argmax())
        if abs(w[k]) < most: break
        w = np.where(np.abs(w) > most - .5, w - np.sign(w) * (most - .5), 0); best = None
        for sg in (1, -1):
            d = np.radians(sg * w) * .5; y = x.copy(); y[1:-1] += gaussian_filter1d(np.r_[d[1:], 0] - d, 1.)[1:-1]; m = np.abs(spin(make(y))); m = float((np.maximum(m - most + .5, 0) ** 2).sum()); best = min(best, (m, y), key=lambda q: q[0]) if best else (m, y)
        x = best[1]
    Z = make(x); q = r.fk(Z, p[:, 0]); print('   after', np.abs(spin(Z)).max().round(1), 'in', it, 'rounds; elbow moved at most mm', round(1e3 * float(np.linalg.norm(q[:, f] - p[:, f], axis=1).max())), 'hand mm', round(1e3 * float(np.linalg.norm(q[:, h] - p[:, h], axis=1).max()), 1), spin(Z).round(1).tolist()[:16], flush=True); return Z, q
