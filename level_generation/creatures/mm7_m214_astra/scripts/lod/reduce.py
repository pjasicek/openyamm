"""Far models and shadow models of the painted mesh: reduce.py [1 2 3] [s0 s1 s2 s3] -> work/lod/lod<i>.npz, shadow<i>.npz (v, f, n, w, src = row of the near mesh, comp).
Edges are collapsed onto one of their two ends, so every point left is a point of the near model with its own weights. The error (area x distance squared) is taken in fifteen poses at once, not in the bind alone: a knee, an armpit
or a finger that is flat in the bind and folds in a clip keeps its rings. Borders of materials and open edges count as surfaces of their own. DROP: small pieces that go into the texture of what they lie on (maps.py)."""
import heapq, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P = Path(__file__).resolve().parents[2]; D = P / 'work/lod'; unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
POSES = [('Standing', 0), ('Running', 5), ('Running', 16), ('Walking', 8), ('Attack', 9), ('Attack', 14), ('Attack', 21), ('Attack', 33), ('Attack', 45), ('Fidget', 36), ('Hit', 8), ('Death', 10), ('Death', 19), ('Dead', 0)]
g = np.load(P / 'work/frozen/rig.npz', allow_pickle=True); c = np.load(P / 'work/frozen/clips.npz'); V, F, W, NR = g['v'], g['f'], g['w'], g['n']; MT = np.array([str(x) for x in g['mats']])[g['mat']]; PV = np.array([str(x) for x in g['parts']])[g['part']]; PT = PV[F[:, 0]]
def pose(clip, k): R, p = c[clip + '|R'][k], c[clip + '|p'][k]; A = R @ g['R'].transpose(0, 2, 1); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, g['pos']))
X = np.stack([V] + [pose(*q) for q in POSES], 1)           # (v, poses, 3)
_, lab = connected_components(coo_matrix((np.ones(2 * len(F)), np.r_[F[:, :2], F[:, 1:]].T), (len(V),) * 2), False); CP = lab[F[:, 0]]; COMPS = {int(i): (PT[CP == i][0], MT[CP == i][0], int((CP == i).sum()), i) for i in np.unique(CP)}
def caps():
    """the slits of the hair shell that its locks cover, closed: only for models without locks"""
    i = max((n, i) for i, (p, m, n, _) in COMPS.items() if m == 'Hair')[1]; f = F[CP == i]; h = {(int(a), int(b)) for t in f for a, b in zip(t, np.roll(t, -1))}; nx = {}; [nx.setdefault(b, []).append(a) for a, b in h if (b, a) not in h]; loops = []
    while nx:
        a = next(iter(nx)); lp = [a]
        while True:
            q = nx.get(lp[-1])
            if not q: break
            b = q.pop(); 
            if not q: del nx[lp[-1]]
            if b in lp: loops.append(lp[lp.index(b):]); lp = lp[:lp.index(b) + 1]; 
            else: lp.append(b)
            if len(lp) == 1 and lp[0] not in nx: break
    loops = sorted((l for l in loops if len(l) > 2), key=lambda l: -np.linalg.norm(np.diff(V[l + l[:1]], axis=0), axis=1).sum()); print('hair shell: open loops', [len(l) for l in loops], 'the first is the hairline'); return np.array([(l[0], l[k], l[k + 1]) for l in loops[1:] for k in range(1, len(l) - 1)], int).reshape(-1, 3), int(np.flatnonzero(CP == i)[0]), i
def bowcaps():
    """grip, riser and limbs of the bow are open tubes under the bronze bands; far models close them, their bands no longer fit without a gap"""
    o, c_ = [], []
    for i, (p, m, *_) in COMPS.items():
        if p != 'Bow' or m == 'bronze': continue
        f = F[CP == i]; h = {(int(a), int(b)) for t in f for a, b in zip(t, np.roll(t, -1))}; nx = {b: a for a, b in h if (b, a) not in h}
        while nx:
            a, b = next(iter(nx.items())); lp = [a]
            while b != lp[0] and b in nx: lp.append(b); b = nx[b]
            for x in lp: nx.pop(x, None)
            o += [(lp[0], lp[k], lp[k + 1]) for k in range(1, len(lp) - 1)]; c_ += [i] * (len(lp) - 2)
    return np.array(o, int).reshape(-1, 3), np.array(c_, int)
