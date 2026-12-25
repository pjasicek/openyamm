"""The motion check in numbers, on the game mesh at every frame of every clip: hands and forearms against body, head and the other arm; the drawn legs against the cloth, braid and earrings against the body, the blade against everything but its hand; wrists; jumps; planted feet; starts and ends; floor. gates.py [clips]"""
import sys
from anim import *
import knife as KN
d = np.load(P / 'work/clips.npz'); ALL = sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); names = sys.argv[1:] or ALL; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]
lin = np.char.endswith(PT, 'lining') | np.char.endswith(PT, 'edge'); fc = lambda *b: F[np.isin(BASE[F[:, 0]], b) & ~lin[F[:, 0]]]; HEADF, LEGF = fc('Head', 'Hair'), F[np.char.startswith(PT[F[:, 0]], 'Leg')]; SKIRTF = fc('Skirt'); SKV = np.nonzero(BASE == 'Skirt')[0]
BRV, ERV = np.nonzero(np.isin(BASE, ('Braid', 'BraidRings')) & (r.V[:, 2] < 1.36))[0], np.nonzero(BASE == 'Earrings')[0]; BODYF = fc('Blouse', 'Belly', 'Waistband', 'Sash', 'Arm', 'Skirt'); NECKF = fc('Head', 'Blouse', 'Sash', 'Arm'); KL = KN.parts(False); BLV = KL['Blade'][0]; BLD = np.vstack([BLV] + [BLV[tri_].mean(1) for tri_ in (np.array([q[:3] for q in KL['Blade'][1]]),)])
def dep(X, idx, f, lim=.05): q_ = X[idx] if np.ndim(idx) == 1 else idx; dd, i, q, _, n = Tree(X, f).near(q_, lim); so = ((q_ - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; V = r.skin(R, p); n = len(V); w = {}; KR, Kp = d[c + '|KR'], d[c + '|Kp']; hold = d[c + '|hold'] if c + '|hold' in d.files else (9, 9)
    def add(k, m, f): m = round(1000 * float(m), 1); w[k] = max(w.get(k, (0, 0)), (m, f))
    for f in range(n):
        X = V[f]
        for s in 'LR':
            for g, q in (('body', CORE), ('head', HEADF)): add(f'hand{s}/{g}', dep(X, HV[s], q).max(), f); add(f'forearm{s}/{g}', dep(X, FORE[s], q).max(), f)
            add(f'hand{s}/skirt', dep(X, HV[s], SKIRTF, .03).max(), f)
        add('armL/armR', dep(X, HV['L'], FA['R']).max(), f); add('cloth in legs', dep(X, SKV, LEGF, .04).max(), f); add('braid', dep(X, BRV, BODYF, .03).max(), f); add('earrings', dep(X, ERV, NECKF, .02).max(), f)
        if hold[0] < f / 30 < hold[1]:
            B = BLD @ KR[f].T + Kp[f]; far = min(f / 30 - hold[0], hold[1] - f / 30)
            for k, q in (('blade/body', CORE), ('blade/head', HEADF), ('blade/skirt', SKIRTF), ('blade/arm', FA['L']), ('blade/own arm', F[(PT[F[:, 0]] == 'Arm.R') & (HB['R'][F].max(1) < .05)])): m = dep(X, B, q, .06).max(); add(k + (' while drawn or put away' if far < .11 else ''), m, f)
    print(f'== {c} {n} frames; mm deep @frame:', {k: v for k, v in w.items() if v[0] > 0}); z = V[..., 2]; zk = np.stack([(BLD @ KR[f].T + Kp[f])[:, 2].min() for f in range(n)]); lo = lambda a: (round(1000 * float(a.min()), 1), '@', int(a.argmin()))
    print('   floor, lowest mm: body', *lo(z[:, SOLID].min(1)), 'skirt', *lo(z[:, SKV].min(1)), 'braid', *lo(z[:, BRV].min(1)), 'knife', *lo(zk), '; highest low point', round(1000 * float(z[:, SOLID].min(1).max()), 1))
    rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); ch = np.array([x.startswith(('B_Skirt', 'B_Braid', 'B_Ear')) for x in NM]); o = []
    for m in (~ch, ch): a_ = np.where(m[None] & (np.array(NM) != 'Knife')[None], al, 0); k = np.unravel_index(a_.argmax(), a_.shape); o += [round(float(a_.max()), 1), NM[k[1]], int(k[0])]
    b = {s: bend_of(R, s) for s in 'LR'}; print('   largest joint step deg', o, '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()})
    kd = {s: knee_dir(p, s, R) for s in 'LR'}; kr = {s: knee_dir(p0[None], s, R0[None]) for s in 'LR'}; o = {}
    for s in 'LR': a_ = (kd[s][0] - kd[s][1] + 180) % 360 - 180; on = V[:, np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0], 2].min(1) < .012; on &= kd[s][2] > .012; o[s] = (f'{a_[on].min():.0f}..{a_[on].max():.0f}' if on.any() else '-', 'Standing', round(float((kr[s][0] - kr[s][1])[0])), 'frames', int(on.sum()))
    print('   knee against its planted foot, degrees from above (+ her left):', o)
    if c in ('Standing', 'Hit', 'Fidget', 'Attack'): print('   feet move mm', {s: round(1000 * max(float(np.linalg.norm(p[:, ix[f'B_{s}_{x}']] - p[0, ix[f'B_{s}_{x}']], axis=1).max()) for x in ('Foot', 'Toe0')), 1) for s in 'LR'})
    if c not in ('Walk2', 'Jog', 'Sprint', 'Dead'): S_ = r.skin(R0[None], p0[None])[0]; e = lambda q: (round(1000 * float(np.linalg.norm(V[q] - S_, axis=1).max()), 1), PT[np.linalg.norm(V[q] - S_, axis=1).argmax()]); print('   start / end against Standing mm', e(0), '-' if c == 'Death' else e(-1))
    if c in ('Walk2', 'Jog', 'Sprint', 'Standing'): print('   loop mm', round(1000 * float(np.linalg.norm(V[0] - V[-1], axis=1).max()), 2))
    if c == 'Dead': tp_ = r.W.argmax(1); print('   lying, lowest point of each part mm', {NM[b][2:]: int(round(1000 * float(V[-1][tp_ == b, 2].min()))) for b in range(len(NM)) if 'Finger' not in NM[b] and (tp_ == b).any()})
