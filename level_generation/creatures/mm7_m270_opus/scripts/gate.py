"""Motion check on the real mesh, every frame of every clip: how deep do the hands, forearms, sleeves and cloth go into other parts, the floor, planted feet,
smooth hands. A point counts as inside when it lies behind the nearest triangle of the other part (control: work/tmp/control.py). gate.py [clip ...] -> review/gate.json"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = dict(np.load(P / 'work/clips.npz')); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; V, F, W, part = g['v'], g['f'], g['w'], g['part']; PN = [str(x) for x in g['parts']]; BR, Bp = g['R'], g['pos']; B3 = np.array([[1/3, 1/3, 1/3], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7], [.48, .48, .04], [.04, .48, .48], [.48, .04, .48]])
def sel(*pre): return np.isin(part, [i for i, n in enumerate(PN) if any(n.startswith(x[:-2]) and n.endswith(x[-2:]) if x[-2:] in ('.L', '.R') else n.startswith(x) for x in pre)])
class Set:
    def __init__(s, *pre): s.m = sel(*pre); s.v = np.nonzero(s.m)[0]; s.f = F[s.m[F[:, 0]]]
    def surf(s, X, dens=.012):
        q = X[s.f]; p = np.einsum('kj,fjd->fkd', B3, q).reshape(-1, 3); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; return p, np.repeat(n, len(B3), 0)
def near(P_, T):
    """Closest points on triangles, row by row: P_ (n,3), T (n,3,3)."""
    a, b, c_ = T[:, 0], T[:, 1], T[:, 2]; ab, ac, ap = b - a, c_ - a, P_ - a; D = lambda u, v: (u * v).sum(-1)
    d1, d2 = D(ab, ap), D(ac, ap); bp = P_ - b; d3, d4 = D(ab, bp), D(ac, bp); cp = P_ - c_; d5, d6 = D(ab, cp), D(ac, cp); va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; E_ = 1e-18
    s_ = va + vb + vc; v, w = vb / (s_ + E_), vc / (s_ + E_)
    m = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0); t = (d4 - d3) / (d4 - d3 + d5 - d6 + E_); v, w = np.where(m, 1 - t, v), np.where(m, t, w)
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0); t = d2 / (d2 - d6 + E_); v, w = np.where(m, 0, v), np.where(m, t, w)
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0); t = d1 / (d1 - d3 + E_); v, w = np.where(m, t, v), np.where(m, 0, w)
    m = (d6 >= 0) & (d5 <= d6); v, w = np.where(m, 0, v), np.where(m, 1, w); m = (d3 >= 0) & (d4 <= d3); v, w = np.where(m, 1, v), np.where(m, 0, w); m = (d1 <= 0) & (d2 <= 0); v, w = np.where(m, 0, v), np.where(m, 0, w)
    return a + ab * v[:, None] + ac * w[:, None]
def depth(pts, S, X, lim=.09):
    """Largest depth of the points inside S: exact distance to the nearest triangle; inside = behind it (all triangles that share the nearest point count).
    Points past the border of an open sheet do not count."""
    p, n = S.surf(X); t = cKDTree(p); d, i = t.query(pts, k=16, distance_upper_bound=lim); r, k = np.nonzero(np.isfinite(d))
    if not len(r): return 0., None
    fc = i[r, k] // len(B3); q = np.unique(np.c_[r, fc], axis=0); r, fc = q.T; T = X[S.f[fc]]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-15; e = pts[r] - near(pts[r], T); dd = np.linalg.norm(e, axis=1); best = np.full(len(pts), 9.); np.minimum.at(best, r, dd); tie = dd < best[r] + 2e-5
    N_ = np.zeros((len(pts), 3)); np.add.at(N_, r[tie], nn[tie]); E2 = np.zeros((len(pts), 3)); E2[r[tie]] = e[tie]; s = (E2 * N_).sum(1) / (np.linalg.norm(N_, axis=1) + 1e-12); ins = (best < 9) & (s < 0) & (-s > .6 * best); v = np.where(ins, best, 0); k = v.argmax(); return float(v[k]), pts[k]
def wound(pts, S, X, v):
    """For a thin closed shell: the depth counts only if the point is really enclosed (solid angle)."""
    if v[1] is None or v[0] < 5e-4: return v
    q = X[S.f] - v[1]; l = np.linalg.norm(q, axis=2); a, b, c_ = q[:, 0], q[:, 1], q[:, 2]; n = (a * np.cross(b, c_)).sum(1); d = l.prod(1) + (a * b).sum(1) * l[:, 2] + (b * c_).sum(1) * l[:, 0] + (c_ * a).sum(1) * l[:, 1]; w = np.arctan2(n, d).sum() / (2 * math.pi); return v if abs(w) > .5 else (0., None)
TRUNK = Set('Plate', 'Tier.two', 'Tier.three', 'Belt', 'Trim.arch', 'Trim.neck', 'Knot'); HEADS = Set('Skull', 'Jaw', 'Crown', 'Coif', 'Dome'); LEG = {s: Set(f'Leg.thigh.{s}', f'Leg.shin.{s}', f'Shoe.{s}') for s in 'LR'}; HAND = {s: Set(f'Hand.{s}') for s in 'LR'}; FORE = {s: Set(f'Cuff.{s}', f'Bone.ulna.{s}') for s in 'LR'}; SHELL = {s: Set(f'Cuff.{s}', f'CuffIn.{s}', f'Trim.elbow.{s}', f'Trim.wrist.{s}') for s in 'LR'}; WALL = {s: Set(f'Wing.{s}', f'WingIn.{s}', f'Trim.wing.{s}') for s in 'LR'}; UP = {s: Set(f'Bone.humerus.{s}') for s in 'LR'}; WING = {s: Set(f'Wing.{s}') for s in 'LR'}; CLO = Set('Skirt'); BLA = {s: Set(f'Blade.{s}') for s in 'LR'}; LOW = {s: np.nonzero(sel(f'Sleeve.{s}'))[0] for s in 'LR'}; SOLID = ~sel('Skirt'); RIGID = [i for i, n in enumerate(NM) if not n.startswith(('Skirt', 'Socket'))]
_z = np.load(P / 'work/s_low.npz'); STV = np.concatenate([_z[k] for k in _z.files if k.startswith('Staff') and k.endswith('_v')]) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T; STV = np.concatenate([STV, np.c_[.0175 * np.cos(np.arange(480) * 2.4), np.linspace(-.98, .30, 480), .0175 * np.sin(np.arange(480) * 2.4)]])
def pose(cl, f): R, p = c[cl + '|R'][f], c[cl + '|p'][f]; A = R @ BR.transpose(0, 2, 1); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, Bp))
MAILV = np.nonzero(np.isin(part, [PN.index('Skirt'), PN.index('SkirtEdge')]))[0]; LINV = np.nonzero(part == PN.index('SkirtIn'))[0]
OUT = {}
def chk(cl):
    n = len(c[cl + '|R']); W_ = {}; X_ = [pose(cl, f) for f in range(n)]
    def rec(k, f, v): d = v[0] * 1000; W_[k] = max(W_.get(k, (0, 0, None)), (round(d, 1), f, None if v[1] is None else v[1].round(2).tolist()), key=lambda q: q[0])
    for f, X in enumerate(X_):
        for s, o in (('L', 'R'), ('R', 'L')):
            h, fo = X[HAND[s].v], X[FORE[s].v]
            for nm, S in (('trunk', TRUNK), ('head', HEADS), ('own leg', LEG[s]), ('other leg', LEG[o]), ('other forearm', FORE[o]), ('other hand', HAND[o])): rec('hand > ' + nm, f, depth(h, S, X))
            for nm, S in (('trunk', TRUNK), ('head', HEADS), ('own leg', LEG[s]), ('other leg', LEG[o]), ('other forearm', FORE[o])): rec('bracer > ' + nm, f, depth(fo, S, X))
            rec('upper arm bone > wing', f, max((wound(None, WING[s], X, depth(X[i:i + 1], WING[s], X)) for i in UP[s].v), key=lambda q: q[0])); rec('shoulder blade > wing', f, max((wound(None, WALL[s], X, depth(X[i:i + 1], WALL[s], X, .06)) for i in BLA[s].v), key=lambda q: q[0])); rec('sleeve below the armhole > trunk', f, depth(X[LOW[s]], TRUNK, X)); rec('bracer > wing', f, wound(None, WALL[s], X, depth(fo, WALL[s], X, .03))); rec('wing > head', f, depth(X[WING[s].v], HEADS, X, .04)); rec('leg > cloth', f, depth(X[MAILV], LEG[s], X)); rec('leg > lining', f, depth(X[LINV], LEG[s], X)); rec('leg > leg', f, depth(X[LEG[s].v], LEG[o], X)); rec('hand > cloth', f, depth(h, CLO, X, .02))
        sv = STV @ c[cl + '|R'][f, ix['Staff']].T + c[cl + '|p'][f, ix['Staff']]
        for nm, S in (('trunk', TRUNK), ('head', HEADS), ('skirt', CLO), ('left leg', LEG['L']), ('right leg', LEG['R']), ('left leg.', LEG['L'])): rec('staff > ' + nm, f, depth(sv, S, X, .15))
        for nm, S in (('left cuff', SHELL['L']), ('right cuff', SHELL['R']), ('right wing', WALL['R']), ('left wing', WALL['L'])): rec('staff > ' + nm, f, wound(None, S, X, depth(sv, S, X, .03)))
        rec('staff > floor', f, (max(-sv[:, 2].min(), 0), None))
        z = X[SOLID][:, 2].min(); rec('floor solid', f, (max(-z, 0), None)); rec('floor cloth', f, (max(-X[~SOLID][:, 2].min(), 0), None))
    p, R = c[cl + '|p'], c[cl + '|R']; info = {}
    for s in 'LR':
        q = p[:, ix[f'Socket_Palm_{"Left" if s == "L" else "Right"}']]; v = np.linalg.norm(np.diff(q, axis=0), axis=1) * 30; e = np.linalg.norm(np.diff(q, 3, axis=0), axis=1) if n > 4 else np.zeros(1); info[f'{s} hand peak m/s at s'] = (round(float(v.max()), 1), round(float((v.argmax() + .5) / 30), 2)); info[f'{s} jerk mm'] = round(float(e.max() * 1000))
        ft = np.nonzero(sel(f'Shoe.{s}'))[0]; Z = np.array([X[ft] for X in X_]); low = Z[..., 2].min(1) < .008; m = Z.mean(1)[:, :2]; info[f'{s} foot down share, slide mm'] = (round(float(low.mean()), 2), round(float(np.linalg.norm(np.diff(m, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000)))
    t = [max(np.degrees(np.arccos(np.clip((np.trace(R[f, i].T @ R[f + 1, i]) - 1) / 2, -1, 1))) for f in range(n - 1)) for i in RIGID]; info['fastest joint deg/frame'] = (NM[RIGID[int(np.argmax(t))]], round(float(max(t)))); return cl, W_, info
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    want = sys.argv[1:] or sorted({x[:-2] for x in c})
    with ProcessPoolExecutor(5) as ex:
        for cl, W_, info in ex.map(chk, want): OUT[cl] = {'worst mm, frame, place': {k: v for k, v in W_.items() if v[0] > .5}, **info}; print(cl, {k: v[:2] for k, v in sorted(W_.items(), key=lambda x: -x[1][0]) if v[0] > .5}); print('    ', info, flush=True)
    json.dump(OUT, open(P / 'review/gate.json', 'w'), indent=1)