def rings_(f):
    h = {(int(a), int(b)) for t in f for a, b in zip(t, np.roll(t, -1))}; nx = {a: b for a, b in h if (b, a) not in h}; o = []
    while nx:
        a, b = nx.popitem(); l = [a]
        while b != l[0] and b in nx: l.append(b); b = nx.pop(b)
        o.append(l)
    return o
OPENB = {i: rings_(F[CP == i]) for i, (p, *_) in COMPS.items() if p == 'Bow'}      # before the lids
N0 = len(F); cf, hf, hc = caps(); F = np.vstack([F, cf]); MT = np.r_[MT, np.full(len(cf), 'Hair')]; PT = np.r_[PT, np.full(len(cf), 'Head')]; CP = np.r_[CP, np.full(len(cf), hc)]; N1 = len(F); bf, bc = bowcaps(); f0 = np.array([np.flatnonzero(CP == i)[0] for i in bc], int); F = np.vstack([F, bf]); MT = np.r_[MT, MT[f0]]; PT = np.r_[PT, PT[f0]]; CP = np.r_[CP, bc]; OWN = np.r_[np.arange(N0), np.full(N1 - N0, hf), f0]
THIN = {i for i, (p, *_) in COMPS.items() if p in ('Arrows', 'String', 'Arrow.live', 'Fletching')}
def importance():
    q = np.ones(len(F)); m = V[F].mean(1); face = (PT == 'Head') & np.isin(MT, ['Skin', 'Eye']); q[face] = 5; q[face & (m[:, 1] < -.06) & (np.abs(m[:, 0]) < .05)] = 14; q[(PT == 'Head') & (np.abs(m[:, 0]) > .075) & np.isin(MT, ['Skin'])] = 10
    q[np.isin(PT, ['Hand.L', 'Hand.R'])] = 7; q[PT == 'Bow'] = 9; q[PT == 'String'] = 30; q[np.isin(PT, ['Arrow.live', 'Fletching', 'Arrows'])] = 7; q[MT == 'Hair'] = 2.5; q[np.isin(PT, ['Pocket.L', 'Pocket.R'])] = 1.5; q[MT == 'Tooth'] = 5; q[(MT == 'Vest') & (m[:, 2] > 1.40)] = 2.5; return q
IMP = importance()
def drop(level, shadow=False):
    """pieces of the near model that a far model carries in its texture only"""
    lin = [i for i, (p, m, n, _) in COMPS.items() if (m == 'Vest' and n < 200)]; locks = [i for i, (p, m, n, _) in COMPS.items() if m == 'Hair' and n < 100]; pins = [i for i, (p, m, *_) in COMPS.items() if m == 'Pin']; lace = [i for i, (p, m, *_) in COMPS.items() if p in ('Leg.L', 'Leg.R') and m == 'Cord']
    cord = [i for i, (p, m, *_) in COMPS.items() if p == 'Chest' and m == 'Cord']; tooth = [i for i, (p, m, *_) in COMPS.items() if m == 'Tooth']; tabs = [i for i, (p, m, *_) in COMPS.items() if m in ('Tab', 'Flap')]; hem = [i for i, (p, m, n, _) in COMPS.items() if m == 'Trousers' and n < 100]
    edge = [i for i, (p, m, *_) in COMPS.items() if m == 'Edge']; pock = [i for i, (p, m, *_) in COMPS.items() if p in ('Pocket.L', 'Pocket.R')]
    o = {1: lace, 2: lace + pins + locks + tabs, 3: lace + pins + locks + tabs + cord + tooth + edge + pock}[max(level, 1)]
    if shadow: o = sorted(set(o + lin + pins + lace + cord + tooth + tabs + (locks if level else [])))
    if shadow and level >= 2:                              # what lies inside the outline of its neighbours at 192 texels and below
        o += edge + pock + [i for i, (p, m, *_) in COMPS.items() if p == 'Arrows' or m in ('fletch', 'nock')] + [i for k, i in enumerate(i for i, (p, *_) in COMPS.items() if p == 'Fletching') if k % 2]
        if level == 3: o += [i for i, (p, *_) in COMPS.items() if p == 'Feather']
    return set(o)
