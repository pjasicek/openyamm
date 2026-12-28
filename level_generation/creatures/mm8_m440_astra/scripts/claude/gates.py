"""Body against itself, club, floor on every frame of every clip, as drawn (mm). gates.py [clips]. Depth = how far a point of A lies under the surface of B (nearest skin point and its normal, only within 90 mm)."""
import sys
from posed import *
from scipy.spatial import cKDTree
d = dict(np.load(P / 'work/c/skin.npz')); q = d['f']; T = np.vstack([q[:, [0, 1, 2]], q[:, [2, 3, 0]]]); m = dict(np.load(P / 'work/c/M440.npz')); parts = d['parts'].astype(str); gp = m['parts'].astype(str); own = np.array(J)[d['j'][np.arange(len(d['j'])), d['w'].argmax(1)]]
def at(o, *k): return np.isin(own, [b for b in J if any(x in b for x in k)])
trunk = (d['arm'] < .02) & (d['hk'] < .05) & ~at(0, 'Head', 'Jaw', 'Neck'); arm = {s: at(0, f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger') & (d['arm'] > .9) for s in 'RL'}; head = d['hk'] > .8; legs = {s: at(0, f'B_{s}_Thigh', f'B_{s}_Calf') & (d['leg'] > .8) & (d['vb'][:, 1] < 760) for s in 'RL'}
helm = np.isin(gp, ['Helmet', 'Horn', 'Horn base', 'Crest']); horn = np.isin(gp, ['Horn']); spike = np.isin(gp, ['Spike'])
c0 = np.load(P / 'work/c/Club.npz'); cf = c0['f']; ncl = len(c0['v']); rng = np.random.default_rng(1)
def depth(a, vb, nb, mask, reach=90.):
    t = cKDTree(vb[mask]); D, i = t.query(a); s, n = vb[mask][i], nb[mask][i]; h = ((a - s) * n).sum(1); h[D > reach] = 99; h[(D > 1.6 * np.maximum(-h, 1)) & (h < 0) & (D > 25)] = 99; return max(0., -h.min()) if len(h) else 0.
def turn(p, r, a, b):
    """the game turns the head by a (side) and b (up); half of it on the neck"""
    p, r = p.copy(), r.copy(); H, N_, Jw = (J.index(k) for k in ('B_Head', 'B_Neck', 'Jaw')); Q = fit.ry(a) @ fit.rx(b); o = p[H].copy(); r[H] = Q @ r[H]; r[Jw] = Q @ r[Jw]; p[Jw] = o + Q @ (p[Jw] - o); return p, r
print('%-9s %6s %6s | %s' % ('clip', 'body', 'club', 'deepest contact in mm (frame)'))
for role in sys.argv[1:] or ['Standing', 'Walking', 'Running', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead']:
    p, r = clip(role); w = {}; low = [1e9, 1e9]
    def note(k, v, i):
        if v > w.get(k, (0, 0))[0]: w[k] = (v, i)
    for i in range(0, len(p), 1 if role in ('Attack', 'Hit') else 2):
        v = fit.skinned(d['vb'] / 1000, d['j'], d['w'], p[i], r[i]) * 1000; n = normals(v, T)[0]; g_ = fit.skinned(m['vb'] / 1000, m['j'], m['w'], p[i], r[i]) * 1000; cv, _ = club(role, i); tri = cv[cf]; cs = np.vstack([cv, tri.mean(1)]); shaft = np.linalg.norm(cs - p[i][J.index('Club')] * 1000, axis=1) > 230
        low = [min(low[0], g_[:, 1].min()), min(low[1], cv[:, 1].min())]
        note('club-trunk', depth(cs[shaft], v, n, trunk), i); note('club-legs', depth(cs[shaft], v, n, legs['R'] | legs['L']), i); note('club-head', depth(cs[shaft], v, n, head), i); note('club-arm L', depth(cs[shaft], v, n, arm['L']), i); note('club-forearm R', depth(cs[shaft], v, n, arm['R']), i)
        for s in 'RL': note('arm ' + s + '-trunk', depth(v[arm[s]][::3], v, n, trunk), i); note('arm ' + s + '-legs', depth(v[arm[s]][::3], v, n, legs['R'] | legs['L']), i); note('arm ' + s + '-head', depth(v[arm[s]][::3], v, n, head), i)
        for a, b in [(0, 0)] + ([] if role in ('Death', 'Dead') else [(25, 15), (-25, 15), (25, -15), (-25, -15)]):
            if (a, b) != (0, 0) and i % 4: continue
            pp, rr = turn(p[i], r[i], a, b) if a else (p[i], r[i]); k = helm if a == 0 else helm; hv = fit.skinned(m['vb'][k] / 1000, m['j'][k], m['w'][k], pp, rr) * 1000; note('helmet-body' + (' turned' if a else ''), depth(hv, v, n, trunk | (d['arm'] > .05) & ~arm['R'] & ~arm['L']), i)
            if a: fv = v[head][::4]; Q = rr[J.index('B_Head')] @ r[i][J.index('B_Head')].T; o = p[i][J.index('B_Head')] * 1000; fv = (fv - o) @ Q.T + o; note('face-body turned', depth(fv[fv[:, 1] < fv[:, 1].max() - 60], v, n, trunk & (v[:, 2] > o[2] - 60)), i); note('spike-face turned', max(0., 12 - cKDTree(fv).query(g_[spike])[0].min()), i)
    print('%-9s %6.1f %6.1f | %s' % (role, *low, ', '.join('%s %.0f (%d)' % (k, *x) for k, x in w.items() if x[0] > 4)))
