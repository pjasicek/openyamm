"""Her face after the head master, on the MakeHuman cage: lids as loops (inner fold, rim, lid edge, lid plate, crease) in an almond shape measured on the master, and soft pushes for brow, cheekbones, jaw and lips.
Millimetres are final ones (after warp.py, which makes the head SX narrower). Used by body.py and face_try.py; low.py takes the lid loops over as they are (work/lids.json)."""
import numpy as np
SX = .905
LID = dict(inner=(-13.6, -3.6), outer=(13.4, -.3), up=5.2, low=4.8, peak=.47, deep=.56, r=13.0, fwd=1.2)      # opening round the middle of the iris: corners (x outwards, z), height of both arcs above the line between them, where they are highest
PUSH = [dict(at=[13, -22, 12], r=[9, 14, 6], d=[0, -1.4, -.8]), dict(at=[27, -20, 16], r=[10, 14, 6], d=[0, -2.4, .6]), dict(at=[39, -12, 14], r=[9, 14, 6], d=[.8, -1.6, .2]),      # brow ridge with its arch
        dict(at=[44, -8, -20], r=[14, 18, 9], d=[1.6, -2.2, .8]), dict(at=[38, -10, -46], r=[13, 18, 14], d=[-1.8, 2.0, 0]),                                                       # cheekbone, softer cheek under it
        dict(at=[0, -34, -61.5], r=[9, 14, 4], d=[0, -1.0, .5]), dict(at=[0, -34, -73], r=[10, 14, 4.5], d=[0, -1.3, -.5]), dict(at=[23, -24, -67], r=[4, 12, 4], d=[0, 1.5, -.4]),      # lips fuller in the middle, corners set back
        dict(at=[17, -26, -64.2], r=[5.5, 14, 2.4], d=[0, 0, -1.3]), dict(at=[17, -26, -70.5], r=[5.5, 14, 2.6], d=[0, 0, .8])]                                                       # and closed out to the corners
def topo(F, n):
    nb = [set() for _ in range(n)]
    for f in F:
        f = list(dict.fromkeys(int(i) for i in f))
        for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
    return nb
def rings(v, F, e, last=24):
    """Concentric vertex loops round the eye, grown by whole faces from the back of the socket outwards, renumbered so that 18 is the rim (the ring with the smallest opening in height)."""
    F = [list(dict.fromkeys(int(i) for i in f)) for f in F]; vf = {}; [vf.setdefault(a, []).append(i) for i, f in enumerate(F) for a in f]; c = np.array([v[f].mean(0) for f in F]); e = np.asarray(e)
    for f0 in np.argsort(np.linalg.norm(c - e - [0, .016, 0], axis=1))[:60]:
        q = set(F[f0]); seen = set(q); R = [q]
        for _ in range(last): q = {b for i in {i for a in q for i in vf[a]} for b in F[i]} - seen; seen |= q; R.append(q)
        if all(len(x) == 28 for x in R[7:20]): break
    else: raise SystemExit('no clean loops round the eye')
    h = [np.ptp(v[list(x)][:, 2]) for x in R[8:17]]; rim = 8 + int(np.argmin(h)); return {k - rim + 18: x for k, x in enumerate(R)}
def loop(s, nb):                                           # a ring as a chain of neighbours
    s = set(s); 
    out = [min(s)]
    while len(out) < len(s):
        c = [b for b in nb[out[-1]] if b in s and b not in out]
        if not c: break
        out.append(c[0])
    return out
def arcs(t, cfg):                                          # opening at the share t (0 inner, 1 outer corner): x, upper z, lower z in mm
    (xi, zi), (xo, zo) = cfg['inner'], cfg['outer']; x = xi + (xo - xi) * t; base = zi + (zo - zi) * t; f = lambda p, q: np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** (np.log(.5) / np.log(p))), 0, 1) ** q; return x, base + cfg['up'] * f(cfg['peak'], .80), base - cfg['low'] * f(cfg['deep'], .85)
