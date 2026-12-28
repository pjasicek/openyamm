"""y4.py [go]: Y4 after panel 3: the two outer corner joints of the rear strip in Jog go a little inwards before the heel rises and come back when it has passed. Only these joints' keys; reads work/tmp/clips_y4_before.npz, writes work/clips.npz with go.
Prints how deep the strip's points and face middles lie in calf, cuff and foot, frame by frame, before and after."""
import sys, shutil
from geo import *
import rt
r = rt.Rig('work/rig.npz'); SRC = P / 'work/tmp/clips_y4_before.npz'
if not SRC.exists(): shutil.copy(P / 'work/clips.npz', SRC)
d = dict(np.load(SRC)); F = r.g['f']; lab = np.full(len(F), '', 'U24')
for k in ('Body', 'Head'): q = np.load(P / f'work/frozen/geo_{k}.npz'); lab[q['fid']] = q['lab']
ST = F[np.isin(lab, ['LoinB', 'LoinBIn'])]; sv = np.unique(ST); LEG = {s: F[np.isin(lab, [f'Leg.{s}', f'Foot.{s}', f'AnkleRing.{s}', f'Knee.{s}'])] for s in 'LR'}
J = [i for i, n in enumerate(r.NM) if 'LoinB' in n]
def depth(R, p, n=1):
    X = r.skin(R, p); o = []
    for x in X:
        q = np.r_[x[sv], x[ST].mean(1), x[ST[:, [0, 1]]].mean(1), x[ST[:, [1, 2]]].mean(1)]; h = []
        for s in 'LR': t = Tree(x, LEG[s]); d_ = t.signed(q, .045); d_ = np.where((np.abs(d_) < .044) & (d_ < 0) & t.inside(q), -d_, 0); h.append(d_)
        o.append(h)
    return np.array(o)
if __name__ == '__main__':
    for i in J: w = r.W[:, i]; print(i, r.NM[i], r.Bp[i].round(3).tolist(), 'points', int((w > .3).sum()))
    X = r.skin(d['Jog|R'], d['Jog|p']); low = [v for v in sv if r.V[v, 2] < .80]; print('lowest points', [(int(v), r.V[v].round(3).tolist(), [(r.NM[j], round(float(r.W[v, j]), 2)) for j in np.argsort(-r.W[v])[:2]]) for v in sorted(low, key=lambda v: r.V[v, 2])[:14]]); hl = [r.ix[f'B_{s}_Foot'] for s in 'LR']
    for s, sg in (('L', 1), ('R', -1)): j = max(J, key=lambda i: sg * r.Bp[i][0] - r.Bp[i][2]); print('corner joint', r.NM[j], 'heel', s, 'distance mm', (np.linalg.norm(d['Jog|p'][:, j] - d['Jog|p'][:, r.ix[f'B_{s}_Foot']], axis=1) * 1e3).round().astype(int).tolist())
    a = depth(d['Jog|R'], d['Jog|p']); print('mm L', (a[:, 0].max(1) * 1e3).round().astype(int).tolist()); print('mm R', (a[:, 1].max(1) * 1e3).round().astype(int).tolist()); print('points over 2 mm L', (a[:, 0] > .002).sum(1).tolist(), 'R', (a[:, 1] > .002).sum(1).tolist())
    n = len(d['Jog|R']) - 1; t = np.arange(n + 1)
    def bump(c, up, dn): q = (t - c + n / 2) % n - n / 2; return np.where(q < 0, ss(-up, 0, q), 1 - ss(0, dn, q))
    def moved(aL, aR, back, up, dn, cL, cR, b3=.4):
        p = d['Jog|p'].copy(); pel = d['Jog|R'][:, r.ix['B_Pelvis']] @ r.BR[r.ix['B_Pelvis']].T
        for nm, a, c, sg in (('B_LoinBB', aL, cL, -1), ('B_LoinBA', aR, cR, 1)):
            b = bump(c, up, dn)[:, None]; v = np.einsum('nab,b->na', pel, np.array([sg * a, back, 0.])); p[:, r.ix[nm + '4']] += b * v; p[:, r.ix[nm + '3']] += b * v * b3
        return p
    if 'scan' in sys.argv:
        for cL, cR in ((6.5, 18), (7, 18.5)):
            for up, dn in ((3, 4), (4, 4)):
                for a in (0, .015, .025, .035, .045):
                    for back in (0, .01, -.01): q = depth(d['Jog|R'], moved(a, a, back, up, dn, cL, cR)); print(cL, up, dn, a, back, 'mm', [round(float(q[:, i].max() * 1e3), 1) for i in (0, 1)], 'points over 1 mm', [int((q[:, i] > .001).sum()) for i in (0, 1)], flush=True)
    if 'go' in sys.argv:
        p = moved(.028, .038, 0., 4, 4, 6.5, 18); R = d['Jog|R']; half = lambda x: (x[:-1] + x[1:]) / 2; Rh = np.array([rt.Slerp([0, 1], rt.Ro.from_matrix(np.stack([R[k, j], R[k + 1, j]])))(.5).as_matrix() for k in range(n) for j in range(R.shape[1])]).reshape(n, R.shape[1], 3, 3)
        for nm, q in (('before', d['Jog|p']), ('now', p)):
            o = depth(R, q); h = depth(Rh, half(q)); X = r.skin(R, q); lp = np.concatenate([X[-1:] * [1, 1, 1], X[1:]]); st = np.linalg.norm(X[1:, sv] - X[:-1, sv], axis=2).max(1); e = np.unique(np.sort(np.vstack([ST[:, :2], ST[:, 1:]]), 1), axis=0); L_ = np.linalg.norm(X[:, e[:, 0]] - X[:, e[:, 1]], axis=2) / np.maximum(np.linalg.norm(r.V[e[:, 0]] - r.V[e[:, 1]], axis=1), .004); print(nm, 'deepest mm', [round(float(max(o[:, i].max(), h[:, i].max()) * 1e3), 1) for i in (0, 1)], 'half frames too | fastest point mm a frame', (st * 1e3).round().astype(int).tolist(), '| edges', L_.min().round(2), L_.max().round(2), '| loop gap mm', round(float(np.abs(X[0] - X[-1]).max() * 1e3), 2), '| lowest strip point', X[:, sv, 2].min().round(3))
        c = dict(np.load(P / 'work/clips.npz')); c['Jog|p'] = p.astype(c['Jog|p'].dtype); np.savez_compressed(P / 'work/clips.npz', **c); print('written, changed joints', [r.NM[i] for i in np.flatnonzero(np.abs(p - d['Jog|p']).max((0, 2)) > 1e-6)])
