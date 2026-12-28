"""The motion check in numbers on the game mesh, at every frame and half way between frames: what is inside what (hands, spear, buckler, cape, loin cloth, cords); wrists; jumps; planted feet and the knees over them; starts and ends; floor. gates.py [clips]"""
import sys
from anim import *
from geo import Mesh, tri
from proxy import PV, PLEG, PHIP, pskin
d = np.load(P / __import__('os').environ.get('CL', 'work/clips.npz')); ALL = sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); names = sys.argv[1:] or ALL; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]
fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; am = np.maximum(ARM['L'], ARM['R']); SK = fc('Skin'); TRUNK = SK[am[SK].max(1) < .3]; hw = r.W[:, ix['B_Head']]; HEADF = TRUNK[hw[TRUNK].min(1) > .5]; BODYF = TRUNK[hw[TRUNK].max(1) < .5]; LEGG = PLEG + len(r.V); vset = lambda *b: np.nonzero(np.isin(BASE, b))[0]
CAPE, LOIN, CORD, FUR = vset('Cape', 'CapeUnder'), vset('Loin'), vset('HipCord', 'HipBead'), PHIP + len(r.V); CAPEF, LOINF = fc('Cape', 'CapeUnder'), fc('Loin'); REST = {}
def gearm(n):
    V_, F_, o = [], [], 0
    for k_, (x, f, _) in Mesh.load(P / f'work/{n}.npz').p.items():
        if not k_.startswith('Strap'): V_.append(x); F_.append(tri(f) + o); o += len(x)
    V_, F_ = np.vstack(V_), np.vstack(F_); return V_, F_, np.vstack([V_, V_[F_].mean(1), V_[F_][:, [0, 1]].mean(1), V_[F_][:, [1, 2]].mean(1)])
