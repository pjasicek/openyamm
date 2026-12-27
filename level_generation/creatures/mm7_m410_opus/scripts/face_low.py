"""The head's game mesh from the base mesh's own loops (used by low.py). A blind thinning tore the lids, the closing line of the mouth and the nostrils.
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
P = Path(__file__).resolve().parents[1] if '__file__' in globals() else None
R1 = [11466, 11467, 11468, 11469, 11470, 11471, 11472, 11473, 11474, 11742, 11475, 11476, 11477, 11478, 11479, 11480, 11481, 11743, 11482, 11489, 11488, 11487, 11486, 11490, 11485, 11484, 11483, 11465]      # front edge of the lids
R2 = [6788, 6792, 6795, 6798, 6801, 6804, 6807, 6810, 6813, 11691, 6816, 6819, 6822, 6823, 6826, 6829, 6832, 11696, 6835, 6858, 6855, 6852, 6849, 6885, 6846, 6843, 6840, 6789]
R3 = [6873, 6875, 6876, 6866, 6867, 6868, 6869, 6870, 6871, 11698, 6872, 6859, 6860, 6861, 6862, 6863, 6864, 11697, 6865, 6883, 6882, 6881, 6880, 6887, 6879, 6878, 6877, 6874]      # the upper lid's crease
KEEP = [0, 1, 2, 3, 6, 10, 11, 12, 13, 14, 15, 16, 18, 20, 23, 24, 25, 26, 27]
UP = {468: 0, 7224: 1, 7221: 2, 7218: 3, 7213: 4, 11955: 4, 7209: 5, 7177: 6, 7176: 6, 7190: 7, 10401: 7, 7188: 7, 7189: 7, 10374: 7, 7203: 7}; LO = {494: 0, 7243: 2, 7237: 4, 7231: 5, 7198: 6}      # both lips' inner edges -> points of the seam
SEAM = np.array([[0, 0], [2.8, 0], [6.0, 0], [9.0, 0], [12.4, 0], [16.6, 0], [20.0, 0], [23.2, 0]]) * .001      # x of the seam's points; data() reads their heights from the lips
LIP_F = np.array([[0, -161.7, -61.2], [5.6, -161.0, -61.0], [12, -158.8, -61.3], [18.5, -154.9, -62.0], [24.3, -149.7, -62.9], [29, -144.9, -63.6]]) * .001; LIP_B = np.array([[0, -160.6, -56.5], [4.5, -159.8, -56.5], [10.7, -157.0, -57.5], [17.8, -153.0, -59.7], [24.5, -148.4, -61.7], [29, -144.4, -63.1]]) * .001      # upper lip of the game mesh: x, y, height from the eyes
RIM_N, PIT = [7091, 7125, 7106, 7157, 7113, 7092], [7158, 7155, 7148, 7156, 7153, 7146, 7147, 7152, 7145, 7142, 7149, 7112, 7111]            # nostril: its rim and the bottom of the dent
RIM_U = [466, 7222, 7219, 7216, 7211, 11953]            # some points of the lips' border
def data():
    d = np.load(P / 'work/skin_cage.npz'); X = d['X'].copy(); F = [[int(i) for i in f if i >= 0] for f in d['F']]; EZ = float(d['EZ']); U_ = sorted({i for q in F for i in q}); kd = KDTree(len(U_)); B_ = d['B']; [kd.insert(B_[i], i) for i in U_]; kd.balance(); M = np.arange(len(X))
    for i in U_: M[i] = kd.find(B_[i] * [-1, 1, 1])[1]
    assert (M[M] == np.arange(len(X))).all(), 'not symmetric'
    global SEAM
    if not SEAM[:, 1].any(): SEAM[:, 0] *= (X[7188][0] - .0004) / .0232      # as wide as this mouth
    if not SEAM[:, 1].any(): SEAM = np.array([[x_, float(np.interp(x_, *zip(*sorted((X[i][0], (X[i][2] - EZ)) for i in UP if i not in (7189, 10374, 7203))))) - .0006] for x_ in SEAM[:, 0]])      # both lips meet just under the upper one's edge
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
    X, F, EZ, M = data(); m = lambda L: [int(M[i]) for i in L]; drop = inside(F, R1, [6786, 6791, 6794, 6797, 6800, 6803, 6806, 6809, 6812, 11692, 6815, 6818, 6821, 6824, 6827, 6830, 6833, 11694, 6836, 6857, 6854, 6851, 6848, 6884, 6845, 6842, 6839, 6787]); drop |= inside(F, m(R1), m([6786, 6791, 6794, 6797, 6800, 6803, 6806, 6809, 6812, 11692, 6815, 6818, 6821, 6824, 6827, 6830, 6833, 11694, 6836, 6857, 6854, 6851, 6848, 6884, 6845, 6842, 6839, 6787]))
    half = [468, 7224, 7221, 7218, 7213, 11955, 7209, 7177, 7176, 7190, 10401, 7188, 7189, 10374, 7203, 7198, 7231, 7237, 7243, 494]; q = [509, 7257, 7256, 7255, 7254, 11963, 7253, 7246, 7247, 7248, 10402, 7249, 7250, 10373, 7252, 7251, 7258, 7259, 7260, 513]; drop |= inside(F, half + m(half[1:-1])[::-1], q + m(q)); print('face: cavity faces out', len(drop), 'of', len(F))
    # both lips on the seam
    upx = np.array([X[i] for i in (468, 7224, 7221, 7218, 7213, 11955, 7209, 7177, 7176, 10401)]); to = {}; first = {}
    for S_, side in ((UP, 0), (LO, 0)):
        for v, k in S_.items(): first.setdefault(k, v); to[v] = first[k]; to[int(M[v])] = int(M[first[k]])
    for k, v in first.items(): X[v] = [SEAM[k, 0], np.interp(SEAM[k, 0], upx[:, 0], upx[:, 1]) + .0007 * (k < 6), EZ + SEAM[k, 1]]; X[M[v]] = X[v] * [-1, 1, 1]
    for v in PIT: X[v] += [0, -.0005, .0022 if v not in (7142, 7149, 7112, 7111, 7145) else .0008]; X[M[v]] = X[v] * [-1, 1, 1]      # a real, shallow dent
    wing = X[7056].copy()
    for v in sorted({i for q in F for i in q}):                                  # the edge of the nostril wing stood 2.4 mm over the rim: from the front one saw a lit shard under it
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
    new.materials.append(bpy.data.materials['dark']); pit = set(PIT) | {int(M[i]) for i in PIT}
    for p, t in zip(new.polygons, al): p.material_index = (len(new.materials) - 1) * bool(pit & set(t))      # its bottom is dark
    o.data = new; print('face: dark nostril faces', sum(bool(pit & set(t)) for t in al)); print('face: triangles', len(al), 'edges turned', flips, 'loop edges kept', len(loop & {frozenset((a, b)) for t in T for a, b in zip(t, t[1:] + t[:1])}), 'of', len(loop))
def lips(o, EZ):
    """The upper lip has rows of points only 2 to 3 mm apart: a point that stands 1 mm out of its row reads as a tooth in a slanting light. They all go onto one smooth profile: closing line, fullest line, border."""
    f = lambda T: (lambda x, k: np.interp(np.abs(x), T[:, 0], T[:, k]))
    F_ = f(LIP_F); B_ = f(LIP_B); me = o.data; v = np.array([p.co[:] for p in me.vertices]); x = np.abs(v[:, 0]); z = v[:, 2] - EZ; y0 = v[:, 1].copy(); sx, sz = SEAM[:, 0], SEAM[:, 1]
    seam = np.array([(x < sx[-1] + .001) & (np.hypot(x - a, z - c) < .0009) for a, c in zip(sx, sz)]).any(0); i = np.nonzero(seam)[0]; i = i[np.argsort(x[i])]; ys = np.interp(x, x[i], v[i, 1]); zs = np.interp(x, x[i], z[i])
    front = v[:, 1] < -.13; m = front & ~seam & (x < .030) & (z > zs + .0004) & (z < B_(x, 2) + .0012); zf, zb = F_(x, 2), B_(x, 2); u = np.clip((z - zs) / np.maximum(zf - zs, 1e-4), 0, 1); t = np.clip((z - zf) / np.maximum(zb - zf, 1e-4), 0, 1); y = np.where(z < zf, ys + (F_(x, 1) - ys) * u, F_(x, 1) + (B_(x, 1) - F_(x, 1)) * t); w = np.clip((.0300 - x) / .004, 0, 1)
    v[m, 1] = (y0 * (1 - w) + y * w)[m]; nb = defaultdict(set); [nb[a].add(c) or nb[c].add(a) for a, c in (e.vertices for e in me.edges)]; co = np.nonzero(front & ~seam & (np.hypot(x - .0265, z - zs) < .0075) & (x > .0225))[0]
    for _ in range(6): n_ = {k: v[k] * .6 + .4 * np.mean([v[j] for j in nb[k]], 0) for k in co}; [v.__setitem__(k, a) for k, a in n_.items()]
    print('lips: seam points', int(seam.sum()), 'on the profile', int(m.sum()), 'moved by mm at most', round(1000 * float(np.abs(v[m, 1] - y0[m]).max()), 2), 'round the corners', len(co)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.update()
def eyes(o, O):
    X0, F0, EZ, M = data(); d = np.load(P / 'work/skin_cage.npz'); IC, FY = d['iris'], float(d['front']); me = o.data; cid = np.empty(len(me.vertices), int); me.attributes['cid'].data.foreach_get('value', cid); where = {int(c): i for i, c in enumerate(cid)}; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); r = .0140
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
        e_ = O[f'Eye.{s}']; m2 = bpy.data.meshes.new(e_.name + '_low'); m2.from_pydata(v.tolist(), [], f); [m2.materials.append(bpy.data.materials[x]) for x in ('eye', 'iris', 'dark')]; m2.update()
        if np.mean([q.normal.y for q in m2.polygons]) > 0: m2.flip_normals()
        for i, q in enumerate(m2.polygons): q.material_index = 2 if i < n else 1 if i < 2 * n else 0; q.use_smooth = True
        e_.data = m2; print('eye', s, 'opening mm', (1000 * np.ptp(p, 0)).round(1), 'iris from the inner corner', round(1000 * (IC[0] - p[:, 0].min()), 1), 'to the outer', round(1000 * (p[:, 0].max() - IC[0]), 1), 'lid over the iris', round(1000 * (IC[2] + .0058 - p[:, 2].max()), 1), 'points', n)
    seam = {where[i] for q in o['seam'] for i in (int(q), int(M[q]))}
    for e in bm.edges:
        if e.verts[0].index in seam and e.verts[1].index in seam: e.smooth = False
    dark = [m_ is not None and m_.name == 'dark' for m_ in me.materials]
    for e in bm.edges:
        if len(e.link_faces) == 2 and dark[e.link_faces[0].material_index] != dark[e.link_faces[1].material_index]: e.smooth = False      # the rim of a nostril: no light runs round it
    bm.to_mesh(me); bm.free()
