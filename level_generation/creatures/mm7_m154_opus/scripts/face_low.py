"""The head's game mesh from the base mesh's own loops (used by low.py; from an earlier character, same base mesh and numbers). A blind thinning tore the lids, the closing line of the mouth and the nostrils.
cage(o): puts the sculpted base mesh ('cid' = its vertex numbers) into the object, without eye sockets and mouth cavity, both lips welded on one line with two peaks.
simplify(o, n): thins it by half edge collapses on one side and mirrors the result; the loops of lids, crease, seam and lip border are locked, so they stay.
eyes(skin, O): the lid margin gets its thickness (tapering to the corners), and each eye is a patch that ends on that margin: no gap can open there.
All numbers are vertices of his left side in work/skin_cage.npz (head.py); the other side is found by mirroring."""
import bpy, bmesh, heapq, math
from pathlib import Path
import numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]
R1 = [3856, 3857, 3858, 3859, 3860, 3861, 3862, 3863, 3864, 3982, 3865, 3866, 3867, 3868, 3869, 3870, 3871, 3983, 3872, 3879, 3878, 3877, 3876, 3880, 3875, 3874, 3873, 3855]      # front edge of the lids
R2 = [2387, 2391, 2394, 2397, 2400, 2403, 2406, 2409, 2412, 3931, 2415, 2418, 2421, 2422, 2425, 2428, 2431, 3936, 2434, 2457, 2454, 2451, 2448, 2484, 2445, 2442, 2439, 2388]
R3 = [2472, 2474, 2475, 2465, 2466, 2467, 2468, 2469, 2470, 3938, 2471, 2458, 2459, 2460, 2461, 2462, 2463, 3937, 2464, 2482, 2481, 2480, 2479, 2486, 2478, 2477, 2476, 2473]      # the upper lid's crease
KEEP = [0, 1, 2, 3, 6, 10, 11, 12, 13, 14, 15, 16, 18, 20, 23, 24, 25, 26, 27]
UP = {468: 0, 2823: 1, 2820: 2, 2817: 3, 2812: 4, 4195: 4, 2808: 5, 2776: 6, 2775: 6, 2789: 7, 3835: 7, 2787: 7, 2788: 7, 3808: 7, 2802: 7}; LO = {494: 0, 2842: 2, 2836: 4, 2830: 5, 2797: 6}      # both lips' inner edges -> points of the seam
def seam_():                                               # the closing line of the mouth on this face: x, height under the eyes, from the detailed skin
    d = np.load(P / 'work/skin_cage.npz'); X, EZ = d['X'], float(d['EZ']); z = lambda *i: float(np.mean([X[k][2] for k in i])) - EZ; xc = float(X[2802][0]); zc = z(2802, 2797); z0 = z(468, 494); t = np.array([0, .12, .26, .40, .56, .74, .88, 1.])
    return np.c_[t * xc, z0 + (zc - z0) * t ** 2.2 + np.array([0, .0002, .0005, .0004, 0, 0, 0, 0])]
SEAM = seam_()      # x, height under the eyes: a slight dip, two peaks, one line to the corner
RIM_N, PIT = [2690, 2724, 2705, 2756, 2712, 2691], [2757, 2754, 2747, 2755, 2752, 2745, 2746, 2751, 2744, 2741, 2748, 2711, 2710]            # nostril: its rim and the bottom of the dent
RIM_U = [466, 2821, 2818, 2815, 2810, 4193]            # some points of the lips' border
def data():
    d = np.load(P / 'work/skin_cage.npz'); X = d['X'].copy(); F = [[int(i) for i in f if i >= 0] for f in d['F']]; EZ = float(d['EZ']); kd = KDTree(len(X)); [kd.insert(x, i) for i, x in enumerate(X)]; kd.balance(); M = np.array([kd.find(x * [-1, 1, 1])[1] for x in X]); assert (M[M] == np.arange(len(X))).all(), 'not symmetric'
    return X, F, EZ, M