def rings(f):
    h = {(int(a), int(b)) for t in f for a, b in zip(t, np.roll(t, -1))}; nx = {a: b for a, b in h if (b, a) not in h}; o = []
    while nx:
        a, b = next(iter(nx.items())); l = [a]; nx.pop(a)
        while b != l[0] and b in nx: l.append(b); b = nx.pop(b)
        o.append(l)
    return o
def close_up(level):
    """far models only, never the shadows: cloth and its lining become one folded piece, whose inner edge ends 5 mm under the skin and goes with the skin's bones; so no view gets between cloth and skin. The outer edge of the cloth stays where it is.
    The bronze bands of the bow become closed pieces, and the parts under them meet. Level 3 has no fur strips: there the edge of vest and trousers itself goes out to where the fur ended, so the cloth covers as much as near by."""
    global F, V, X, W, MT, PT, CP, OWN, IMP, N2, KEEP8
    KEEP8 = {i for i, (p, m, *_) in COMPS.items() if p == 'Bow' and m == 'bronze'}
    from scipy.spatial import cKDTree
    V, X, W, F = V.copy(), X.copy(), W.copy(), F.copy(); sk = F[(MT == 'Skin') & np.isin(PT, ['Chest', 'Neck', 'Arm.L', 'Arm.R', 'Leg.L', 'Leg.R', 'Boot.L', 'Boot.R'])]; B = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8; T = cKDTree(np.einsum('bk,fkc->fbc', B, V[sk]).reshape(-1, 3)); nb = len(B); to = np.arange(len(V)); far = 0
    for i, (p, m, n, _) in COMPS.items():
        if not (m == 'Vest' and n < 200 or m == 'Trousers' and n < 100): continue
        shell = max((k, j) for j, (p2, m2, k, _) in COMPS.items() if m2 == m)[1]; rim = np.array(sorted({a for l in rings(F[CP == shell]) for a in l})); t = cKDTree(V[rim]); L = rings(F[CP == i]); d = [np.median(t.query(V[l])[0]) for l in L]; o = L[int(np.argmin(d))]; q, j = t.query(V[o]); assert len(L) == 2 and q.max() < .009, (i, q.max()); to[o] = rim[j]
        l = np.array(L[int(np.argmax(d))]); q, j = T.query(V[l]); c = sk[j // nb]; b = B[j % nb]; near = c[np.arange(len(l)), b.argmax(1)]; pn = unit(np.cross(V[c[:, 1]] - V[c[:, 0]], V[c[:, 2]] - V[c[:, 0]])); V[l] = np.einsum('nk,nkc->nc', b, V[c]) - .005 * pn; W[l] = W[near]; far = max(far, q.max())
    if level == 3:
        fur = np.unique(F[MT == 'Edge']); tf = cKDTree(V[fur]); out = 0
        for sh in (max((k, j) for j, (p2, m2, k, _) in COMPS.items() if m2 == m)[1] for m in ('Vest', 'Trousers')):
            f = F[CP == sh]; E = {(int(a), int(b)): int(c) for q in f for a, b, c in zip(q, np.roll(q, -1), np.roll(q, -2))}
            for l in rings(f):
                if sh == max((k, j) for j, (p2, m2, k, _) in COMPS.items() if m2 == 'Trousers')[1] and V[l][:, 2].mean() < .6: continue      # hems have no fur
                e = np.array([unit((V[a] + V[b]) / 2 - V[E[a, b]]) for a, b in zip(l, np.roll(l, -1))]); d = unit(V[np.roll(l, -1)] - V[l]); e = unit(e - (e * d).sum(1)[:, None] * d); o = unit(e + np.roll(e, 1, 0)); al = unit(d + np.roll(d, 1, 0)); g_ = np.zeros(len(l))
                for i, a in enumerate(l): j = fur[tf.query_ball_point(V[a], .034)]; q = V[j] - V[a]; q = q[np.abs(q @ al[i]) < .012]; g_[i] = np.clip((q @ o[i]).max(), 0, .024) if len(q) else 0
                g_ = (g_ + np.roll(g_, 1) + np.roll(g_, -1)) / 3; V[l] += o * g_[:, None]; out = max(out, g_.max())
        print('cloth edges go out to the end of the fur, at most mm %.0f' % (1000 * out))
    ends = [(i, l) for i, (p, m, *_) in COMPS.items() if p == 'Bow' and m != 'bronze' for l in OPENB[i]]; mid = np.array([V[l].mean(0) for _, l in ends]); gaps = []
    near = []
    for k_, (i, l) in enumerate(ends): q = np.linalg.norm(mid - mid[k_], axis=1); q[[j for j, (i2, _) in enumerate(ends) if i2 == i]] = 9; cen = V[np.unique(F[CP == i])].mean(0); out_ = unit(mid[k_] - cen); q[((mid - mid[k_]) @ out_) < -.004] = 9; near.append((int(q.argmin()), float(q.min()), out_))
    for k_, (i, l) in enumerate(ends):
        j, q, out_ = near[k_]
        if q < .03: V[l] += (mid[j] - mid[k_]) * (.5 if near[j][0] == k_ else 1) + out_ * .005; gaps.append(q)      # half way each, or all the way to a neighbour that has a nearer one; then 5 mm into each other, for the bend of the draw
    print('parts of the bow meet under the bands: gaps were mm', (1000 * np.array(gaps)).round(1).tolist())
    F = to[F]; X = np.stack([V] + [pose(*q) for q in POSES], 1); f_, o_, c_ = [], [], []
    for i, (p, m, *_) in COMPS.items():
        if p == 'Bow' and m == 'bronze':
            for l in rings(F[CP == i]): f_ += [(l[0], l[k + 1], l[k]) for k in range(1, len(l) - 1)]; o_ += [int(np.flatnonzero(CP == i)[0])] * (len(l) - 2); c_ += [i] * (len(l) - 2)
    o_ = np.array(o_); keep = np.r_[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]), np.ones(len(f_), bool)]; F = np.vstack([F, f_]); MT, PT, CP, OWN, IMP = np.r_[MT, MT[o_]], np.r_[PT, PT[o_]], np.r_[CP, c_], np.r_[OWN, OWN[o_]], np.r_[IMP, IMP[o_]]; N2 = keep; print('linings go to the skin, at most mm %.0f; lost triangles' % (1000 * far), int((~keep).sum()), 'lids on bands', len(f_))
