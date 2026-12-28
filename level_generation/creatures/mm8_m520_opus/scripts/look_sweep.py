"""look_sweep.py [yaw,pitch limits] [clips]: the head look over its whole range, not only at the limits: yaw in steps of 5 degrees and the limit, pitch at both limits, half way and 0, at every frame of every clip it plays with (all but Dead; in Death it eases out with 0.18 s). The turn is the engine's (ActorModelAim.h: pitch, then yaw about up, half of the joint rotation on neck and on head, root to tip).
Printed: how deep head, hair, whiskers, brow go into rock, arms, body, necklace and the other way round, mm: the deepest of all, where, and the same frame without the look. -> work/look_sweep.npz"""
import sys, time
from multiprocessing import Pool
from anim import *
from anim import _j
from geo import Mesh, tri
d = dict(np.load(P / 'work/clips.npz')); YL, PL = [float(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '18,6').split(',')]; CL = sys.argv[2:] or ['Standing', 'Walking', 'Jog', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']
YS = sorted({float(s * y) for y in list(np.arange(0, YL, 5.)) + [YL] for s in (1, -1)}); PS = [-PL, -PL / 2, 0., PL / 2, PL]
nk, hd = ix['B_Neck'], ix['B_Head']; HS, NS = kin('B_Head'), kin('B_Neck'); fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; vs = lambda *b: np.isin(BASE, b)
am = np.maximum(ARM['L'], ARM['R']); hw = r.W[:, NS].sum(1); SK = fc('Skin'); TRUNK_ = SK[am[SK].max(1) < .5]; ONHEAD = hw[TRUNK_].min(1) > .5; HAIRF = fc('Hair', 'Whisker'); BODYF = SK[(hw[SK].max(1) < .3) & (am[SK].max(1) < .5)]; ARMF = np.vstack([SK, fc('Wrap')]); ONARM = np.r_[am[SK].min(1) > .5, np.ones(len(fc('Wrap')), bool)]
HAIR = np.nonzero(vs('Hair', 'Whisker'))[0]; FACE = np.nonzero(vs('Brow', 'Eye') | (vs('Skin') & (r.W[:, HS].sum(1) > .5)))[0]; NECKL = np.nonzero(vs('NeckCord', 'Disc'))[0]; ARMV = np.nonzero((am > .5) & ~vs('Hair', 'Whisker'))[0]; FAV = np.nonzero(np.maximum(_j('B_L_Forearm', 'B_L_Hand'), _j('B_R_Forearm', 'B_R_Hand')) > .5)[0]; q_ = Mesh.load(P / 'work/boulder.npz').p; RV, RF = next((x, tri(f)) for x, f, _ in q_.values()); RP = np.vstack([RV, RV[RF].mean(1)])
HN = SK[hw[SK].min(1) > .2]; E_ = np.unique(np.sort(np.concatenate([HN[:, [0, 1]], HN[:, [1, 2]], HN[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(r.V[E_[:, 0]] - r.V[E_[:, 1]], axis=1); E_, L0 = E_[L0 > .006], L0[L0 > .006]
def inside(T, q, lim=.09, on=None): dd, i, x, _, n = T.near(q, lim); so = ((q - x) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd) | (~on[i] if on is not None else False), 0, dd)
def share(yaw, pit):
    f = -np.pi / 2; a, b = np.radians(yaw), np.radians(pit); ax = lambda v, t: np.r_[np.array(v) * np.sin(t / 2), np.cos(t / 2)]; p, y = ax((np.sin(f), -np.cos(f), 0), b), ax((0, 0, 1), a)
    t = np.array([y[3] * p[0] - y[2] * p[1], y[3] * p[1] + y[2] * p[0], y[2] * p[3], y[3] * p[3]]); s = np.linalg.norm(t[:3])
    if s < 1e-9: return np.eye(3)
    u = t[:3] / s; g = np.arctan2(s, t[3]); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); return np.eye(3) + np.sin(g) * K + (1 - np.cos(g)) * K @ K      # half of the angle 2 g
def look(R, p, q):
    R2, p2 = R.copy(), p.copy()
    for j in NS: R2[j] = q @ R[j]; p2[j] = p[nk] + q @ (p[j] - p[nk])
    c = p2[hd].copy()
    for j in HS: R2[j] = q @ R2[j]; p2[j] = c + q @ (p2[j] - c)
    return R2, p2
KEYS = ['rock in head', 'head in rock', 'hair in rock', 'rock in hair', 'face in arm', 'hair in arm', 'arm in head', 'forearm in hair', 'face in body', 'hair in body', 'necklace in neck', 'neck skin stretch x10']
def frame(a):
    c, f = a; R, p = d[c + '|R'][f], d[c + '|p'][f]; vis = d[c + '|vis'][f]; ease = np.exp(-(f / 30) / .18) if c == 'Death' else 1.; X0 = r.skin(R[None], p[None])[0]; TB, TA = Tree(X0, BODYF), Tree(X0, ARMF); out = np.zeros((len(YS), len(PS), len(KEYS)), 'f4')
    if vis: B = RV @ R[JBO].T + p[JBO]; BP = RP @ R[JBO].T + p[JBO]; TR = Tree(B, RF)
    for i, y in enumerate(YS):
        for j, b in enumerate(PS):
            X = r.skin(*[z[None] for z in look(R, p, share(y * ease, b * ease))])[0]; TH, TI = Tree(X, TRUNK_), Tree(X, HAIRF); m = lambda T, q: inside(T, q, on=ONHEAD if T is TH else ONARM if T is TA else None).max(); o = out[i, j]
            if vis: o[:4] = m(TH, BP), m(TR, X[FACE]), m(TR, X[HAIR]), m(TI, BP)
            o[4:] = m(TA, X[FACE]), m(TA, X[HAIR]), m(TH, X[ARMV]), m(TI, X[FAV]), m(TB, X[FACE]), m(TB, X[HAIR]), m(TH, X[NECKL]), .01 * (np.linalg.norm(X[E_[:, 0]] - X[E_[:, 1]], axis=1) / L0).max()
    return out * 1e3
if __name__ == '__main__':
    print('yaw', YS, 'pitch', PS); iy, ip = YS.index(0.), PS.index(0.); SV = {}
    with Pool(6) as pool:
        for c in CL:
            t = time.time(); n = len(d[c + '|R']); fs = range(n) if c != 'Death' else range(min(n, 28)); A = np.stack(pool.map(frame, [(c, f) for f in fs], chunksize=1)); SV[c] = A; print(f'== {c} {len(A)} frames {time.time() - t:.0f} s')
            for k, name in enumerate(KEYS):
                a = A[..., k]; w = np.unravel_index(a.argmax(), a.shape); base = a[:, iy, ip]; g = a - base[:, None, None]; v = np.unravel_index(g.argmax(), a.shape); lim = a[:, [0, -1]][:, :, [0, 2, 4]].max()
                if a.max() > .5: print(f'  {name:17s} deepest {a.max():5.1f} at frame {w[0]} yaw {YS[w[1]]:g} pitch {PS[w[2]]:g} | clip alone {base.max():5.1f} | only the limits show {lim:5.1f} | most added {g.max():5.1f} at frame {v[0]} yaw {YS[v[1]]:g} pitch {PS[v[2]]:g} | by yaw', [round(float(a[:, i].max()), 1) for i in range(len(YS))])
    np.savez(P / 'work/look_sweep.npz', ys=YS, ps=PS, keys=KEYS, **SV)
