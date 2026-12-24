"""Clean triangles after the quadric reduction: long slivers cause scratches in the shading. Edges flip to better shaped pairs, points slide over the detailed surface; borders stay."""
from geo import *
def iron(v, f, T, rounds=14, fixed=None, tol=.00035, slide=.5):
    v = np.array(v, float); f = [list(map(int, t)) for t in tri(np.asarray(f))]; ang = lambda a, b, c: math.acos(max(-1, min(1, float((b - a) @ (c - a)) / (np.linalg.norm(b - a) * np.linalg.norm(c - a) + 1e-15)))); nr = lambda a, b, c: np.cross(b - a, c - a); fl = 0
    def dist(p): return T.near(np.asarray(p))[0]
    for it in range(rounds):
        E = {}
        for i, t in enumerate(f):
            for k in range(3): E.setdefault((min(t[k], t[(k + 1) % 3]), max(t[k], t[(k + 1) % 3])), []).append(i)
        bd = {x for e, t in E.items() if len(t) != 2 for x in e}; have = set(E); cand = []
        for (a, b), t in E.items():
            if len(t) != 2: continue
            c = [x for x in f[t[0]] if x not in (a, b)][0]; d = [x for x in f[t[1]] if x not in (a, b)][0]
            if c == d or (min(c, d), max(c, d)) in have: continue
            s = ang(v[c], v[a], v[b]) + ang(v[d], v[a], v[b])
            if s > math.pi + .12: cand.append((s, a, b, c, d, t[0], t[1]))
        if cand:
            m0 = dist([(v[x[1]] + v[x[2]]) / 2 for x in cand]); m1 = dist([(v[x[3]] + v[x[4]]) / 2 for x in cand]); used = set()
            for (s, a, b, c, d, i, j), e0, e1 in sorted(zip(cand, m0, m1), key=lambda x: -x[0][0]):
                if i in used or j in used or (min(c, d), max(c, d)) in have or e1 > max(tol, e0 * 1.25): continue
                t = f[i]; k = t.index(c); a_, b_ = t[(k + 1) % 3], t[(k + 2) % 3]; n0 = nr(*v[f[i]]) + nr(*v[f[j]]); q, r = [c, a_, d], [c, d, b_]
                if min(nr(*v[q]) @ n0, nr(*v[r]) @ n0) <= 0 or un(nr(*v[q])) @ un(nr(*v[r])) < .3: continue
                f[i], f[j] = q, r; used |= {i, j}; have.add((min(c, d), max(c, d))); fl += 1
        F = np.array(f); ed = edges(F); n = len(v); cnt = np.bincount(ed.ravel(), minlength=n)[:, None]; s = np.zeros_like(v); np.add.at(s, ed[:, 0], v[ed[:, 1]]); np.add.at(s, ed[:, 1], v[ed[:, 0]]); d = s / np.maximum(cnt, 1) - v; nn = T.near(v)[4]; nn = un(nn); d -= nn * (d * nn).sum(1, keepdims=True); mv = np.ones(n, bool); mv[list(bd)] = 0
        if fixed is not None: mv &= ~fixed
        w = v + d * slide * mv[:, None]; dd, _, q, _, qn = T.near(w); off = ((v - T.near(v)[2]) * nn).sum(1); q = q + un(qn) * np.clip(off, -.0004, .0004)[:, None] * .5; w = np.where(mv[:, None], q, v)
        a0 = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); a1 = np.cross(w[F[:, 1]] - w[F[:, 0]], w[F[:, 2]] - w[F[:, 0]]); bad = (un(a0) * un(a1)).sum(1) < .75; back = np.zeros(n, bool); back[F[bad].ravel()] = 1; v = np.where(back[:, None], v, w)
    a = v[F]; l = np.stack([np.linalg.norm(a[:, i] - a[:, (i + 1) % 3], axis=1) for i in range(3)], 1); ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); q = 2 * math.sqrt(3) * ar / (l ** 2).sum(1); print('ironed:', fl, 'flips, triangle quality 5 %', q_(q, .05), 'median', q_(q, .5), 'slivers under .2:', int((q < .2).sum()), 'off the form mm', round(1000 * float(T.near(a.mean(1))[0].max()), 2)); return v, F
def q_(x, p): return round(float(np.quantile(x, p)), 2)
