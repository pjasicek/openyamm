"""The upper arm beside the vest: where it presses into the cloth the elbow swings out about the line from shoulder to hand, just far enough; hand, shoulder and the first and last frame of a clip stay.
Runs after tall.py. clear.py -> work/cr/clips.npz"""
import sys
from reik import *
from view import Model
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
import fast
f0 = P / 'work/cr/clips.npz'; c = dict(np.load(f0)); M = Model(face=False); arm = {s: np.flatnonzero((M.m == 'Skin') & np.isin(M.p[M.f[:, 0]], (f'Arm.{s}', f'Mail.{s}'))) for s in 'LR'}; vt = np.flatnonzero(np.isin(M.m, ('Vest', 'Trousers'))); ed = np.flatnonzero(np.isin(M.m, ('Vest', 'Trousers', 'Edge', 'Pouch', 'Tab', 'Guard')) | (M.p[M.f[:, 0]] == 'Quiver')); BC = ((1 / 3, 1 / 3, 1 / 3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7))
def hits(R, p, s):
    v, _ = M.pose(R, p, 1.); F = M.f[arm[s]]; fn = unit(np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]])); n = 0
    for b in BC: q = v[F[:, 0]] * b[0] + v[F[:, 1]] * b[1] + v[F[:, 2]] * b[2]; d = fast.cast(q, -fn, v, M.f[vt], far=False); i = np.flatnonzero(np.isfinite(d) & (d < .010)); u = fast.cast(q[i] + fn[i] * 1e-4, fn[i], v, M.f[ed], far=False) if len(i) else i; n += int((~(np.isfinite(u) & (u < .05))).sum()) if len(i) else 0      # the same test as poke.py
    return n
def swing(R, p, s, deg):
    a, b, h = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); q = unit(p[:, h] - p[:, a]); sg = 1. if s == 'L' else -1.; e = p[:, b] - p[:, a]; al = (e * q).sum(1)[:, None] * q; e = e - al; t = np.radians(deg); best = None
    o = [al + e * np.cos(t)[:, None] + np.cross(q, e) * (k * np.sin(t))[:, None] for k in (1, -1)]; k = np.where(sg * o[0][:, 0] >= sg * o[1][:, 0], 0, 1)[:, None]; Rk = R[:, h].copy(); p[:, b] = p[:, a] + np.where(k == 0, o[0], o[1]); limb(R, p, s, 'arm', .9999); R[:, h] = Rk
for k in [q for q in ('Walking', 'Walk2', 'Running', 'Jog', 'Hit', 'Attack', 'Fidget', 'Death') if q + '|R' in c]:
    n = len(c[k + '|R']); loop = k in ('Walking', 'Walk2', 'Running', 'Jog')
    for s in 'LR':
        need = np.zeros(n); h0 = [hits(c[k + '|R'][f], c[k + '|p'][f], s) for f in range(n)]; G_ = np.arange(0, 49, 8.)
        for f in np.flatnonzero(h0):
            r_ = []
            for g in G_:
                R, p = c[k + '|R'][f:f + 1].copy(), c[k + '|p'][f:f + 1].copy(); swing(R, p, s, np.array([g])); r_.append(hits(R[0], p[0], s))
                if not r_[-1]: break
            need[f] = G_[int(np.argmin(r_))]
        if not need.any(): continue
        m = 'wrap' if loop else 'nearest'; g = maximum_filter1d(need, 3, mode=m); g = gaussian_filter1d(g, 1.3, mode=m); fr = np.arange(n)
        if not loop: g = g * np.clip(np.minimum(fr, n - 1 - fr if k != 'Death' else fr) / 3., 0, 1)
        else: g[-1] = g[0]
        R, p = c[k + '|R'].copy(), c[k + '|p'].copy(); swing(R, p, s, g); on = np.flatnonzero(g > .01); R2, p2 = R.copy(), p.copy(); helpers(R2, p2)
        for i, nm in enumerate(NM):                       # helper joints of this arm only
            if nm.startswith(f'B_{s}_') and any(x in nm for x in ('UpperArmTwist', 'Elbow', 'Radius', 'ForearmTwist')): R[on, i], p[on, i] = R2[on, i], p2[on, i]
        h1 = [hits(R[f], p[f], s) for f in range(n)]; print(k, s, 'samples in the vest before', sum(h0), 'after', sum(h1), 'largest swing', g.max().round(0), 'left in frames', [(i, x) for i, x in enumerate(h1) if x]); c[k + '|R'], c[k + '|p'] = R, p
np.savez(f0, **c)
