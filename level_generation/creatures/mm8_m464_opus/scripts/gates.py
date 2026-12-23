"""The motion check in numbers, on the real mesh at every frame of every clip: hands and sleeves against body, head and the other arm; everything against the floor; wrists; jumps; planted feet; starts and ends; collar, hair and jacket fronts; openings (back faces a camera would see). gates.py [clips]"""
import json, sys
from anim import *
from geo import view
from scipy.ndimage import label
d = np.load(P / 'work/clips.npz'); ALL = sorted({k.split('|')[0] for k in d.files}); names = sys.argv[1:] or ALL; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]; bad = 0
GRP = {'body': F[np.isin(BASE[F[:, 0]], ('Jacket', 'Top', 'Sash', 'TabLow', 'TabGreen', 'TabBlack', 'Trousers', 'Collar', 'Boot')) & (PT[F[:, 0]] != 'Jacket.lining')], 'head': F[np.isin(BASE[F[:, 0]], ('Head', 'Hair', 'Locks'))]}
CUFF = {s: np.nonzero((PT == 'Sleeve.' + s) & (r.W[:, ix[f'B_{s}_ForearmTwist']] > .5))[0] for s in 'LR'}; COL = np.nonzero((BASE == 'Collar') & (r.V[:, 2] > np.where(r.V[:, 1] > 0, 1.405, 1.385)))[0]; HD = F[np.isin(BASE[F[:, 0]], ('Head',))]; hem = json.loads((P / 'work/hem.json').read_text()); TIPS = np.nonzero(PT == 'Hair')[0][hem:2 * hem]; COLF = F[BASE[F[:, 0]] == 'Collar']; TOPF = F[np.isin(BASE[F[:, 0]], ('Top', 'Sash'))]; JK = np.nonzero((PT == 'Jacket') & (r.V[:, 2] < 1.29))[0]
def dep(X, idx, f, lim=.036): T = Tree(X, f); dd, i, q, _, n = T.near(X[idx], lim); so = ((X[idx] - q) * n).sum(1); so = np.where((i < 0) | (so > 0), 0, dd); return so
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; V = r.skin(R, p); n = len(V); w = {}
    for f in range(n):
        X = V[f]
        for s in 'LR':
            for g, fc in GRP.items():
                for nm, idx in (('hand', HV[s]), ('cuff', CUFF[s]), ('sleeve', FORE[s])): m = 1000 * dep(X, idx, fc).max(); k = (nm + s, g); w[k] = max(w.get(k, (0, 0)), (round(float(m), 1), f))
        m = 1000 * dep(X, np.r_[HV['L'], CUFF['L']], FA['R']).max(); w[('armL', 'armR')] = max(w.get(('armL', 'armR'), (0, 0)), (round(float(m), 1), f)); m = 1000 * dep(X, COL, HD, .02).max(); w[('collar', 'head')] = max(w.get(('collar', 'head'), (0, 0)), (round(float(m), 1), f)); m = 1000 * dep(X, TIPS, COLF, .007).max(); w[('nape', 'collar')] = max(w.get(('nape', 'collar'), (0, 0)), (round(float(m), 1), f)); m = 1000 * dep(X, JK, TOPF, .02).max(); w[('jacket', 'top')] = max(w.get(('jacket', 'top'), (0, 0)), (round(float(m), 1), f))
    print(f'== {c} {n} frames; mm deep @frame:', {f'{a}/{b}': v for (a, b), v in w.items() if v[0] > 0} or 'nothing touches')
    if c == 'Dead': tp_ = r.g['w'].argmax(1); print('   lying, lowest point of each part mm', {NM[b][2:]: int(round(1000 * float(V[-1][tp_ == b, 2].min()))) for b in range(len(NM)) if 'Finger' not in NM[b] and (tp_ == b).any()})
    z = V[..., 2]; print('   floor: lowest mm', round(1000 * float(z.min()), 1), '@', int(z.min(1).argmin()), 'highest low point mm', round(1000 * float(z.min(1).max()), 1)); T_ = R[:-1].transpose(0, 1, 3, 2) @ R[1:]; an = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); k = np.unravel_index(al.argmax(), al.shape); b = {s: bend_of(R, s) for s in 'LR'}
    print('   largest joint step', round(float(al.max()), 1), 'deg', NM[k[1]], '@', int(k[0]), '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()})
    if c in ('Standing', 'Attack', 'Hit', 'Fidget'): sl = max(np.linalg.norm(p[:, ix[f'B_{s}_{x}']] - p[0, ix[f'B_{s}_{x}']], axis=1).max() for s in 'LR' for x in ('Foot', 'Toe0')); print('   feet slide mm', round(1000 * float(sl), 2))
    if c not in ('Walking', 'Running', 'Dead'): e = lambda q: round(1000 * float(np.linalg.norm(V[q] - r.skin(R0[None], p0[None])[0], axis=1).max()), 2); print('   start / end against Standing mm', e(0), '-' if c == 'Death' else e(-1))
    if c in ('Walking', 'Running', 'Standing'): print('   loop mm', round(1000 * float(np.linalg.norm(V[0] - V[-1], axis=1).max()), 2))
    tot, wo = 0, []                                            # openings: back faces that face a camera, share of the figure's pixels
    for f in np.unique(np.linspace(0, n - 1, 8 if n > 31 else 6).round().astype(int)):
        for v, (az, el) in dict(f=(0, 0), fl=(40, 0), l=(90, 0), bl=(140, 0), b=(180, 0), br=(-140, 0), rr=(-90, 0), fr=(-40, 0), up=(0, 40), upb=(180, 40), dn=(25, -40), dnb=(-150, -40)).items():
            im = view(V[f], F, (.2, .5, .3), az, el, p[f, 0], 2.1, 700, cull=True, ss=1); h = (im[..., 0] > .30) & (im[..., 2] > .30) & (im[..., 1] < .10); lb, k = label(h, np.ones((3, 3))); a = max(np.bincount(lb.ravel())[1:], default=0); tot += h.sum(); wo.append((int(a), int(f), v))
    print('   openings: back-face pixels', int(tot), 'largest', sorted(wo)[-4:], flush=True)
