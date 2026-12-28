"""Far models and shadow models: reduce.py <body|club> <level>=<triangles> [s<level>=<triangles>] ... -> work/lod/<body|club>_{lod,shadow}<i>.npz (v, f, n, w, src, own, comp, drop).
Edges are collapsed onto one of their ends, so every point left is a point of the near model with its own weights. The error (area x distance squared) is taken in fifteen poses at once, not in the bind alone: a knee, an armpit or a cloth fold that is flat
in the bind keeps its rings. Pieces left out (drop) stay in the texture of what they lie on (maps.py)."""
import heapq, sys
from data import *
def drop(g, what, level, shadow):
    p = {c: g['PT'][g['CP'] == c][0] for c in np.unique(g['CP'])}
    if what == 'club': o = [] if level < 2 and not shadow else ['Knot'] if level < 2 else ['Knot', 'Cap'] if level == 2 and not shadow else ['Knot', 'Cap', 'Band']
    else:
        small = ['Plate stud', 'Rim stud', 'Crest stud', 'Shin cord', 'Wrap cord', 'Bicep cord']; o = {0: [], 1: small, 2: small + ['Band stud', 'Vest stud', 'NailsL', 'NailsR', 'Spike base', 'Shin bone', 'Bicep bone']}
        o[3] = o[2] + ['Horn base', 'Crest', 'Cross band']; o = o[level] if not shadow else o[3] + ['Eyes', 'Tusk', 'Buckle'] if level < 2 else o[3] + ['Eyes', 'Tusk', 'Buckle', 'Belt', 'Vest', 'Wrap']
    return {c for c, n in p.items() if n in o}
def importance(g, what, level, shadow):
    q = np.ones(len(g['F'])); m = g['V'][g['F']].mean(1); PT, PP = g['PT'], g['PP']
    if what == 'club': q[PT == 'Spike'] = 2.5; q[PP == 'Club handle'] = 2; return q
    if shadow: q[np.isin(PT, ['Horn', 'Spike'])] = 5; q[np.char.startswith(PP, 'Hand')] = 2; q[np.isin(PT, ['Helmet'])] = 1.5; return q
    f = PP == 'Face'; q[f] = 4; q[f & (m[:, 2] > .30)] = 9; q[np.isin(PT, ['Eyes', 'Tusk'])] = 14; q[np.isin(PT, ['Horn', 'Spike'])] = 7; q[PT == 'Helmet'] = 2.5; q[np.char.startswith(PP, 'Hand')] = 4; q[PT == 'Buckle'] = 5; q[np.isin(PT, ['Skirt'])] = 2; q[PT == 'Rag'] = 3 if level > 1 else 2; q[np.isin(PT, ['Cuff', 'Greave'])] = 5; q[PT == 'Nape'] = 2; q[np.char.startswith(PP, 'Foot')] = 1.5
    q[np.isin(PP, ['Hips'])] = .5; q[~g['SEEN'].astype(bool)] *= .35; return q
def spikes(g, sides):
    """each spike of the club as an open pyramid: its tip and <sides> points of its foot, which stands in the wood"""
    out, own = [], []
    for c in np.unique(g['CP'][g['PT'] == 'Spike']):
        t = np.flatnonzero(g['CP'] == c); i = np.unique(g['F'][t]); v = g['V'][i]; m = v.mean(0); tip = i[np.argmax((v[:, [0, 1]] ** 2).sum(1) + 0 * v[:, 2])]; ax = unit(g['V'][tip] - m); h = (v - m) @ ax; b = i[h < h.min() + .25 * np.ptp(h)]; e = unit(np.cross(ax, [0, 0, 1.] if abs(ax[2]) < .9 else [1., 0, 0])); k = g['V'][b] - m; rad = np.linalg.norm(k - (k @ ax)[:, None] * ax, axis=1); an = np.arctan2(k @ np.cross(ax, e), k @ e); a0 = an[rad.argmax()]; ring = []
        for j in range(sides): d = np.angle(np.exp(1j * (an - a0 - 2 * np.pi * j / sides))); ring.append(b[np.argmin(abs(d) - .3 * rad / rad.max())])
        for j in range(sides):
            q = (ring[j], ring[(j + 1) % sides], tip); x = g['V'][list(q)]; nn = np.cross(x[1] - x[0], x[2] - x[0]); q = q if nn @ (x.mean(0) - m - ((x.mean(0) - m) @ ax) * ax) > 0 else (q[1], q[0], q[2]); out.append(q); fn = np.cross(g['V'][g['F'][t]][:, 1] - g['V'][g['F'][t]][:, 0], g['V'][g['F'][t]][:, 2] - g['V'][g['F'][t]][:, 0]); own.append(t[np.argmax(unit(fn) @ unit(nn * (1 if q[0] == ring[j] else -1)))])
    return np.array(out), np.array(own)
