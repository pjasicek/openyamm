"""The shoulder blades glide round the cage: glide(R, p, loop) turns each blade per frame about its shoulder joint by the smallest angle that keeps it GAP outside the ribs and off the collar bone (distance fields), soft in time.
Clips that begin in the stand get the stand's own turn there, whatever comes after."""
import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
import rig
from rig import JI, JX, Ro
from bones import Bones
GAP, SIG = .0030, 1.6; _B = None
def glide(R, p, loop=False, again=False, SIG=SIG):
    """again: a second, narrow pass for what the smoothing left too close (Death, one frame)"""
    global _B; _B = _B or Bones(('Spine2', 'LeftScapula', 'RightScapula', 'LeftShoulder', 'RightShoulder')); B = _B; R = R.copy(); n = len(R); g = np.random.default_rng(1)
    for S in ('Left', 'Right'):
        j = JI[S + 'Scapula']; pts = B.p[S + 'Scapula']; pts = pts[g.permutation(len(pts))[:900]] - JX[j]; rib = B.p['Spine2']; rib = rib[(np.linalg.norm(rib - JX[j], axis=1) < .22)]; rib = rib[g.permutation(len(rib))[:1500]]; W = np.zeros((n, 3))
        for i in range(n):
            B.pose(R[i], p[i]); A, t = B.T['Spine2']; rw = rib @ A.T + t; c = R[i, j]
            def cost(w):
                Q = c @ Ro.from_rotvec(w).as_matrix(); x = pts @ Q.T + p[i, j]; B.T[S + 'Scapula'] = (Q, p[i, j] - Q @ JX[j]); d = B.dist('Spine2', x); e = B.dist(S + 'Scapula', rw); k = B.dist(S + 'Shoulder', x)
                return np.r_[w * 1.2, np.minimum(d - GAP, 0) / .0012 * .25, np.minimum(e - GAP, 0) / .0012 * .25, np.minimum(k + .0012, 0) / .0012 * .18]
            W[i] = least_squares(cost, np.zeros(3), diff_step=2e-3, x_scale=.05, max_nfev=25).x
        G = gaussian_filter1d(W[:-1], SIG, axis=0, mode='wrap') if loop else gaussian_filter1d(W, SIG, axis=0, mode='nearest')
        if loop: G = np.vstack([G, G[:1]])
        else: a = np.clip(1 - np.arange(n) / 4, 0, 1)[:, None]; G = G + (W[0] - G[0]) * a + (W[-1] - G[-1]) * a[::-1]
        R[:, j] = R[:, j] @ Ro.from_rotvec(G).as_matrix()
    if again: return glide(R, p, loop, False, .7)
    return R, p