def crs(a, b): return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])
def inside(F, ring, outer):
    """Faces enclosed by a closed ring: flood from the side that does not touch `outer`."""
    E = defaultdict(list)
    for k, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): E[min(a, b), max(a, b)].append(k)
    W = {(min(a, b), max(a, b)) for a, b in zip(ring, ring[1:] + ring[:1])}; o = set(outer); st = [k for e in W for k in E[e] if not o & set(F[k])]; S = set(st)
    while st:
        f = F[st.pop()]
        for a, b in zip(f, f[1:] + f[:1]):
            e = (min(a, b), max(a, b))
            if e not in W: [(S.add(q), st.append(q)) for q in E[e] if q not in S]
    return S
def cage(o):
    X, F, EZ, M = data(); m = lambda L: [int(M[i]) for i in L]; drop = inside(F, R1, [2385, 2390, 2393, 2396, 2399, 2402, 2405, 2408, 2411, 3932, 2414, 2417, 2420, 2423, 2426, 2429, 2432, 3934, 2435, 2456, 2453, 2450, 2447, 2483, 2444, 2441, 2438, 2386]); drop |= inside(F, m(R1), m([2385, 2390, 2393, 2396, 2399, 2402, 2405, 2408, 2411, 3932, 2414, 2417, 2420, 2423, 2426, 2429, 2432, 3934, 2435, 2456, 2453, 2450, 2447, 2483, 2444, 2441, 2438, 2386]))
    half = [468, 2823, 2820, 2817, 2812, 4195, 2808, 2776, 2775, 2789, 3835, 2787, 2788, 3808, 2802, 2797, 2830, 2836, 2842, 494]; q = [509, 2856, 2855, 2854, 2853, 4203, 2852, 2845, 2846, 2847, 3836, 2848, 2849, 3807, 2851, 2850, 2857, 2858, 2859, 513]; drop |= inside(F, half + m(half[1:-1])[::-1], q + m(q)); print('face: cavity faces out', len(drop), 'of', len(F))
    # both lips on the seam
    upx = np.array([X[i] for i in (468, 2823, 2820, 2817, 2812, 4195, 2808, 2776, 2775, 3835)]); to = {}; first = {}
    for S_, side in ((UP, 0), (LO, 0)):
        for v, k in S_.items(): first.setdefault(k, v); to[v] = first[k]; to[int(M[v])] = int(M[first[k]])
    for k, v in first.items(): X[v] = [SEAM[k, 0], np.interp(SEAM[k, 0], upx[:, 0], upx[:, 1]) + .0007 * (k < 6), EZ + SEAM[k, 1]]; X[M[v]] = X[v] * [-1, 1, 1]
    for v in PIT: X[v] += [0, -.0005, .0022 if v not in (2741, 2748, 2711, 2710, 2744) else .0008]; X[M[v]] = X[v] * [-1, 1, 1]      # a real, shallow dent
    wing = X[2655].copy()
    for v in range(len(X)):                                  # the edge of the nostril wing stood 2.4 mm over the rim: from the front one saw a lit shard under it
        if v in RIM_N or v in PIT or X[v][0] <= .001 or np.linalg.norm(X[v] - wing) > .008: continue
        X[v] += np.array([.0002, 0, -.0021]) * np.exp(-(np.linalg.norm(X[v] - wing) / .0032) ** 2); X[M[v]] = X[v] * [-1, 1, 1]
    nb_ = defaultdict(set); [nb_[a].update((b, int(to.get(b, b)))) for k, f in enumerate(F) if k not in drop for a, b in list(zip(f, f[1:] + f[:1])) + list(zip(f[1:] + f[:1], f))]; ce = X[first[7]].copy(); lipv = set(to); ar = [i for i in nb_ if i not in lipv and np.linalg.norm(X[i] - ce) < .0042]
    for _ in range(10):                                      # the folds round the corner of the mouth, smaller than a pixel in the game, tore into notches
        Y = {i: X[i] * .5 + .5 * np.mean([X[j] for j in nb_[i]], 0) for i in ar}
        for i, y_ in Y.items(): X[i] = y_; X[M[i]] = y_ * [-1, 1, 1]
    miss = {(first[0], first[2]): first[1], (first[2], first[4]): first[3]}; miss |= {(int(M[a]), int(M[b])): int(M[c]) for (a, b), c in miss.items()}; miss |= {(b, a): c for (a, b), c in list(miss.items())}
    N = []
    for k, f in enumerate(F):
        if k in drop: continue
        lower = any(v in LO or int(M[v]) in LO for v in f); f = [to.get(v, v) for v in f]; f = [v for i, v in enumerate(f) if v != f[i - 1]]
        if len(f) < 3 or len(set(f)) < 3: continue
        if lower: f = [y for a, b in zip(f, f[1:] + f[:1]) for y in ([a, miss[a, b]] if (a, b) in miss else [a])]
        N.append(f)
    us = sorted({v for f in N for v in f}); ix = {v: i for i, v in enumerate(us)}; me = bpy.data.meshes.new('Skin_cage'); me.from_pydata(X[us].tolist(), [], [[ix[v] for v in f] for f in N]); at = me.attributes.new('cid', 'INT', 'POINT'); at.data.foreach_set('value', us); [me.materials.append(s) for s in o.data.materials]
    for p in me.polygons: p.use_smooth = True
    e = defaultdict(int)
    for f in N:
        for a, b in zip(f, f[1:] + f[:1]): e[min(a, b), max(a, b)] += 1
    print('face: edges with more than two faces', sum(v > 2 for v in e.values())); o.data = me; o['seam'] = [first[k] for k in sorted(first)]