def horns(g, rows):
    """each horn as a three-sided tube through <rows> of its rings (counted from the tip), closed by the tip"""
    out, own = [], []
    for c in np.unique(g['CP'][g['PT'] == 'Horn']):
        t = np.flatnonzero(g['CP'] == c); f = g['F'][t]; i = np.unique(f); V = g['V']; near = {a: set(f[(f == a).any(1)].ravel()) - {a} for a in i}; tip = min(i, key=lambda a: np.mean([np.linalg.norm(V[a] - V[b]) for b in near[a]])); lev = {tip: 0}; q = [tip]
        while q:
            a = q.pop(0)
            for b in near[a]:
                if b not in lev: lev[b] = lev[a] + 1; q.append(b)
        R = [np.array([a for a in i if lev[a] == k]) for k in range(1, max(lev.values()) + 1)]; R = [x for x in R if len(x) > 3]; mid = [V[x].mean(0) for x in R]; pick = [R[min(k, len(R) - 1)] for k in rows]; m = [V[x].mean(0) for x in pick]; rings = []; e = None; ctr = V[i].mean(0)
        for k, x in enumerate(pick):
            ax = unit((m[k] - (m[k + 1] if k + 1 < len(m) else V[tip]))); e = unit(np.cross(ax, [0, 0, 1.])) if e is None else unit(e - (e @ ax) * ax); u = np.cross(ax, e); d = V[x] - m[k]; an = np.arctan2(d @ u, d @ e); rings.append([x[np.argmin(abs(np.angle(np.exp(1j * (an - 2 * np.pi * j / 3)))))] for j in range(3)])
        q = []
        for a, b in zip(rings[:-1], rings[1:]):
            for j in range(3): q += [(a[j], a[(j + 1) % 3], b[j]), (a[(j + 1) % 3], b[(j + 1) % 3], b[j])]
        q += [(rings[-1][j], rings[-1][(j + 1) % 3], tip) for j in range(3)]; axis = np.array(m); fn = unit(np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])); fc = V[f].mean(1)
        for w in q:
            x = V[list(w)]; n = np.cross(x[1] - x[0], x[2] - x[0]); cen = x.mean(0); near_ = axis[np.argmin(((axis - cen) ** 2).sum(1))]; w = w if n @ (cen - near_ - 0) > 0 else (w[1], w[0], w[2]); n = unit(n if n @ (cen - near_) > 0 else -n); out.append(w); own.append(t[np.argmin(((fc - cen) ** 2).sum(1) * 1e3 - .3 * (fn @ n))])
    return np.array(out), np.array(own)
