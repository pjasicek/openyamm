"""The motion check in numbers on the game mesh, at every frame and half way between frames: what is inside what (hands, rock, hide, locks); wrists; jumps; planted feet and the knees over them; starts and ends; floor. gates.py [clips]"""
import sys, os
from anim import *
from anim import _j
from geo import Mesh, tri
d = np.load(P / os.environ.get('CL', 'work/clips.npz')); ALL = sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); names = sys.argv[1:] or ALL; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]
fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; am = np.maximum(ARM['L'], ARM['R']); SK = fc('Skin'); TRUNK_ = SK[am[SK].max(1) < .3]; hw = _j('B_Head', 'B_Jaw', 'B_Lip'); HEADF = TRUNK_[hw[TRUNK_].min(1) > .5]; BODYF = TRUNK_[hw[TRUNK_].max(1) < .5]; LEG = np.vstack([BODYF, fc('Boot', 'BootCuff')]); vset = lambda *b: np.nonzero(np.isin(BASE, b))[0]
LOIN, LOCK, DISC = vset('Hide'), vset('Whisker', 'Hair'), vset('Disc'); q = Mesh.load(P / 'work/boulder.npz').p; RV, RF = next((x, tri(f)) for x, f, _ in q.values()); RP = np.vstack([RV, RV[RF].mean(1)])
def dep(X, q_, f, lim=.05): dd, i, q, _, n = Tree(X, f).near(q_, lim); so = ((q_ - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
def half(R, p):
    """every frame and the one half way, as the game blends them"""
    n = len(R); o, q = np.zeros((2 * n - 1,) + R.shape[1:]), np.zeros((2 * n - 1,) + p.shape[1:]); o[::2], q[::2] = R, p
    if n > 1:
        for j in range(R.shape[1]): o[1::2, j] = mix(R[:-1, j], R[1:, j], np.full(n - 1, .5))
        q[1::2] = (p[1:] + p[:-1]) / 2
    return o, q
REST = {k: dep(r.V, r.V[i], f, .09) for k, i, f in (('hide', LOIN, LEG), ('hair', LOCK, BODYF), ('disc', DISC, BODYF))}
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; n = len(R); H, h = half(R, p); w = {}; vis = np.repeat(d[c + '|vis'], 2)[:2 * n - 1]
    def add(k, m, f): m = round(1000 * float(m), 1); w[k] = max(w.get(k, (0, 0)), (m, f / 2))
    for f in range(len(H)):
        X = r.skin(H[f:f + 1], h[f:f + 1])[0]
        for s in 'LR': o = 'R' if s == 'L' else 'L'; add(f'hand{s}/body', dep(X, X[HV[s]], LEG).max(), f); add(f'hand{s}/head', dep(X, X[HV[s]], HEADF).max(), f); add(f'forearm{s}/body', dep(X, X[FORE[s]], LEG).max(), f); add(f'hand{s}/other arm', dep(X, X[HV[s]], FA[o]).max(), f); add(f'calf {s}/other leg', dep(X, X[np.nonzero(np.isin(BASE, ('Boot', 'BootCuff')) & (_j(f'B_{s}_Calf', f'B_{s}_Foot') > .5))[0]], fc('Boot', 'BootCuff')[_j(f'B_{o}_Calf', f'B_{o}_Foot')[fc('Boot', 'BootCuff')].min(1) > .5]).max(), f)
        for k, i, fs in (('hide', LOIN, LEG), ('hair', LOCK, BODYF), ('disc', DISC, BODYF)): add(k + ' in body', np.maximum(dep(X, X[i], fs, .09) - REST[k], 0).max(), f)
        if vis[f]: B = RP @ H[f, JBO].T + h[f, JBO]; add('rock/body', dep(X, B, LEG, .09).max(), f); add('rock/head', dep(X, B, HEADF, .09).max(), f); Bv = RV @ H[f, JBO].T + h[f, JBO]; add('hand in rock', max(dep(Bv, X[HV[s]], RF, .09).max() for s in 'LR'), f); add('arm, cords in rock', dep(Bv, X[np.nonzero((am > .5) & ((HB['L'] + HB['R']) < .5))[0]], RF, .09).max(), f); add('head, hair in rock', dep(Bv, X[hw > .5], RF, .09).max(), f)
    V = r.skin(R, p); print(f'== {c} {n} frames; mm deep @frame (halves too):', {k: v for k, v in w.items() if v[0] > .5}, '| 0:', ' '.join(k for k, v in w.items() if v[0] <= .5)); z = V[..., 2]; lo = lambda a: (round(1000 * float(a.min()), 1), '@', int(a.argmin())); so = np.isin(BASE, ('Skin', 'Boot', 'Sole', 'Strap', 'BootCuff', 'Wrap')); lk = z[:, so].argmin(1)
    print('   floor, lowest mm: body', *lo(z[:, so].min(1)), PT[so][lk[z[:, so].min(1).argmin()]], 'hide', *lo(z[:, LOIN].min(1)), 'hair', *lo(z[:, LOCK].min(1)), '; highest low point', round(1000 * float(z[:, so].min(1).max()), 1))
    rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); ch = np.zeros(len(NM), bool); ch[CHAIN] = 1; no = np.arange(len(NM)) == JBO; o = []
    if n > 1:
        for m in (~ch & ~no, ch): a_ = np.where(m[None], al, 0); k = np.unravel_index(a_.argmax(), a_.shape); o += [round(float(a_.max()), 1), NM[k[1]], int(k[0])]
    b = {s: bend_of(R, s) for s in 'LR'}; print('   largest joint step deg', o, '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()})
    kd = {s: knee_dir(p, s, R) for s in 'LR'}; kr = {s: knee_dir(p0[None], s, R0[None]) for s in 'LR'}; o = {}
    for s in 'LR': a_ = (kd[s][0] - kd[s][1] + 180) % 360 - 180; on = V[:, SOLES[s], 2].min(1) < .012; on &= kd[s][2] > .012; o[s] = (f'{a_[on].min():.0f}..{a_[on].max():.0f}' if on.any() else '-', 'Standing', round(float((kr[s][0] - kr[s][1])[0])), 'frames', int(on.sum()))
    print('   knee against its planted foot, degrees from above (+ his left):', o)
    if c in ('Standing', 'Hit', 'Fidget', 'Attack'): print('   feet move mm', {s: round(1000 * max(float(np.linalg.norm(p[:, ix[f'B_{s}_{x}']] - p[0, ix[f'B_{s}_{x}']], axis=1).max()) for x in ('Foot', 'Toe0')), 1) for s in 'LR'})
    if c in ('Hit', 'Fidget', 'Attack', 'Death'): S_ = r.skin(R0[None], p0[None])[0]; e = lambda q: (round(1000 * float(np.linalg.norm(V[q] - S_, axis=1).max()), 1), str(PT[np.linalg.norm(V[q] - S_, axis=1).argmax()])); print('   start / end against Standing mm', e(0), '-' if c == 'Death' else e(-1))
    if c in ('Walking', 'Running', 'Jog', 'Sprint', 'Standing'): print('   loop mm', round(1000 * float(np.linalg.norm(V[0] - V[-1], axis=1).max()), 2))
    if c == 'Dead': tp_ = r.W.argmax(1); print('   lying, lowest point of each part mm', {NM[b][2:]: int(round(1000 * float(V[-1][tp_ == b, 2].min()))) for b in range(len(NM)) if 'Finger' not in NM[b] and (tp_ == b).any()})