def simplify(o, target, dens, free=()):
    """target: triangles of the whole part. dens(point): 0 to 1, how much detail stays."""
    X0, F0, EZ, M = data(); me = o.data; cid = np.empty(len(me.vertices), int); me.attributes['cid'].data.foreach_get('value', cid); co = {int(c): np.array(v.co) for c, v in zip(cid, me.vertices)}; have = {}
    for p in me.polygons: f = [int(cid[i]) for i in p.vertices]; have[frozenset(f)] = f
    for s, f in list(have.items()):                        # what one side keeps, the other keeps too
        g = [int(M[i]) for i in f][::-1]
        if frozenset(g) not in have:
            have[frozenset(g)] = g
            for i in g: co.setdefault(i, X0[i] if i not in [int(M[k]) for k in co] else co[int(M[i])] * [-1, 1, 1])
    mid = {i for i in co if M[i] == i}; T = []
    for f in have.values():
        if np.mean([X0[i][0] for i in f]) < 0: continue
        q = f; P_ = [co[i] for i in q]
        while len(q) > 4: k = min(range(len(q)), key=lambda i: np.linalg.norm(co[q[i - 1]] - co[q[(i + 1) % len(q)]])); T.append((q[k - 1], q[k], q[(k + 1) % len(q)])); q = q[:k] + q[k + 1:]
        if len(q) == 4:
            a, b, c, d = q; l = np.linalg.norm(co[a] - co[c]) <= np.linalg.norm(co[b] - co[d]); T += [(a, b, c), (a, c, d)] if l else [(a, b, d), (b, c, d)]
        else: T.append(tuple(q))
    vf = defaultdict(set); Q = defaultdict(lambda: np.zeros((4, 4))); nrm = lambda a, b, c: crs((b - a).tolist(), (c - a).tolist()); E = defaultdict(int)
    for k, t in enumerate(T):
        n = nrm(*(co[i] for i in t)); A = np.linalg.norm(n) + 1e-12; n = n / A; pl = np.r_[n, -n @ co[t[0]]]; w = A * .5
        for i in t: vf[i].add(k); Q[i] += np.outer(pl, pl) * w
        for a, b in zip(t, t[1:] + t[:1]): E[min(a, b), max(a, b)] += 1
    border = set()
    for (a, b), c in E.items():
        if c == 1 and not (a in mid and b in mid):
            border |= {a, b}; k = next(iter(vf[a] & vf[b])); n = nrm(*(co[i] for i in T[k])); d = np.cross(co[b] - co[a], n); d /= np.linalg.norm(d) + 1e-12; pl = np.r_[d, -d @ co[a]]; w = np.sum((co[b] - co[a]) ** 2) * 4
            for i in (a, b): Q[i] += np.outer(pl, pl) * w
    T = list(T); alive = [True] * len(T); lock = set(o['seam']) | set(RIM_U[::2]) | set(RIM_N) | {PIT[0]} | {R1[k] for k in KEEP} | {R3[k] for k in KEEP if k not in (6, 20)} | {R2[k] for k in KEEP if k < 4 or k > 22}; W_ = {i: .15 + 2.2 * dens(co[i]) ** 2 for i in co}
    def nb(v): return {i for k in vf[v] for i in T[k]} - {v}
    def ok(u, v, hard=False):
        if u in lock and not hard: return None
        if u in mid and v not in mid: return None
        if u in border and (v not in border or len(vf[u] & vf[v]) != 1): return None
        c = nb(u) & nb(v); sh = vf[u] & vf[v]
        if len(c) != len(sh): return None
        bad = 0
        for k in vf[u] - sh:
            t = T[k]; p = [co[i] for i in t]; q = [co[v] if i == u else co[i] for i in t]; a, b = nrm(*p), nrm(*q); lb = np.linalg.norm(b)
            if lb < 1e-9 or a @ b < .35 * np.linalg.norm(a) * lb: return None
            L = sum(np.sum((q[i] - q[i - 1]) ** 2) for i in range(3)); s = 2 * math.sqrt(3) * lb / 1.0 / L / 1.0; bad += max(0, .42 - s) ** 2
        h = np.r_[co[v], 1]; d = np.linalg.norm(co[u] - co[v]); return max(0., float(h @ (Q[u] + Q[v]) @ h)) * (W_[u] + W_[v]) + 1.5e-10 * bad * (W_[u] + W_[v]) * 3 + 6e-9 * d * d * (W_[u] + W_[v])
    def merge(u, v):
        for k in list(vf[u]):
            if v in T[k]:
                alive[k] = False
                for i in T[k]: vf[i].discard(k)
            else: T[k] = tuple(v if i == u else i for i in T[k]); vf[v].add(k)
        Q[v] += Q[u]; vf.pop(u, None); border.discard(u)
    for ring, keep in ((R1, KEEP), (R3, KEEP)):             # first the loops themselves: points between the kept ones slide along the loop
        kept = [ring[k] for k in keep]
        for k in range(28):
            if ring[k] in kept: continue
            for s in (1, -1, 2, -2, 3, -3):
                v = ring[(k + s) % 28]
                if v in vf and v in nb(ring[k]) and (v in kept or abs(s) == 1): merge(ring[k], v); break
    want = target / 2; heap = []; stamp = defaultdict(int)
    def push(u):
        for v in nb(u):
            for a, b in ((u, v), (v, u)):
                c = ok(a, b)
                if c is not None: heapq.heappush(heap, (c, a, b, stamp[a], stamp[b]))
    for u in list(vf): push(u)
    n = sum(alive)
    while n > want and heap:
        c, u, v, a, b = heapq.heappop(heap)
        if u not in vf or v not in vf or stamp[u] != a or stamp[v] != b or v not in nb(u): continue
        c2 = ok(u, v)
        if c2 is None: continue
        if c2 > c * 1.02 + 1e-18: heapq.heappush(heap, (c2, u, v, a, b)); continue
        b_ = len(vf[u] & vf[v]); merge(u, v); stamp[v] += 1; n -= b_; push(v)
    s_ = o['seam'][-1]; c_ = min((v for v in nb(s_) if v not in o['seam'] and len(nb(s_) & nb(v)) == 2), key=lambda v: np.linalg.norm(co[v] - co[s_])); print('mouth corner: seam ends on', c_, 'mm away', round(1000 * float(np.linalg.norm(co[c_] - co[s_])), 1))
    co[c_] = co[s_] * .45 + co[c_] * .55; co[int(M[c_])] = co[c_] * [-1, 1, 1]; merge(s_, c_); o['seam'] = [int(i) for i in o['seam'][:-1]] + [int(c_)]      # its own last point made a pocket under the corner, a dark speck in the light
    n = sum(alive); T = [list(t) for t, a in zip(T, alive) if a]
    loop = {frozenset((r[KEEP[i]], r[KEEP[(i + 1) % len(KEEP)]])) for r in (R1, R3) for i in range(len(KEEP))} | {frozenset(x) for x in zip(o['seam'][:-1], o['seam'][1:])}; flips = 0
    for _ in range(6):                                     # turn edges that make slivers or stand across the surface
        E = defaultdict(list); [E[frozenset((a, b))].append(k) for k, t in enumerate(T) for a, b in zip(t, t[1:] + t[:1])]; done = set(); c0 = flips
        for e, ks in E.items():
            if len(ks) != 2 or e in loop or set(ks) & done: continue
            a, b = e; k, l = ks; c = next(i for i in T[k] if i not in e); d = next(i for i in T[l] if i not in e)
            if frozenset((c, d)) in E: continue
            i = T[k].index(c); p, q = T[k][(i + 1) % 3], T[k][(i + 2) % 3]; old = [nrm(co[c], co[p], co[q]), nrm(co[d], co[q], co[p])]; new = [nrm(co[c], co[p], co[d]), nrm(co[d], co[q], co[c])]; u = lambda x: x / (np.linalg.norm(x) + 1e-15); qual = lambda x, y, z: np.linalg.norm(nrm(co[x], co[y], co[z])) / (sum(np.sum((co[i_] - co[j_]) ** 2) for i_, j_ in ((x, y), (y, z), (z, x))) + 1e-15); go = min(qual(c, p, d), qual(d, q, c)); was = min(qual(c, p, q), qual(d, q, p))
            if go > was * 1.25 and u(new[0]) @ u(new[1]) > min(.90, u(old[0]) @ u(old[1])) and u(new[0]) @ u(old[0]) > .8 and u(new[1]) @ u(old[1]) > .8: T[k], T[l] = [c, p, d], [d, q, c]; done |= {k, l}; flips += 1
        if flips == c0: break
    al = T + [[int(M[i]) for i in t][::-1] for t in T]; us = sorted({i for t in al for i in t}); ix = {v: i for i, v in enumerate(us)}
    new = bpy.data.meshes.new('Skin_low'); new.from_pydata([co[i].tolist() for i in us], [], [[ix[i] for i in t] for t in al]); at = new.attributes.new('cid', 'INT', 'POINT'); at.data.foreach_set('value', us); [new.materials.append(s) for s in me.materials]
    for p in new.polygons: p.use_smooth = True
    new.materials.append(bpy.data.materials['pupil']); pit = set(PIT) | {int(M[i]) for i in PIT}
    for p, t in zip(new.polygons, al): p.material_index = (len(new.materials) - 1) * bool(pit & set(t))      # its bottom is dark
    o.data = new; print('face: dark nostril faces', sum(bool(pit & set(t)) for t in al)); print('face: triangles', len(al), 'edges turned', flips, 'loop edges kept', len(loop & {frozenset((a, b)) for t in T for a, b in zip(t, t[1:] + t[:1])}), 'of', len(loop))