class Mesh:
    def __init__(s, g, f, imp, mats, border=1.):
        s.X = X = g['X']; s.V = V = g['V']; s.f = [tuple(map(int, t)) for t in f]; s.live = [True] * len(f); s.vf = {}
        for i, t in enumerate(s.f):
            for a in t: s.vf.setdefault(a, set()).add(i)
        s.alive = len(f); s.Q = np.zeros((len(V), X.shape[1], 4, 4)); p = X[f]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(n, axis=-1); nn = n / np.maximum(a, 1e-20)[..., None]; pl = np.concatenate([nn, -(nn * p[:, 0]).sum(-1)[..., None]], -1); q = np.einsum('fki,fkj->fkij', pl, pl) * (a / 6 * imp[:, None])[..., None, None]
        for k in range(3): np.add.at(s.Q, f[:, k], q)
        e = {}
        for i, t in enumerate(s.f):
            for k in range(3): e.setdefault((min(t[k], t[k - 2]), max(t[k], t[k - 2])), []).append(i)
        s.open = set()
        for (u, v), fs in e.items():
            op = len(fs) == 1
            if op: s.open |= {u, v}
            if op or mats[fs[0]] != mats[fs[1]]:
                for i in fs: d = X[v] - X[u]; m = unit(np.cross(d, nn[i])); P4 = np.concatenate([m, -(m * X[u]).sum(-1)[..., None]], -1); L2 = (d ** 2).sum(-1); z = np.einsum('ki,kj->kij', P4, P4) * (L2 * border * imp[i] * (.35 if op else .10))[:, None, None]; s.Q[u] += z; s.Q[v] += z
        s.cf = np.array([g['lab'][t[0]] for t in s.f]); s.left = {int(i): int((s.cf == i).sum()) for i in np.unique(s.cf)}; s.stamp = {}; s.heap = []; s.H = np.concatenate([X, np.ones((*X.shape[:2], 1))], -1); s.last = 0
    def ring(s, u): return {b for i in s.vf[u] for b in s.f[i]} - {u}
    def push(s, u):
        s.stamp[u] = s.stamp.get(u, 0) + 1; r = np.array(sorted(s.ring(u)))
        if not len(r): return
        h = s.H[r]; e = np.einsum('rki,rkij,rkj->rk', h, s.Q[u][None] + s.Q[r], h); e = .5 * e.mean(1) + .5 * e.max(1) + 1e-11 * ((s.V[r] - s.V[u]) ** 2).sum(1)
        for j in np.argsort(e)[:6]: heapq.heappush(s.heap, (float(e[j]), s.stamp[u], u, int(r[j])))
    def can(s, u, v):
        X = s.X; fu = s.vf[u]; both = [i for i in fu if v in s.f[i]]; opp = {b for i in both for b in s.f[i]} - {u, v}
        if not both or (s.ring(u) & s.ring(v)) != opp or len(opp) != len(both): return False
        if u in s.open and not (len(both) == 1 and v in s.open): return False
        if s.left[int(s.cf[both[0]])] - len(both) < (4 if u not in s.open else 2): return False
        rest = [s.f[i] for i in fu if v not in s.f[i]]
        if not rest: return False
        t = np.array(rest); a = X[t]; b = X[np.where(t == u, v, t)]; n1 = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n2 = np.cross(b[:, 1] - b[:, 0], b[:, 2] - b[:, 0]); l1, l2 = np.linalg.norm(n1, axis=-1), np.linalg.norm(n2, axis=-1); cs = (n1 * n2).sum(-1) / np.maximum(l1 * l2, 1e-24)
        if (cs[:, 0] < .2).any() or (cs < -.2).any(): return False
        m = np.maximum.reduce([((b[:, i, 0] - b[:, i - 1, 0]) ** 2).sum(-1) for i in range(3)]); return bool((l2[:, 0] / np.maximum(m, 1e-20) > .03).all())
    def go(s, target):
        for u in list(s.vf): s.push(u)
        while s.alive > target and s.heap:
            e, st, u, v = heapq.heappop(s.heap)
            if u not in s.vf or v not in s.vf or st != s.stamp[u] or not s.can(u, v): continue
            for i in list(s.vf[u]):
                t = s.f[i]
                if v in t:
                    for b in t: s.vf[b].discard(i)
                    s.live[i] = False; s.alive -= 1; s.left[int(s.cf[i])] -= 1
                else: s.f[i] = tuple(v if b == u else b for b in t); s.vf[v].add(i)
            del s.vf[u]; s.Q[v] += s.Q[u]; s.last = e
            for b in s.ring(v) | {v}: s.push(b)
        return np.array([t for t, l in zip(s.f, s.live) if l]), np.array([i for i, l in enumerate(s.live) if l])
