"""Step 2c: the hanging cloth, offline: skirt, then the front cloth on it, then the mantle's halves over all of it. The game mesh's own points are the cloth (outer sheet; linings copy them later), so what
is solved is what is drawn. Loops run until they repeat, one-shots start from the stand and come back to it. sim.py [clip ...]; writes work/cloth_<clip>.npy (frames x cloth points)."""
import ctypes, subprocess, sys, os, multiprocessing
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; SO = P / 'work/cloth.so'; SRC = P / 'scripts/cloth.c'
if not SO.exists() or SO.stat().st_mtime < SRC.stat().st_mtime: subprocess.run(['gcc', '-O3', '-ffast-math', '-march=native', '-shared', '-fPIC', '-o', str(SO), str(SRC), '-lm'], check=True)
LIB = ctypes.CDLL(str(SO)); AR = lambda f: (lambda z: {k: z[k] for k in z.files})(np.load(P / f'work/{f}.npz')); B = AR('base'); CL = AR('body_clips'); bd = AR('body')
V, W, F, foll, stiff = B['v'], B['w'], B['f'], B['follow'], B['stiff']; PN = [str(x) for x in B['parts']]; part = np.array(PN)[B['part']]; fp = part[F[:, 0]]; NM = [str(x) for x in B['names']]; BR, Bp = B['R'], B['pos']; gR, gC, nz, nu = B['grid']; st0 = dict(zip(PN, B['start']))
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lbs(v, w, R, p):
    A = np.einsum('njab,jcb->njac', R, BR); t = p - np.einsum('njab,jb->nja', A, Bp); out = np.zeros((len(R), len(v), 3), 'f4')
    for j in np.flatnonzero(w.any(0)): i = np.flatnonzero(w[:, j]); out[:, i] += w[i, j][None, :, None] * (np.einsum('nab,vb->nva', A[:, j], v[i]) + t[:, j][:, None])
    return out
# ---------------------------------------------------------------- the cloths: points, limits, triangles
def grid_links(R, C, base, closed, X, k):
    """Weave (keeps its length), diagonals (give a little), every second point (keeps folds from closing), and for closed rings every third: crest to crest of the pleats."""
    I = np.arange(R * C).reshape(R, C); L = []
    def add(a, b, lo, hi, s): d = np.linalg.norm(X[a] - X[b], axis=1); L.append(np.c_[a, b, d * lo, d * hi, np.full(len(d), s)])
    r = lambda n: np.roll(I, -n, 1) if closed else I[:, n:]; l = lambda n: I if closed else I[:, :C - n]
    add(I[:-1].ravel(), I[1:].ravel(), .985, 1.0, 1.); add(l(1).ravel(), r(1).ravel(), k['hoop'], k.get('give', 1.01), .9); a, b = l(1), r(1); add(a[:-1].ravel(), b[1:].ravel(), .93, 1.03, k['shear']); add(b[:-1].ravel(), a[1:].ravel(), .93, 1.03, k['shear'])
    add(I[:-2].ravel(), I[2:].ravel(), k['bend_v'], 1.0, k['bend']);
    for n, lo in k.get('long', ()): J = I[:LROW]; add(J[:-n].ravel(), J[n:].ravel(), lo, 1.08, LONG)      # heavy pleats: stiff in bending along their whole length
    add(l(2).ravel(), r(2).ravel(), k['bend_u'], k.get('open', 1.04), k['bend'])
    if 'shell' in k:                                       # the mantle is a stiff shell: longer reaches keep its lobes open, so no corner folds into a ribbon
        for n, lo in ((4, .90), (8, .82), (14, .66)): add(l(n).ravel(), r(n).ravel(), lo, k['open'], k['shell'])
        add(I[:-2, :-2].ravel(), I[2:, 2:].ravel(), .90, 1.06, .5); add(I[2:, :-2].ravel(), I[:-2, 2:].ravel(), .90, 1.06, .5)
        for n, lo in ((3, .93), (5, .90), (8, .86)): add(I[:-n].ravel(), I[n:].ravel(), lo, 1.0, k['shell'])
    if closed: add(l(3).ravel(), r(3).ravel(), k['crest'], 1.10, .5); add(l(9).ravel(), r(9).ravel(), .90, 1.12, .4); add(l(39).ravel(), r(39).ravel(), .82, 1.12, .3)
    return np.concatenate(L)