def eyelids(v, F, eyes, cfg):
    nb = topo(F, len(v)); fixed, info = {}, {}
    for s, e in eyes.items():
        k = 1 if s == 'L' else -1; R = rings(v, F, e); L = {r: loop(R[r], nb) for r in range(16, 23)}; assert all(len(L[r]) == 28 for r in range(16, 22)), {r: len(L[r]) for r in L}
        # columns: walk outwards from ring 18 so that every ring starts at the same column
        a = L[18]; i0 = int(np.argmin(v[a][:, 0] * k)); a = a[i0:] + a[:i0]; a = a if v[a[7], 2] > v[a[21], 2] else [a[0]] + a[:0:-1]; col = {18: a}
        for r in (17, 16): col[r] = [next(b for b in nb[q] if b in R[r]) for q in col[r + 1]]
        for r in (19, 20, 21, 22): col[r] = [next(b for b in nb[q] if b in R[r]) for q in col[r - 1]]
        j1 = int(np.argmax(v[a][:, 0] * k)); th = np.zeros(28); up = np.zeros(28, bool)
        for i in range(28):
            if i <= j1: th[i] = i / j1; up[i] = True
            else: th[i] = 1 - (i - j1) / (28 - j1)
        t = .5 - .5 * np.cos(np.pi * th) * .55 - (.5 - th) * .45; x, zu, zl = arcs(t, cfg); z = np.where(up, zu, zl); q = np.c_[x, z]      # columns a little closer at the corners
        d = np.roll(q, -1, 0) - np.roll(q, 1, 0); n = np.c_[-d[:, 1], d[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; n = np.where(((n * (q - q.mean(0))).sum(1) < 0)[:, None], -n, n); mid = np.clip(np.sin(np.pi * np.clip(t, 0, 1)), 0, 1) ** .7; u = up & (mid > .01)
        r = cfg['r']; ball = lambda p, ex=0.: -np.sqrt(np.maximum((r + ex) ** 2 - .72 * p[:, 0] ** 2 - p[:, 1] ** 2, 1.)) - cfg.get('fwd', 0)
        W = lambda a_, b_: np.where(up, a_, b_)            # upper, lower
        P2 = {17: q + n * .9, 18: q, 19: q + n * (W(.75, .55) * (.35 + .65 * mid))[:, None], 20: q + n * (W(3.0, 1.7) * (.45 + .55 * mid))[:, None], 21: q + n * (W(5.0, 5.6) * (.55 + .45 * mid))[:, None]}
        Y = {17: ball(q) + 2.6, 18: ball(q) - .35, 19: ball(P2[19], .4) - W(1.5, 1.1) * (.35 + .65 * mid), 20: ball(P2[20], .4) - W(1.6, .5) * (.35 + .65 * mid), 21: ball(P2[21], .4) + W(.6, 0) * mid}
        for g in P2:
            for i in range(28):
                if g == 21 and not u[i]:                   # the skin under the eye runs out from the lid to the next loop, without a fold
                    if up[i]: continue
                    o_ = v[col[22][i]]; f_ = fixed[col[20][i]]; fixed[col[21][i]] = f_ * .55 + (o_ + [0, 0, min(0., f_[2] - .0045 - o_[2])]) * .45; continue
                fixed[col[g][i]] = np.array([e[0] + k * P2[g][i, 0] / SX * 1e-3, e[1] + Y[g][i] * 1e-3, e[2] + P2[g][i, 1] * 1e-3])
        info[s] = {str(g): [int(b) for b in col[g]] for g in col}; info[s]['inside'] = [int(b) for g in R if g < 17 for b in R[g]]
        for b in info[s]['inside']: w = np.array(v[b]); fixed[b] = np.array([e[0] + (w[0] - e[0]) * .8, max(w[1], e[1] + .004), e[2] + (w[2] - e[2]) * .8])      # the socket stays behind the eyeball
    return fixed, info, nb
def spread(v, nb, fixed, free, it=500):
    """Moves the skin round the fixed points smoothly: the displacement is relaxed over the free ones."""
    d = np.zeros_like(v); fx = np.array(list(fixed)); d[fx] = np.array([fixed[i] for i in fx]) - v[fx]; fr = np.array([i for i in np.nonzero(free)[0] if i not in fixed]); E = [(j, b) for j, i in enumerate(fr) for b in nb[i]]; a, b = np.array(E).T; c = np.bincount(a, minlength=len(fr))[:, None]
    for _ in range(it): m = np.zeros((len(fr), 3)); np.add.at(m, a, d[b]); d[fr] = m / c
    assert np.isfinite(d).all(); return v + d
def face(v, F, eyes, cfg=None):
    cfg = cfg or {}; v = np.array(v, float); eL = np.asarray(eyes['L']); ez, ey = eL[2], eL[1]
    for p in cfg.get('push', PUSH):                        # {at: [x, y, z] mm from the point between the eyes (z up), r: [rx, ry, rz], d: [dx, dy, dz]}; both sides unless x is 0
        for k in ((1, -1) if abs(p['at'][0]) > .01 else (1,)):
            c = np.array([k * p['at'][0] / SX, p['at'][1], p['at'][2]]) * 1e-3 + [0, ey, ez]; w = np.exp(-(((v - c) / (np.array(p['r']) * 1e-3)) ** 2).sum(1)); v += w[:, None] * np.array([k * p['d'][0] / SX, p['d'][1], p['d'][2]]) * 1e-3
    fixed, info, nb = eyelids(v, F, eyes, {**LID, **cfg.get('lid', {})}); dist = np.min([np.linalg.norm((v - np.asarray(e)) * [1, .8, 1], axis=1) for e in eyes.values()], axis=0); v = spread(v, nb, fixed, dist < .034); return v, info