SV, SF, SP = gearm('spear'); BV, BF, BP_ = gearm('buckler'); js, jb = ix['Spear'], ix['Buckler']; OWN = SK[(ARM['R'][SK].min(1) > .5) & (HB['R'][SK].max(1) < .05)]
def dep(X, q_, f, lim=.05): dd, i, q, _, n = Tree(X, f).near(q_, lim); so = ((q_ - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
def half(R, p):
    """every frame and the one half way, as the game blends them"""
    n = len(R); o, q = np.zeros((2 * n - 1,) + R.shape[1:]), np.zeros((2 * n - 1,) + p.shape[1:]); o[::2], q[::2] = R, p
    if n > 1:
        for j in range(R.shape[1]): o[1::2, j] = mix(R[:-1, j], R[1:, j], np.full(n - 1, .5))
        q[1::2] = (p[1:] + p[:-1]) / 2
    return o, q
X0 = np.vstack([r.V, PV])
for k_, idx, f in (('cape', CAPE, BODYF), ('loin', LOIN, np.vstack([BODYF, LEGG])), ('cord', CORD, np.vstack([BODYF, FUR]))): REST[k_] = dep(X0, X0[idx], f)      # what lies inside by design in the modelled pose (sewn edges)
bad = 0
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; n = len(R); H, h = half(R, p); w = {}; LEG = np.vstack([BODYF, LEGG])
    def add(k, m, f): m = round(1000 * float(m), 1); w[k] = max(w.get(k, (0, 0)), (m, f / 2))
    for f in range(len(H)):
        X = np.vstack([r.skin(H[f:f + 1], h[f:f + 1])[0], pskin(H[f:f + 1], h[f:f + 1])[0]]); S, B = SP @ H[f, js].T + h[f, js], BP_ @ H[f, jb].T + h[f, jb]; Bv = BV @ H[f, jb].T + h[f, jb]
        for s in 'LR': add(f'hand{s}/body', dep(X, X[HV[s]], LEG).max(), f); add(f'hand{s}/head', dep(X, X[HV[s]], HEADF).max(), f); add(f'forearm{s}/body', dep(X, X[FORE[s]], LEG).max(), f)
        add('spear/body', dep(X, S, LEG).max(), f); add('spear/head', dep(X, S, HEADF).max(), f); add('spear/own arm', dep(X, S, OWN).max(), f); add('spear/left arm', dep(X, S, SK[ARM['L'][SK].min(1) > .5]).max(), f); add('spear/buckler', dep(Bv, S, BF, .03).max(), f); add('spear/loin', dep(X, S, LOINF, .015).max(), f)
        add('buckler/body', dep(X, B, LEG).max(), f); add('buckler/head', dep(X, B, HEADF).max(), f); add('buckler/cape', dep(X, B, CAPEF, .02).max(), f); add('arm/buckler', dep(Bv, X[np.nonzero(ARM['L'] > .6)[0]], BF, .03).max(), f)
        add('cape in body', np.maximum(dep(X, X[CAPE], BODYF, .04) - REST['cape'], 0).max(), f); add('loin in legs', np.maximum(dep(X, X[LOIN], LEG, .09) - REST['loin'], 0).max(), f); a_ = dep(X, X[CORD], BODYF, .09); add('cords, visible part, true depth', a_[r.V[CORD][:, 2] < .78].max(), f); a_ = dep(X, X[LOIN], LEG, .09); add('loin, visible part, true depth', a_[r.V[LOIN][:, 2] < .78].max(), f)
    V = r.skin(R, p); print(f'== {c} {n} frames; mm deep @frame (halves too):', {k: v for k, v in w.items() if v[0] > .5}, '| 0:', ' '.join(k for k, v in w.items() if v[0] <= .5)); z = V[..., 2]; lo = lambda a: (round(1000 * float(a.min()), 1), '@', int(a.argmin())); zs, zb = (np.stack([(q @ R[f, j].T + p[f, j])[:, 2].min() for f in range(n)]) for q, j in ((SV, js), (BV, jb))); so = np.isin(BASE, ('Skin', 'Legging'))
    print('   floor, lowest mm: body', *lo(z[:, so].min(1)), 'cape', *lo(z[:, CAPE].min(1)), 'loin', *lo(z[:, LOIN].min(1)), 'spear', *lo(zs), 'buckler', *lo(zb), 'tassels', *lo(z[:, np.char.startswith(PT, 'Tassel')].min(1)), '; highest low point', round(1000 * float(z[:, so].min(1).max()), 1))
    rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); ch = np.array([x.startswith(('B_Cape', 'B_Loin', 'B_Cord', 'B_Tassel')) for x in NM]); gear_ = np.isin(NM, ('Spear', 'Buckler')); o = []
    if n > 1:
        for m in (~ch & ~gear_, ch): a_ = np.where(m[None], al, 0); k = np.unravel_index(a_.argmax(), a_.shape); o += [round(float(a_.max()), 1), NM[k[1]], int(k[0])]
    b = {s: bend_of(R, s) for s in 'LR'}; print('   largest joint step deg', o, '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()})
    kd = {s: knee_dir(p, s, R) for s in 'LR'}; kr = {s: knee_dir(p0[None], s, R0[None]) for s in 'LR'}; o = {}
    for s in 'LR': a_ = (kd[s][0] - kd[s][1] + 180) % 360 - 180; on = V[:, SOLES[s], 2].min(1) < .012; on &= kd[s][2] > .012; o[s] = (f'{a_[on].min():.0f}..{a_[on].max():.0f}' if on.any() else '-', 'Standing', round(float((kr[s][0] - kr[s][1])[0])), 'frames', int(on.sum()))
    print('   knee against its planted foot, degrees from above (+ his left):', o)
    if c in ('Standing', 'Hit', 'Fidget', 'Attack', 'Cast'): print('   feet move mm', {s: round(1000 * max(float(np.linalg.norm(p[:, ix[f'B_{s}_{x}']] - p[0, ix[f'B_{s}_{x}']], axis=1).max()) for x in ('Foot', 'Toe0')), 1) for s in 'LR'})
    if c not in ('Walk2', 'Jog', 'Sprint', 'Dead'): S_ = r.skin(R0[None], p0[None])[0]; e = lambda q: (round(1000 * float(np.linalg.norm(V[q] - S_, axis=1).max()), 1), str(PT[np.linalg.norm(V[q] - S_, axis=1).argmax()])); print('   start / end against Standing mm', e(0), '-' if c == 'Death' else e(-1))
    if c in ('Walk2', 'Jog', 'Sprint', 'Standing'): print('   loop mm', round(1000 * float(np.linalg.norm(V[0] - V[-1], axis=1).max()), 2))
    if c == 'Dead': tp_ = r.W.argmax(1); print('   lying, lowest point of each part mm', {NM[b][2:]: int(round(1000 * float(V[-1][tp_ == b, 2].min()))) for b in range(len(NM)) if 'Finger' not in NM[b] and (tp_ == b).any()})
