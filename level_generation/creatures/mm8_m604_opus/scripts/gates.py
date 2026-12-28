"""The motion check in numbers on the game mesh, at every frame and half way between frames: what is inside what, wrists, jumps, planted feet and knees, starts and ends, floor. gates.py [clips]"""
import sys, os
from anim import *
import gearlib as SW
from geo import tri
d = np.load(P / os.environ.get('CL', 'work/clips.npz')); ALL = sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); names = sys.argv[1:] or ALL; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]; fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; am = np.maximum(ARM['L'], ARM['R']); vset = lambda *b: np.nonzero(np.isin(BASE, b))[0]
TRUNK_ = np.vstack([fc('Skin')[am[fc('Skin')].max(1) < .3], fc('Belt')]); HEADF = fc('Head'); MAN, LOI, KNE = vset('Mantle'), vset('LoinF', 'LoinB'), {s: np.nonzero(PT == f'Knee.{s}')[0] for s in 'LR'}; js, jt = ix['Sword'], ix['Socket_SwordTip']; ALLB = np.vstack([fc('Skin', 'Belt', 'Armlet', 'AnkleRing')]); LEGF = {s: fc('Skin')[r.W[:, kin(f'B_{s}_Thigh')].sum(1)[fc('Skin')].min(1) > .5] for s in 'LR'}; THI = {s: fc('Skin')[r.W[:, [ix[f'B_{s}_Thigh']]].sum(1)[fc('Skin')].min(1) > .8] for s in 'LR'}
SV, SP, o = [], [], 0
for k_, (x, f, _) in SW.LO.p.items(): f = tri(f); SV.append(x); SP += [x, x[f].mean(1), x[f][:, [0, 1]].mean(1), x[f][:, [1, 2]].mean(1)]
SV, SP = np.vstack(SV), np.vstack(SP); BL_ = SP[np.abs(SP[:, 1]) > .062]; OWN = fc('Skin')[(ARM['R'][fc('Skin')].min(1) > .5) & (HB['R'][fc('Skin')].max(1) < .05)]
def dep(X, q_, f, lim=.05): dd, i, q, _, n = Tree(X, f).near(q_, lim); so = ((q_ - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
def half(R, p):
    n = len(R); o, q = np.zeros((2 * n - 1,) + R.shape[1:]), np.zeros((2 * n - 1,) + p.shape[1:]); o[::2], q[::2] = R, p
    if n > 1:
        for j in range(R.shape[1]): o[1::2, j] = mix(R[:-1, j], R[1:, j], np.full(n - 1, .5))
        q[1::2] = (p[1:] + p[:-1]) / 2
    return o, q
RM, RL = dep(r.V, r.V[MAN], ALLB), dep(r.V, r.V[LOI], TRUNK_)
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; n = len(R); H, h = half(R, p); w = {}
    def add(k, m, f): m = round(1000 * float(m), 1); w[k] = max(w.get(k, (0, 0)), (m, f / 2))
    for f in range(len(H)):
        X = r.skin(H[f:f + 1], h[f:f + 1])[0]; S = BL_ @ H[f, js].T + h[f, js]
        for s in 'LR': add(f'hand{s}/body', dep(X, X[HV[s]], TRUNK_).max(), f); add(f'hand{s}/head', dep(X, X[HV[s]], HEADF).max(), f); add(f'forearm{s}/body', dep(X, X[FORE[s]], TRUNK_).max(), f); add(f'spikes{s}/thigh', dep(X, X[KNE[s]], THI[s])[r.V[KNE[s]][:, 1] < Bp[ix[f'B_{s}_Calf']][1] - .10].max(), f); add(f'spikes{s}/other leg', dep(X, X[KNE[s]], LEGF['R' if s == 'L' else 'L']).max(), f)
        add('sword/body', dep(X, S, TRUNK_).max(), f); add('sword/head', dep(X, S, HEADF).max(), f); add('sword/knee guards', dep(X, S, fc('Knee')).max(), f); add('sword/ankle rings, belt', dep(X, S, fc('AnkleRing', 'Belt')).max(), f); add('sword/loin', dep(X, S, fc('LoinF', 'LoinB')).max(), f); add('sword/own arm', dep(X, S, OWN).max(), f); add('sword/left arm', dep(X, S, fc('Skin')[ARM['L'][fc('Skin')].min(1) > .5]).max(), f); add('mantle in body', np.maximum(dep(X, X[MAN], ALLB, .04) - RM, 0).max(), f); add('mantle in head', dep(X, X[MAN], HEADF, .04).max(), f); add('loin in body', np.maximum(dep(X, X[LOI], TRUNK_, .09) - RL, 0).max(), f); add('chin in body', dep(X, X[vset('Head')][r.V[vset('Head')][:, 1] < -.2], np.vstack([TRUNK_, fc('Mantle')]), .04).max(), f)
    V = r.skin(R, p); print(f'== {c} {n} frames; mm deep @frame (halves too):', {k: v for k, v in w.items() if v[0] > .5}); z = V[..., 2]; lo = lambda a: (round(1000 * float(a.min()), 1), '@', int(a.argmin())); zs = np.stack([(SV @ R[f, js].T + p[f, js])[:, 2].min() for f in range(n)]); so = np.isin(BASE, ('Skin', 'Head', 'Knee', 'Belt')); print('   floor, lowest mm: body', *lo(z[:, so].min(1)), 'mantle', *lo(z[:, MAN].min(1)), 'loin', *lo(z[:, LOI].min(1)), 'sword', *lo(zs), '; highest low point', round(1000 * float(z[:, so].min(1).max()), 1), '; crown at frame 0', round(float(z[0].max()), 4))
    rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); ch = np.array([x.startswith(('B_Mantle', 'B_Loin')) for x in NM]); gear_ = np.isin(NM, ('Sword', 'Socket_SwordTip')); o = []
    if n > 1:
        for m in (~ch & ~gear_, ch): a_ = np.where(m[None], al, 0); k = np.unravel_index(a_.argmax(), a_.shape); o += [round(float(a_.max()), 1), NM[k[1]], int(k[0])]
    b = {s: bend_of(R, s) for s in 'LR'}; print('   largest joint step deg', o, '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()}, 'roll', {s: (round(float(v[2].min())), round(float(v[2].max()))) for s, v in b.items()})
    kd = {s: knee_dir(p, s, R) for s in 'LR'}; o = {}
    for s in 'LR': a_ = (kd[s][0] - kd[s][1] + 180) % 360 - 180; on = V[:, SOLES[s], 2].min(1) < .012; on &= kd[s][2] > .012; o[s] = f'{a_[on].min():.0f}..{a_[on].max():.0f}' if on.any() else '-'
    print('   knee against its planted foot, degrees from above (+ his left):', o)
    if c in ('Standing', 'Hit', 'Fidget', 'Attack'): print('   balls of the feet move mm', {s: round(1000 * float(np.linalg.norm(p[:, ix[f'B_{s}_Toe0']] - p[0, ix[f'B_{s}_Toe0']], axis=1).max()), 1) for s in 'LR'}); S_ = r.skin(R0[None], p0[None])[0]; e = lambda q: (round(1000 * float(np.linalg.norm(V[q] - S_, axis=1).max()), 1), str(PT[np.linalg.norm(V[q] - S_, axis=1).argmax()])); print('   start / end against Standing mm', e(0), e(-1))
    if c in ('Walk2', 'Jog', 'Sprint', 'Standing'): print('   loop mm', round(1000 * float(np.linalg.norm(V[0] - V[-1], axis=1).max()), 2))