N2 = None; KEEP8 = set()
class Mesh:
    def __init__(s, f, imp, border=1.0, mats=None, cf=None):
        s.f = [tuple(map(int, t)) for t in f]; s.live = [True] * len(f); s.vf = {}
        for i, t in enumerate(s.f):
            for a in t: s.vf.setdefault(a, set()).add(i)
        s.alive = len(f); K = X.shape[1]; s.Q = np.zeros((len(V), K, 4, 4)); p = X[f]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(n, axis=-1); nn = n / np.maximum(a, 1e-20)[..., None]; pl = np.concatenate([nn, -(nn * p[:, 0]).sum(-1)[..., None]], -1); q = np.einsum('fki,fkj->fkij', pl, pl) * (a / 6 * imp[:, None])[..., None, None]
        for k in range(3): np.add.at(s.Q, f[:, k], q)
        e = {}
        for i, t in enumerate(s.f):
            for k in range(3): e.setdefault((min(t[k], t[k - 2]), max(t[k], t[k - 2])), []).append(i)
        s.open = set()
        for (u, v), fs in e.items():
            op = len(fs) == 1
            if op: s.open |= {u, v}
            if op or (mats is not None and mats[fs[0]] != mats[fs[1]]):
                for i in fs: d = X[v] - X[u]; m = unit(np.cross(d, nn[i])); P4 = np.concatenate([m, -(m * X[u]).sum(-1)[..., None]], -1); L2 = (d ** 2).sum(-1); z = np.einsum('ki,kj->kij', P4, P4) * (L2 * border * imp[i] * (.35 if op else .6 if mats[fs[0]].rstrip('0123456789') == mats[fs[1]].rstrip('0123456789') else .12))[:, None, None]; s.Q[u] += z; s.Q[v] += z
        s.size = {}; s.cf = np.array([lab[t[0]] for t in s.f]) if cf is None else cf.copy(); s.left = {int(i): int((s.cf == i).sum()) for i in np.unique(s.cf)}; s.stamp = {}; s.heap = []; s.H = np.concatenate([X, np.ones((*X.shape[:2], 1))], -1)
    def ring(s, u): return {b for i in s.vf[u] for b in s.f[i]} - {u}
    def push(s, u):
        s.stamp[u] = s.stamp.get(u, 0) + 1; r = np.array(sorted(s.ring(u)))
        if not len(r): return
        h = s.H[r]; e = np.einsum('rki,rkij,rkj->rk', h, s.Q[u][None] + s.Q[r], h); e = .5 * e.mean(1) + .5 * e.max(1) + 1e-11 * ((V[r] - V[u]) ** 2).sum(1); o = np.argsort(e)[:6]
        for j in o: heapq.heappush(s.heap, (float(e[j]), s.stamp[u], u, int(r[j])))
    def can(s, u, v):
        fu = s.vf[u]; both = [i for i in fu if v in s.f[i]]; opp = {b for i in both for b in s.f[i]} - {u, v}
        if not both or (s.ring(u) & s.ring(v)) != opp or len(opp) != len(both): return False
        if u in s.open and not (len(both) == 1 and v in s.open): return False
        if s.left[int(s.cf[both[0]])] - len(both) < (8 if int(s.cf[both[0]]) in KEEP8 else 4 if u not in s.open else 2): return False
        rest = [s.f[i] for i in fu if v not in s.f[i]]
        if not rest: return False
        t = np.array(rest); a = X[t]; t2 = np.where(t == u, v, t); b = X[t2]; n1 = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n2 = np.cross(b[:, 1] - b[:, 0], b[:, 2] - b[:, 0]); l1, l2 = np.linalg.norm(n1, axis=-1), np.linalg.norm(n2, axis=-1); cs = (n1 * n2).sum(-1) / np.maximum(l1 * l2, 1e-24)
        thin = s.cf[both[0]] in THIN
        if thin: return bool((l2[:, 0] > 1e-9).all())
        if (cs[:, 0] < .25).any() or (cs < -.1).any(): return False
        e = b[:, 0] - b[:, [1]][:, 0]; m = np.maximum.reduce([((b[:, i, 0] - b[:, i - 1, 0]) ** 2).sum(-1) for i in range(3)]); return bool((l2[:, 0] / np.maximum(m, 1e-20) > .035).all())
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
def make(level, cap, shadow=False):
    d = drop(level, shadow); k = ~np.isin(CP, list(d)); k[N0:N1] = level >= 2 or (shadow and level >= 1); imp = IMP.copy()
    if not shadow: k &= N2; imp[MT == 'bronze'] *= 1.5
    if shadow: imp[:] = 1; imp[PT == 'Bow'] = 5; imp[np.isin(PT, ['Hand.L', 'Hand.R'])] = 2.5; imp[PT == 'Head'] = 1.6; imp[PT == 'String'] = 12
    imp[MT == 'Guard'] *= 3
    if level == 3: imp[MT == 'horn'] *= 6
    if level == 2 and not shadow: imp[PT == 'Head'] *= 2; imp[MT == 'Edge'] *= 2.5; imp[PT == 'Hand.R'] *= 1.5
    mats = np.char.add(MT, np.isin(PT, ['Head']).astype(str)); M = Mesh(F[k], imp[k], mats=mats[k]) if shadow else Mesh(F[k], imp[k], mats=np.char.add(mats, CP.astype(str))[k], cf=CP[k]); f, own = M.go(cap); own = np.flatnonzero(k)[own]; vi, r = np.unique(f, return_inverse=True); r = r.reshape(-1, 3)
    p = V[vi][r]; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n = np.zeros((len(vi), 3)); [np.add.at(n, r[:, j], fn) for j in range(3)]; n = unit(.64 * NR[vi] + .36 * unit(n)); name = ('shadow' if shadow else 'lod') + str(level); D.mkdir(exist_ok=True); np.savez(D / f'{name}.npz', v=V[vi], f=r, n=n, w=W[vi], src=vi, own=OWN[own], comp=CP[own], drop=np.array(sorted(d), int))
    z = {}; [z.__setitem__(x, z.get(x, 0) + 1) for x in PT[own]]; print(name, len(f), 'triangles', len(vi), 'points, last error', f'{M.last:.2e}', z, flush=True)
CAP = {'1': 3750, '2': 1490, '3': 840, 's0': 1200, 's1': 1000, 's2': 600, 's3': 350}
if __name__ == '__main__':
    for a in sorted(sys.argv[1:] or CAP, key=lambda a: a[0] != 's'):
        k, _, n = a.partition('=')
        if k[0] != 's': assert N2 is None, 'one far level per run'; close_up(int(k))
        make(int(k[-1]), int(n or CAP[k]), k[0] == 's')