def eyes(o, O):
    X0, F0, EZ, M = data(); d = np.load(P / 'work/skin_cage.npz'); IC, FY = d['iris'], float(d['front']); me = o.data; cid = np.empty(len(me.vertices), int); me.attributes['cid'].data.foreach_get('value', cid); where = {int(c): i for i, c in enumerate(cid)}; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); r = .0135
    for s, k in (('L', 1), ('R', -1)):
        bm.verts.ensure_lookup_table()
        ring = [R1[i] for i in KEEP] if k > 0 else [int(M[R1[i]]) for i in KEEP]; A = [bm.verts[where[i]] for i in ring]; p = np.array([v.co for v in A]) * [k, 1, 1]; n = len(p); c = np.array([p[:, 0].min() + p[:, 0].max(), 0, p[:, 2].min() + p[:, 2].max()]) / 2; hw = (p[:, 0].max() - p[:, 0].min()) / 2; u = np.clip((p[:, 0] - c[0]) / hw, -1, 1); up = p[:, 2] > np.interp(p[:, 0], [p[:, 0].min(), p[:, 0].max()], [p[p[:, 0].argmin(), 2], p[p[:, 0].argmax(), 2]])
        ball = lambda x, z: FY + r - np.sqrt(np.maximum(r * r - (x - IC[0]) ** 2 - (z - IC[2]) ** 2, 0)); th = np.where(up, .0009, .0006) * np.sqrt(np.clip(1 - u ** 2, .0, 1)) + .00012; B = p.copy(); B[:, 2] += np.where(up, -1, 1) * th; B[:, 0] += -np.sign(u) * .0004 * np.abs(u) ** 6; B[:, 1] = np.clip(ball(B[:, 0], B[:, 2]), p[:, 1] + .0005, p[:, 1] + .0024)
        Bv = [bm.verts.new(Vector(q * [k, 1, 1])) for q in B]; mi = 0
        for i in range(n):
            j = (i + 1) % n; e = bm.edges.get((A[i], A[j])); f = e.link_faces[0]; l = next(x for x in f.loops if x.edge == e); a, b = l.vert, l.link_loop_next.vert; a2, b2 = (Bv[i], Bv[j]) if a is A[i] else (Bv[j], Bv[i])
            for t in ((b, a, a2), (b, a2, b2)): g = bm.faces.new(t); g.smooth = True; g.material_index = mi
            e.smooth = not up[i] and not up[j]              # a crisp edge on the upper lid only
        a_ = np.arctan2(B[:, 2] - IC[2], B[:, 0] - IC[0]); Rg = []      # rings of the eye: pupil, iris (cut by the lids), margin
        for rad in (.0023, .0058):
            q = np.c_[IC[0] + rad * np.cos(a_), np.zeros(n), IC[2] + rad * np.sin(a_)]; f = np.minimum(1, .93 * np.hypot(B[:, 0] - IC[0], B[:, 2] - IC[2]) / rad); q[:, 0] = IC[0] + (q[:, 0] - IC[0]) * f; q[:, 2] = IC[2] + (q[:, 2] - IC[2]) * f; q[:, 1] = ball(q[:, 0], q[:, 2]) - (.0004 if rad < .003 else .0002); Rg.append(q)
        v = np.vstack([[IC[0], FY - .0005, IC[2]], Rg[0], Rg[1], B]) * [k, 1, 1]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + b * n + i, 1 + (b + 1) * n + i, 1 + (b + 1) * n + (i + 1) % n, 1 + b * n + (i + 1) % n) for b in (0, 1) for i in range(n)]
        e_ = O[f'Eye.{s}']; m2 = bpy.data.meshes.new(e_.name + '_low'); m2.from_pydata(v.tolist(), [], f); [m2.materials.append(bpy.data.materials[x]) for x in ('eye', 'iris', 'pupil')]; m2.update()
        if np.mean([q.normal.y for q in m2.polygons]) > 0: m2.flip_normals()
        for i, q in enumerate(m2.polygons): q.material_index = 2 if i < n else 1 if i < 2 * n else 0; q.use_smooth = True
        e_.data = m2; print('eye', s, 'opening mm', (1000 * np.ptp(p, 0)).round(1), 'iris from the inner corner', round(1000 * (IC[0] - p[:, 0].min()), 1), 'to the outer', round(1000 * (p[:, 0].max() - IC[0]), 1), 'lid over the iris', round(1000 * (IC[2] + .0058 - p[:, 2].max()), 1), 'points', n)
    seam = {where[i] for q in o['seam'] for i in (int(q), int(M[q]))}
    for e in bm.edges:
        if e.verts[0].index in seam and e.verts[1].index in seam: e.smooth = False
    dark = [m_ is not None and m_.name == 'pupil' for m_ in me.materials]
    for e in bm.edges:
        if len(e.link_faces) == 2 and dark[e.link_faces[0].material_index] != dark[e.link_faces[1].material_index]: e.smooth = False      # the rim of a nostril: no light runs round it
    bm.to_mesh(me); bm.free()