def make(g, what, level, cap, shadow):
    d = drop(g, what, level, shadow); k = ~np.isin(g['CP'], list(d)); sp = spikes(g, 4 if level == 1 and not shadow else 3) if what == 'club' else None; k &= (g['PT'] != 'Spike') if sp else True; sp = horns(g, (7, 5, 3) if level == 2 or shadow and level < 2 else (7, 4)) if what == 'body' and (level > 1 or shadow) else sp; k &= (g['PT'] != 'Horn') if what == 'body' and sp else True; k &= (g['PP'] != 'Rag in') if what == 'body' and (level > 1 or shadow) else True; imp = importance(g, what, level, shadow); mats = np.char.add(g['MT'], (g['PP'] == 'Face').astype(str)) if not shadow else np.zeros(len(k), int); M = Mesh(g, g['F'][k], imp[k], mats[k]); f, own = M.go(cap - (len(sp[0]) if sp else 0)); own = np.flatnonzero(k)[own]; f, own = (np.vstack([f, sp[0]]), np.r_[own, sp[1]]) if sp else (f, own); vi, r = np.unique(f, return_inverse=True); r = r.reshape(-1, 3)
    x = g['V'][vi]; bad = [c for c in np.unique(g['CP'][own]) if (lambda t: len(t) >= 4 and len(t) < 40 and np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), axis=0, return_counts=True)[1].min() == 2 and (x[t[:, 0]] * np.cross(x[t[:, 1]], x[t[:, 2]])).sum() <= 0)(r[g['CP'][own] == c])]
    if bad: print('  pieces that collapsed inside out, left to the texture:', [str(g['PT'][g['CP'] == c][0]) for c in bad]); d |= set(bad); keep = ~np.isin(g['CP'][own], bad); f, own = f[keep], own[keep]; vi, r = np.unique(f, return_inverse=True); r = r.reshape(-1, 3)
    v = g['V'][vi]; p = v[r]; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n = np.zeros((len(vi), 3)); [np.add.at(n, r[:, j], fn) for j in range(3)]; n = unit(.6 * g['NR'][vi] + .4 * unit(n)); name = f"{what}_{'shadow' if shadow else 'lod'}{level}"
    if what == 'body' and level > 1 and not shadow:          # the loincloth lost its inner layer: its outer faces once more, turned, 4 mm further in, with the picture of the inner side
        k = np.flatnonzero(g['PT'][own] == 'Rag'); q, t = np.unique(r[k], return_inverse=True); t = t.reshape(-1, 3)[:, ::-1] + len(v); i = np.flatnonzero(g['PP'] == 'Rag in'); c = g['V'][g['F'][i]].mean(1); own = np.r_[own, i[np.argmin(((v[r[k]].mean(1)[:, None] - c[None]) ** 2).sum(2), 1)]]; r = np.r_[r, t]; v = np.r_[v, v[q] - n[q] * .004]; n = np.r_[n, -n[q]]; vi = np.r_[vi, vi[q]]
    np.savez(D / f'{name}.npz', v=v, f=r, n=n, w=g['W'][vi], src=vi, own=own, comp=g['CP'][own], drop=np.array(sorted(d), int), big=g['PP'][own] == 'Face'); z = {}
    for x in g['PT'][own]: z[str(x)] = z.get(str(x), 0) + 1
    print(name, len(r), 'triangles', len(vi), 'points, last error', f'{M.last:.2e}', z, flush=True)
if __name__ == '__main__':
    what = sys.argv[1]; g = body() if what == 'body' else club()
    for a in sys.argv[2:]: k, _, n = a.partition('='); make(g, what, int(k[-1]), int(n), k[0] == 's')