LONG = float(os.environ.get('LONG', .8)); LROW = int(os.environ.get('LROW', 13))
IDS = {}; IDS['Skirt'] = [st0['Skirt'] + np.arange(nz * nu)]; IDS['Front'] = [st0[n] + np.arange((part == n).sum() // 2) for n in PN if n.startswith('Front')]; IDS['Mantle'] = [st0[f'Mantle.{s}'] + np.arange(gR * gC) for s in 'LR']; ORDER = ('Skirt', 'Front', 'Mantle'); ALL = np.concatenate([np.concatenate(IDS[k]) for k in ORDER])
def cloth(k):
    ids = np.concatenate(IDS[k]); loc = {int(a): i for i, a in enumerate(ids)}; L = []; o = 0
    for g in IDS[k]:
        X = V[g]
        if k == 'Skirt': e = grid_links(nz, nu, 0, True, X, dict(hoop=.97, shear=.55, bend=.45, bend_v=.975, bend_u=.92, crest=.95, long=[(n, 1 - (1 - q) * float(os.environ.get('LGIVE', 1))) for n, q in ((3, .992), (5, .988), (8, .984), (12, .980)) if n < LROW]))
        elif k == 'Mantle': e = grid_links(gR, gC, 0, False, X, dict(hoop=.97, shear=.6, bend=.75, bend_v=.93, bend_u=.93, shell=.35, give=1.035, open=1.32))      # the flutes may open like a fan
        else: e = grid_sheet(X)
        e[:, :2] += o; L.append(e); o += len(g)
    m = np.isin(F, ids).all(1); return ids, np.concatenate(L), np.array([[loc[int(a)] for a in t] for t in F[m]])
def grid_sheet(X):
    """The front cloth: one sheet whose hem steps down in three heights; links of a full grid, those without a point left out."""
    I = np.load(P / 'work/front_grid.npz')['ids']; L = []
    def add(a, b, lo, hi, s): a, b = a.ravel(), b.ravel(); m = (a >= 0) & (b >= 0); a, b = a[m], b[m]; d = np.linalg.norm(X[a] - X[b], axis=1); L.append(np.c_[a, b, d * lo, d * hi, np.full(len(d), s)])
    add(I[:-1], I[1:], .985, 1., 1.); add(I[:, :-1], I[:, 1:], .985, 1.005, 1.); add(I[:-1, :-1], I[1:, 1:], .985, 1.01, .9); add(I[:-1, 1:], I[1:, :-1], .985, 1.01, .9); add(I[:-2], I[2:], .97, 1., .5); add(I[:, :-2], I[:, 2:], .97, 1.005, .6); add(I[:, :-3], I[:, 3:], .95, 1.01, .55); return np.concatenate(L)
CLOTH = {k: cloth(k) for k in ORDER}
# ---------------------------------------------------------------- what they touch: the game's own arms, cuffs, bodice, cord, shoes; the body's legs under the dress
bw = B['bw']; leg = bw[:, [NM.index(f'B_{s}_{x}') for s in 'LR' for x in ('Thigh', 'Calf')]].sum(1) + bw[:, NM.index('B_Pelvis')]; LF = bd['f'][(leg[bd['f']] > .5).all(1) & (bd['v'][bd['f']][:, :, 2].min(1) > .16)]; lu = np.unique(LF); LF = np.searchsorted(lu, LF)
def game(names): m = np.isin(np.char.partition(fp, '.')[:, 0], names); u = np.unique(F[m]); return u, np.searchsorted(u, F[m])
SHOE, ARMS, BOD, HEAD, RIM = game(['Shoe']), game(['Arm', 'Cuff']), game(['Bodice', 'Cord']), game(['Mask']), game(['Rim', 'Skin'])
def colliders(k, R, p, done):
    P_, T, H = [], [], []; n = 0
    def add(x, t, h): nonlocal n; P_.append(x); T.append(t + n); H.append(np.full(len(t), h, 'f4')); n += x.shape[1]
    if k == 'Skirt': add(lbs(bd['v'][lu], bw[lu], R, p), LF, .014); add(lbs(V[SHOE[0]], W[SHOE[0]], R, p), SHOE[1], .020)
    if k == 'Front': add(done['Skirt'], CLOTH['Skirt'][2], .0150)
    if k == 'Mantle':
        add(lbs(V[ARMS[0]], W[ARMS[0]], R, p), ARMS[1], .0280); add(lbs(V[BOD[0]], W[BOD[0]], R, p), BOD[1], .0095); add(lbs(V[HEAD[0]], W[HEAD[0]], R, p), HEAD[1], -.006); t = CLOTH['Skirt'][2]; m = (t // nu).max(1) <= 9; add(done['Skirt'], t[m], .0095); add(done['Front'], CLOTH['Front'][2], .0095)
    return np.concatenate(P_, 1), np.concatenate(T), np.concatenate(H)
def capsules(R, p, lying=False):
    """Thighs, calves with the boots, feet as (point, radius, point, radius), and each skirt point's own outward direction in the hips' frame."""
    j = lambda n: p[:, NM.index(n)]; r = lambda P_, h: np.c_[P_, np.full(len(P_), h)]; o = []
    for s in 'LR': a, k, f_, t = (j(f'B_{s}_{x}') for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); d = t - f_; o += [np.c_[r(a, .086), r(k, .078)], np.c_[r(k, .080), r(f_ + [0, 0, .02], .075)], np.c_[r(f_ - d * .30, .072 - .030 * lying), r(t + d * .55, .064 - .030 * lying)]] + ([] if lying else [np.c_[r(a + [q, 0, 0], .086), r(k + [q, 0, 0], .078)] for q in np.array([.06, .12, .18]) * (-1 if s == 'L' else 1)])
    v = V[CLOTH['Skirt'][0]] - [0, -.043, 0]; v[:, 2] = 0; v /= np.linalg.norm(v, axis=1)[:, None]; h = NM.index('B_Pelvis'); return f4(np.stack(o, 1)), f4(np.einsum('nab,vb->nva', R[:, h] @ BR[h].T, v))
def head_turned(R, p, yaw, pitch):
    """The engine's look: neck and head turn by half each (pose.py), angles in degrees per frame."""
    from scipy.spatial.transform import Rotation as Ro
    R, p = R.copy(), p.copy(); q = Ro.from_euler('xz', np.c_[pitch, yaw] / 2, degrees=True).as_matrix().astype(R.dtype); par = [int(x) for x in B['parent']]
    def under(i, a): return i == a or (par[i] >= 0 and under(par[i], a))
    for top in (NM.index('B_Neck'), NM.index('B_Head')): k = [i for i in range(len(NM)) if under(i, top)]; o = p[:, [top]].copy(); p[:, k] = o + np.einsum('nab,nkb->nka', q, p[:, k] - o); R[:, k] = np.einsum('nab,nkbc->nkac', q, R[:, k])
    return R, p
def arm_axes(R, p):
    """Points along shoulder - elbow - wrist - knuckles of both arms with the radius the cloth keeps: (frames, points, 4), left arm first."""
    o = []
    for s in 'LR':
        a, e, w, h = (p[:, NM.index(f'B_{s}_{x}')] for x in ('UpperArm', 'Forearm', 'Hand', 'Finger2')) if f'B_{s}_Finger2' in NM else (*(p[:, NM.index(f'B_{s}_{x}')] for x in ('UpperArm', 'Forearm', 'Hand')), None); h = w + (w - e) * .35 if h is None else h
        for A_, B_, ra, rb, n in ((a, e, .058, .050, 9), (e, w, .050, .044, 10), (w, h, .044, .040, 4)): u = np.linspace(0, 1, n, endpoint=False)[None, :, None]; o.append(np.concatenate([A_[:, None] * (1 - u) + B_[:, None] * u, np.broadcast_to(ra + (rb - ra) * u, (len(A_), n, 1))], 2))
    return f4(np.concatenate(o, 1))
f4 = lambda a: np.ascontiguousarray(a, 'f4'); i4 = lambda a: np.ascontiguousarray(a, 'i4')
ptr = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); pti = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
TRAIL = .17; LIMP = float(os.environ.get('LIMP', .96)); LET = float(os.environ.get('LET', .03)); FOLD = float(os.environ.get('FOLD', .75)); LAY = float(os.environ.get('LAY', .9))
PRM = {'Skirt': dict(g=12., drag=7., air=.15, gain=.05, mu=.06, mf=.20, S=12, IT=12, lift=1.5), 'Front': dict(g=26., drag=12., air=.15, gain=.05, mu=.45, mf=.4, S=12, IT=14), 'Mantle': dict(g=30., drag=12., air=.10, gain=.2, mu=.02, mf=.5, S=12, IT=12)}
for k_ in PRM: PRM[k_] |= {a: float(v) for a, v in (x.split('=') for x in os.environ.get('PRM_' + k_, '').split(',') if x)}
def out_of_slit(name, ax, K):
    """Attack: once the right hand has left through the mantle's front slit, forearm and hand are no longer held under the cloth (that rolled the flap over the arm like a sleeve)."""
    if name != 'Attack' or not float(os.environ.get('SLIT', 0)): return ax
    t = np.arange(K) / 30; e = ss(.36, .46, t) * ss(1.22, 1.08, t); h = ax.shape[1] // 2; k = np.r_[np.zeros(9), np.clip((np.arange(10) - 2) / 4, 0, 1), np.ones(4)]; ax = ax.copy(); ax[:, h:, 3] -= (e[:, None] * k[None] * .5).astype('f4'); return ax
ST, SL = int(os.environ.get('ST', 16)), float(os.environ.get('SL', 1.))
def settle(X, R, p, loop, col, axes, ends=True):
    """The mantle's whole path at once: smooth in time against the chest, then lengths and contacts put right in every frame, in turns. No speeds are involved, so nothing can shake; it leaves the drape as solved."""
    ids, L, T = CLOTH['Mantle']; n = len(ids); m = len(X) - 1 if loop else len(X); c = NM.index('B_Chest'); Rc, pc = R[:m, c].astype(float), p[:m, c].astype(float); X = X[:m].astype(float).copy(); a = np.eye(m); D = (np.roll(a, -1, 0) - 2 * a + np.roll(a, 1, 0)) if loop else np.diff(a, 2, axis=0); S = np.linalg.inv(a + SL * D.T @ D); q = PRM['Mantle']; im = f4((stiff[ids] < .999)); base = f4(np.zeros((2, 3))); cv, ct, ch = col; gs = f4(np.repeat(stiff[ids][None], 2, 0)); e0, e1 = X[0].copy(), X[-1].copy()
    pr = f4([1, 10, .6, 400., 0, .006, 0., 0., .045, 30, -2, n, .012, 0., 0., 0.]); I_, C_, K_, CT, CH, TT = i4(L[:, :2]), f4(L[:, 2:4]), f4(L[:, 4]), i4(ct), f4(ch), i4(T); th = np.zeros(n, 'f4'); free = im > 0
    for r in range(ST):
        Y = np.einsum('fba,fnb->fna', Rc, X - pc[:, None]); Y = np.einsum('fg,gna->fna', S, Y); Z = np.einsum('fab,fnb->fna', Rc, Y) + pc[:, None]; Z[:, ~free] = X[:, ~free]
        if not loop:                                       # both ends stay the stand's own cloth
            k = np.minimum(np.arange(m), np.arange(m)[::-1] if ends else m); k = np.clip(k / 3, 0, 1)[:, None, None]; Z = X * (1 - k) + Z * k; Z[0] = e0
            if ends: Z[-1] = e1
        for f in range(0 if loop else 1, m if loop or not ends else m - 1):
            x = f4(Z[f]).copy(); xp = x.copy(); g = f4(np.repeat(X[f][None], 2, 0)); q_ = f4(np.repeat(cv[f][None], 2, 0)); ax = f4(np.repeat(axes[f][None], 2, 0)); o = np.zeros((2, n, 3), 'f4')
            LIB.sim(n, ptr(x), ptr(xp), ptr(im), 2, ptr(g), ptr(f4(np.where(free, 0, 1)[None].repeat(2, 0))), len(L), pti(I_), ptr(C_), ptr(K_), cv.shape[1], ptr(q_), len(CT), pti(CT), ptr(CH), len(T), pti(TT), ptr(th), ptr(pr), 0, ptr(q_), ptr(q_), axes.shape[1], ptr(ax), ptr(base), ptr(o)); Z[f] = o[1]
        X = Z
    return np.concatenate([X, X[:1]]) if loop else X
BACK = [int(x) for x in os.environ.get('BACK', '22,37').split(',')]
def way_back(X, R, p, a, b, end):
    """Attack: the right half's way from the drape at the blow (frame a) to the stand's own cloth (from frame b on). In both the flap lies on the inner side of the arm; a free solve threw it over the falling arm.
    Each point is carried by chest, upper arm and forearm, more by the nearer one, and goes from its place at a to its place at the end; settle() then puts lengths and contacts right."""
    j = [NM.index(x) for x in ('B_Chest', 'B_R_UpperArm', 'B_R_Forearm')]; q = [NM.index(x) for x in ('B_Neck', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand')]; R, p = R.astype(float), p.astype(float); X = X.copy(); XA, XB = X[a].astype(float), end.astype(float); n = len(R) - 1
    def near(Y, f):
        o = []
        for u, v in zip(q[:-1], q[1:]): A, D = p[f, u], p[f, v] - p[f, u]; t = np.clip((Y - A) @ D / (D @ D), 0, 1); o.append(1 / (.04 + np.linalg.norm(Y - A - t[:, None] * D, axis=1)) ** 3)
        o = np.stack(o, 1); return o / o.sum(1)[:, None]
    wA, wB = near(XA, a), near(XB, n); loc = lambda Y, f: np.stack([(Y - p[f, k]) @ R[f, k] for k in j], 1); LA, LB = loc(XA, a), loc(XB, n)
    for f in range(a, n + 1):
        k = np.clip((f - a) / (b - a), 0, 1); k = k * k * (3 - 2 * k); w, L = wA * (1 - k) + wB * k, LA * (1 - k) + LB * k; X[f] = np.einsum('nj,jab,njb->na', w, R[f, j], L) + w @ p[f, j]
    return X
HEADS = [tuple(float(x) for x in q.split('/')) for q in os.environ.get('HEADS', '-30/8,0/8').split(',')]; HGAP = float(os.environ.get('HGAP', -.025))
def solve(k, goal, gs, col, x0, xp0, wind=0., limp=False, legs=None, axes=None, base=None):
    ids, L, T = CLOTH[k]
    if limp: L = L.copy(); m = np.isin(L[:, 4], (.5, .4, .3, .35)); L[L[:, 4] == .45, 2] *= LIMP; L[np.isin(L[:, 4], (.4, .3, LONG)), 2] *= .4; L[m, 2] *= {'Skirt': FOLD, 'Mantle': .85, 'Front': .85}[k]; L[(L[:, 4] == 1.) | (L[:, 4] == .45), 3] *= 1.14 if k == 'Skirt' else 1.      # a fallen man's dress has no hoop: folds may close; and it gives a little lengthwise, so the hem falls over the shoes
    n = len(ids); nf = len(goal); q = dict(PRM[k], S=20, IT=14, mf=.06 if k == 'Skirt' else PRM[k]['mf'], drag=dict(Front=1.5).get(k, PRM[k]['drag']), g=dict(Front=36.).get(k, PRM[k]['g'])) if limp else PRM[k]; cv, ct, ch = col; x, xp = f4(x0).copy(), f4(xp0).copy(); im = f4((stiff[ids] < .999)); out = np.zeros((nf, n, 3), 'f4'); th = np.full(n, 0., 'f4')
    if k == 'Front': th = np.full(n, .004, 'f4')
    a = [f4(goal), f4(gs), i4(L[:, :2]), f4(L[:, 2:4]), f4(L[:, 4]), f4(cv), i4(ct), f4(ch), i4(T), f4([q['S'], q['IT'], q['g'], q['drag'], wind, .004 if k == 'Skirt' else .006, q['mu'], q['mf'], (.045), 30, -.35 if k == 'Skirt' else -2, n - nu if k == 'Skirt' else n, 0 if k == 'Skirt' else .012, q['gain'], q['air'], 0 if limp else q.get('lift', 0)])]
    LIB.sim(n, ptr(x), ptr(xp), ptr(im), nf, ptr(a[0]), ptr(a[1]), len(L), pti(a[2]), ptr(a[3]), ptr(a[4]), cv.shape[1], ptr(a[5]), len(ct), pti(a[6]), ptr(a[7]), len(T), pti(a[8]), ptr(th), ptr(a[9]), 0 if legs is None else legs[0].shape[1], ptr(a[5]) if legs is None else ptr(legs[0]), ptr(a[5]) if legs is None else ptr(legs[1]), 0 if axes is None else axes.shape[1], ptr(a[5]) if axes is None else ptr(axes), ptr(f4(base)), ptr(out)); return out, x, xp
def run(name, S0=None):
    """All cloths through one clip. S0: the stand's cloth, where one-shots begin and end."""
    R, p = CL[name + '|R'], CL[name + '|p'].copy(); n = len(R); loop, v = bool(CL[name + '|loop']), float(CL[name + '|v']); dead = name == 'Death'
    if loop: cyc = {'Standing': 2}.get(name, 16); idx = np.r_[np.tile(np.arange(n - 1), cyc), 0]; warm = 60 if name == 'Standing' else 0; idx = np.r_[np.zeros(warm, int), idx]; t = np.r_[np.zeros(warm), np.arange(len(idx) - warm)] / 30; shift = -v * t
    else: idx = np.arange(n); shift = np.zeros(n)
    R, p = R[idx], p[idx]; p[:, :, 1] += shift[:, None]; done = {}; res = []; K = len(idx)
    given = {} if S0 is None else hang(name, n, loop, v, S0, idx, shift)
    for k in ORDER:
        if k in given and not dead: done[k] = given[k]; res.append(given[k]); continue
        ids = CLOTH[k][0]; G = lbs(V[ids], W[ids], R, p); g = np.repeat(stiff[ids][None], K, 0)
        if dead: g = np.where(g < .5, g * np.interp(np.arange(K) / 30, [0, .4, .8, 1.05], [1, 1, .35, LET if k == 'Skirt' else .35])[:, None], g)      # once he lies nothing holds the hem open: it falls over the shoes
        if dead and k in given: a = ss(.72, .48, np.arange(K) / 30)[:, None]; f_ = im_free(ids); G = np.where(f_[None, :, None], given[k] * a[..., None] + G * (1 - a[..., None]), G); g = np.where(f_[None], np.maximum(g, .97 * a), g)      # until he falls it hangs like the other clips' dress
        if name == 'Attack' and k == 'Skirt':                  # the body leans into the push, the hem stays behind (sprite ad2, ae2): most at the back, a little in front
            e_ = ss(.26, .56, np.arange(K) / 30) * ss(1.24, .86, np.arange(K) / 30); r_ = V[ids]; q_ = ss(1.05, .05, r_[:, 2]) ** 1.3 * np.interp(r_[:, 1], [-.30, .0, .30], [.035, .10, TRAIL]); G = G + (e_[:, None] * q_[None])[..., None] * [0, 1., 0]; g = np.where(g < .5, np.minimum(g * (1 + 3 * e_[:, None]), .5), g)
        if S0 is not None:
            x0 = S0[k]
            if not loop and not dead: a = ss(n - 1 - 15, n - 1 - 3, np.arange(n))[:, None]; f_ = im_free(ids); G = np.where(f_[None, :, None], G * (1 - a[..., None]) + x0[None] * a[..., None], G); g = np.where(f_[None], np.maximum(g, .45 * a), g)
        else: x0 = G[0]
        if dead and k == 'Front':                              # while he falls the front cloth stays on the pleats under it
            Sk, T_ = done['Skirt'], CLOTH['Skirt'][2]; r0 = V[CLOTH['Skirt'][0]]; near = np.linalg.norm(V[ids][:, None] - r0[None], axis=2).argmin(1); fn = np.cross(Sk[:, T_[:, 1]] - Sk[:, T_[:, 0]], Sk[:, T_[:, 2]] - Sk[:, T_[:, 0]]); vn = np.zeros_like(Sk)
            for c_ in range(3): np.add.at(vn, (slice(None), T_[:, c_]), fn)
            vn /= np.linalg.norm(vn, axis=2, keepdims=True) + 1e-12; e0 = V[ids] - r0[near]; rn = np.einsum('na,na->n', e0, vn[0][near]); lay = Sk[:, near] + vn[:, near] * np.maximum(rn, .012)[None, :, None]; a = ss(.25, .55, np.arange(n) / 30)[:, None]; f_ = im_free(ids); G = np.where(f_[None, :, None], G * (1 - a[..., None]) + lay * a[..., None], G); g = np.where(f_[None], np.maximum(g, LAY * a), g)
        col_ = colliders(k, R, p, done)
        if name == 'Attack' and k == 'Mantle':                 # the game may turn the head to the party: the raised half gives way to the mask turned to its limits too
            for yaw, pit in HEADS: e_ = ss(.24, .46, np.arange(K) / 30) * ss(1.25, 1.05, np.arange(K) / 30); Rt, pt = head_turned(R, p, yaw * e_, pit * e_); u_ = np.unique(np.r_[HEAD[0], RIM[0]]); T_ = np.concatenate([HEAD[0][HEAD[1]], RIM[0][RIM[1]]]); col_ = (np.concatenate([col_[0], lbs(V[u_], W[u_], Rt, pt)], 1), np.concatenate([col_[1], np.searchsorted(u_, T_) + col_[0].shape[1]]), np.concatenate([col_[2], np.full(len(T_), HGAP, 'f4')]))
        out, x, xp = solve(k, G, g, col_, x0, x0 + np.array([0, v / 30 / PRM[k]['S'], 0]), 0., dead, capsules(R, p, dead) if k == 'Skirt' else None, out_of_slit(name, arm_axes(R, p), K) if k == 'Mantle' else None, p[:, NM.index('B_Chest' if k == 'Mantle' else 'B_Pelvis')]); done[k] = out; res.append(out)
    X = np.concatenate(res, 1); X[:, :, 1] -= shift[:, None]; mcol = col_
    if loop:
        m_ = [max(np.linalg.norm(X[a + n - 1] - X[a], axis=1).max(), .4 * np.linalg.norm(X[a + n - 1] - X[a], axis=1).mean() * 10) for a in range(len(X) - n, max(warm, len(X) - n - 9 * (n - 1)) - 1, -(n - 1))]; a = len(X) - n - int(np.argmin(m_)) * (n - 1); X = X[a:a + n]; e = X[-1] - X[0];      # of the last rounds the one that closes best
        g_ = np.linalg.norm(e, axis=1) * 1000; o_ = np.cumsum([0] + [len(CLOTH[k][0]) for k in ORDER]); print(name, 'loop gap mm', {k: round(float(g_[o_[i]:o_[i + 1]].max()), 1) for i, k in enumerate(ORDER)}); X = X - e[None] * (np.linspace(0, 1, n) - 0)[:, None, None]
    elif not dead: a = ss(n - 1 - 9, n - 1, np.arange(n))[:, None, None]; s0 = np.concatenate([S0[k] for k in ORDER]); print(name, 'left to the stand mm', round(float(np.linalg.norm(X[-1] - s0, axis=1).max() * 1000), 1)); X = X * (1 - a) + s0 * a
    if ST:                                                 # the mantle once more, over the whole clip
        R1, p1 = CL[name + '|R'], CL[name + '|p']; o_ = np.cumsum([0] + [len(CLOTH[k][0]) for k in ORDER]); c1 = mcol if not loop else colliders('Mantle', R1, p1, dict(Skirt=f4(X[:, :o_[1]]), Front=f4(X[:, o_[1]:o_[2]]))); X = X.astype(float)
        if name == 'Attack' and BACK[0]: h_ = o_[2] + (o_[3] - o_[2]) // 2; X[:, h_:] = way_back(X[:, h_:], R1, p1, *BACK, X[-1, h_:])
        X[:, o_[2]:] = settle(X[:, o_[2]:], R1, p1, loop, c1, out_of_slit(name, arm_axes(R1, p1), n), not dead)
    np.save(P / f'work/{os.environ.get("CLOTH", ".")}/cloth_{name}.npy', X.astype('f4')); return X
def hang(name, n, loop, v, S0, idx, shift):
    """Dress and front cloth of a standing or walking man from skirt.py, laid out along the solver's frames."""
    import skirt; R, p = CL[name + '|R'].astype(float), CL[name + '|p'].astype(float); m = n - 1 if loop else 20 if name == 'Death' else n; h = NM.index('B_Pelvis'); r0 = (CL['Standing|R'][0, h].astype(float), CL['Standing|p'][0, h].astype(float)); shoe = lbs(V[SHOE[0]], W[SHOE[0]], R[:m], p[:m]).astype(float); t = None; x = S0['Skirt'].astype(float)
    if name == 'Attack': f_ = np.arange(m) / 30; e_ = ss(.26, .60, f_) * ss(1.24, .80, f_); q_ = ss(1.05, .05, x[:, 2]) ** 1.3 * np.interp(x[:, 1], [-.30, .0, .30], [.035, .10, TRAIL]); t = e_[:, None] * q_[None]      # the body leans into the push, the hem stays behind (sprite ad2, ae2)
    a, b = skirt.dress(x, r0, R[:m], p[:m], loop, NM, shoe, nz, nu, t, dict(Walking=.05, Running=.11).get(name, 0.), S0['Front'].astype(float)); o = idx % m if loop else np.minimum(idx, m - 1); mv = shift[:, None, None] * np.array([0, 1., 0]); return dict(Skirt=f4(a[o] + mv), Front=f4(b[o] + mv))
def im_free(ids): return stiff[ids] < .999
def split(X): o = 0; d = {}; [d.__setitem__(k, X[o:o + len(CLOTH[k][0])]) or (o := o + len(CLOTH[k][0])) for k in ORDER]; return d
def job(a): return a[0], run(*a).shape
if __name__ == '__main__':
    want = sys.argv[1:] or [k[:-2] for k in CL if k.endswith('|R')]; F_ = P / f'work/{os.environ.get("CLOTH", ".")}/cloth_Standing.npy'
    if 'Standing' in want or not F_.exists(): run('Standing')
    S0 = split(np.load(F_)[0])
    with multiprocessing.get_context('fork').Pool(6) as pool: [print(*r, flush=True) for r in pool.imap_unordered(job, [(n, S0) for n in want if n != 'Standing'])]
