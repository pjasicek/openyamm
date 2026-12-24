"""The head's game mesh from the base mesh's own loops (used by low.py): lids, inner edge of the open lips and nostrils stay loops.
cage(o, hide): puts the sculpted base mesh ('cid' = its vertex numbers) into the object, without eye sockets and mouth bag and without what `hide(points)` covers.
simplify(o, n): thins it by half edge collapses on one side and mirrors the result; the loops of lids, crease, seam and lip border are locked, so they stay.
eyes(skin, O): the lid margin gets its thickness (tapering to the corners), and each eye is a patch that ends on that margin: no gap can open there.
mouth(skin, O): lip return, dark bag and the teeth behind the open lips.
All numbers are vertices of his left side in work/skin_cage.npz (head.py); the other side is found by mirroring."""
import bpy, bmesh, heapq, json, math
from pathlib import Path
import numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1] if '__file__' in globals() else None
ID = json.loads((P / 'scripts/face_ids.json').read_text()); D0 = np.load(P / 'work/skin_cage.npz'); BASE = {int(b): i for i, b in enumerate(D0['ids'])}; W_ = {k: [BASE[i] for i in v] for k, v in ID.items()}
R1, R2, R3, RIM_N, PIT, EQ, HALF, Q_, WING = (W_[k] for k in ('R1', 'R2', 'R3', 'RIM_N', 'PIT', 'eq', 'half', 'q', 'wing'))      # lid margin, its second ring, crease, nostril, ring inside the lids, inner edge of both lips, wing of the nose
KEEP = [0, 1, 2, 3, 6, 10, 11, 12, 13, 14, 15, 16, 18, 20, 23, 24, 25, 26, 27]; KM = [0, 2, 4, 6, 8, 10, 12, 14, 16, 17, 18, 19]      # points of the loops that stay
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
def cage(o, hide):
    X, F, EZ, M = data(); m = lambda L: [int(M[i]) for i in L]; drop = inside(F, R1, EQ) | inside(F, m(R1), m(EQ)); drop |= inside(F, HALF + m(HALF[1:-1])[::-1], Q_ + m(Q_)); print('face: cavity faces out', len(drop), 'of', len(F))
    for v in PIT: X[v] += [0, -.0005, .0020]; X[M[v]] = X[v] * [-1, 1, 1]      # a real, shallow dent
    h = hide(X); h = h & h[M]; N = [f for k, f in enumerate(F) if k not in drop and not all(h[i] for i in f)]
    us = sorted({v for f in N for v in f}); ix = {v: i for i, v in enumerate(us)}; me = bpy.data.meshes.new('Skin_cage'); me.from_pydata(X[us].tolist(), [], [[ix[v] for v in f] for f in N]); at = me.attributes.new('cid', 'INT', 'POINT'); at.data.foreach_set('value', us); [me.materials.append(s) for s in o.data.materials]
    for p in me.polygons: p.use_smooth = True
    e = defaultdict(int)
    for f in N:
        for a, b in zip(f, f[1:] + f[:1]): e[min(a, b), max(a, b)] += 1
    print('face: edges with more than two faces', sum(v > 2 for v in e.values())); o.data = me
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
    T = list(T); alive = [True] * len(T); lock = {HALF[k] for k in KM} | set(RIM_N) | {PIT[0]} | {R1[k] for k in KEEP} | {R3[k] for k in KEEP if k not in (6, 20)} | {R2[k] for k in KEEP if k < 4 or k > 22}; W_ = {i: .15 + 2.2 * dens(co[i]) ** 2 for i in co}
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
    kept = [HALF[k] for k in KM]
    for k in range(len(HALF)):                             # the same for the inner edge of the lips
        if HALF[k] in kept: continue
        for s in (1, -1):
            v = HALF[k + s] if 0 <= k + s < len(HALF) else None
            if v in vf and v in nb(HALF[k]): merge(HALF[k], v); break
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
    n = sum(alive); T = [list(t) for t, a in zip(T, alive) if a]
    loop = {frozenset((r[KEEP[i]], r[KEEP[(i + 1) % len(KEEP)]])) for r in (R1, R3) for i in range(len(KEEP))} | {frozenset((HALF[a], HALF[b])) for a, b in zip(KM[:-1], KM[1:])}; flips = 0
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
    new.materials.append(bpy.data.materials['mouth']); pit = set(PIT) | {int(M[i]) for i in PIT}
    for p, t in zip(new.polygons, al): p.material_index = (len(new.materials) - 1) * bool(pit & set(t))      # its bottom is dark
    o.data = new; print('face: dark nostril faces', sum(bool(pit & set(t)) for t in al)); print('face: triangles', len(al), 'edges turned', flips, 'loop edges kept', len(loop & {frozenset((a, b)) for t in T for a, b in zip(t, t[1:] + t[:1])}), 'of', len(loop))
def eyes(o, O):
    X0, F0, EZ, M = data(); d = np.load(P / 'work/skin_cage.npz'); IC, FY = d['iris'], float(d['front']); me = o.data; cid = np.empty(len(me.vertices), int); me.attributes['cid'].data.foreach_get('value', cid); where = {int(c): i for i, c in enumerate(cid)}; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); r = float(d['er'])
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
        for rad in (.0026, .0066):
            q = np.c_[IC[0] + rad * np.cos(a_), np.zeros(n), IC[2] + rad * np.sin(a_)]; f = np.minimum(1, .93 * np.hypot(B[:, 0] - IC[0], B[:, 2] - IC[2]) / rad); q[:, 0] = IC[0] + (q[:, 0] - IC[0]) * f; q[:, 2] = IC[2] + (q[:, 2] - IC[2]) * f; q[:, 1] = ball(q[:, 0], q[:, 2]) - (.0004 if rad < .003 else .0002); Rg.append(q)
        v = np.vstack([[IC[0], FY - .0005, IC[2]], Rg[0], Rg[1], B]) * [k, 1, 1]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + b * n + i, 1 + (b + 1) * n + i, 1 + (b + 1) * n + (i + 1) % n, 1 + b * n + (i + 1) % n) for b in (0, 1) for i in range(n)]
        e_ = O[f'Eye.{s}']; m2 = bpy.data.meshes.new(e_.name + '_low'); m2.from_pydata(v.tolist(), [], f); [m2.materials.append(bpy.data.materials[x]) for x in ('eye', 'iris', 'pupil')]; m2.update()
        if np.mean([q.normal.y for q in m2.polygons]) > 0: m2.flip_normals()
        for i, q in enumerate(m2.polygons): q.material_index = 2 if i < n else 1 if i < 2 * n else 0; q.use_smooth = True
        e_.data = m2; print('eye', s, 'opening mm', (1000 * np.ptp(p, 0)).round(1), 'iris from the inner corner', round(1000 * (IC[0] - p[:, 0].min()), 1), 'to the outer', round(1000 * (p[:, 0].max() - IC[0]), 1), 'lid over the iris', round(1000 * (IC[2] + .0066 - p[:, 2].max()), 1), 'points', n)
    dark = [m_ is not None and m_.name == 'mouth' for m_ in me.materials]
    for e in bm.edges:
        if len(e.link_faces) == 2 and dark[e.link_faces[0].material_index] != dark[e.link_faces[1].material_index]: e.smooth = False      # the rim of a nostril: no light runs round it
    bm.to_mesh(me); bm.free()
def mouth(o, O):
    """Behind the open lips: the lip turns in (skin), then a dark bag. Teeth: two arches with a sawn edge, two long fangs above, two short ones below."""
    X0, F0, EZ, M = data(); me = o.data; cid = np.empty(len(me.vertices), int); me.attributes['cid'].data.foreach_get('value', cid); where = {int(c): i for i, c in enumerate(cid)}; half = [HALF[k] for k in KM]; ring = half + [int(M[i]) for i in half[1:-1]][::-1]; p = np.array([me.vertices[where[i]].co for i in ring]); n = len(p); c = p.mean(0); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); A = [bm.verts[where[i]] for i in ring]
    q1 = p + (p - c) * [0, 0, .10] + [0, .0042, 0]; B = [bm.verts.new(Vector(x)) for x in q1]; o['mouth_ring'] = [int(i) for i in ring]
    for i in range(n):
        j = (i + 1) % n; e = bm.edges.get((A[i], A[j])); f = e.link_faces[0]; l = next(x for x in f.loops if x.edge == e); a, b = l.vert, l.link_loop_next.vert; a2, b2 = (B[i], B[j]) if a is A[i] else (B[j], B[i])
        for t in ((b, a, a2), (b, a2, b2)): g = bm.faces.new(t); g.smooth = True; g.material_index = 0
    bm.to_mesh(me); bm.free(); q1 = q1 + [0, -.0004, 0]; q2 = (q1 - c) * [.98, 0, 1.7] + c + np.c_[0 * p[:, 0], (p[:, 1] - c[1]) * .7 + .016, 0 * p[:, 0]]; q3 = (q1 - c) * [.62, 0, 1.2] + c + [0, .034, 0]; v = np.vstack([q1, q2, q3, [q3.mean(0) + [0, .003, 0]]]); f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    m2 = bpy.data.meshes.new('Cavity_low'); m2.from_pydata(v.tolist(), [], f); m2.materials.append(bpy.data.materials['mouth']); m2.update(); ce = v.mean(0)
    if sum((np.array(q.center) - ce) @ np.array(q.normal) for q in m2.polygons) > 0: m2.flip_normals()
    O['Cavity'].data = m2; [setattr(q, 'use_smooth', True) for q in m2.polygons]
    arch = lambda x, off: -.1545 + off + 30. * x ** 2 + 2.0e4 * x ** 4; V_, T_ = [], []
    def strip(xs, zr, ze, off):                            # front and underside of an arch
        b = len(V_)
        for x, z in zip(xs, ze): y = arch(x, off); V_.extend([(x, y, EZ + zr), (x, y + .0006, EZ + z), (x * .93, y + .0042, EZ + z + (.0006 if zr > z else -.0006))])
        for i in range(len(xs) - 1):
            a, c_ = b + 3 * i, b + 3 * i + 3
            for r in (0, 1): q = (a + r, c_ + r, c_ + r + 1, a + r + 1); pq = [np.array(V_[i_]) for i_ in q]; nn = np.cross(pq[1] - pq[0], pq[3] - pq[0]); T_.append(q if (nn[1] < 0 if r == 0 else nn[2] * (ze[0] - zr) > 0) else q[::-1])
    def fang(x, w, z0, z1, off, lean):
        b = len(V_); y = arch(x, off) - .0004; tx = np.array([1, (arch(x + .001, off) - arch(x - .001, off)) / .002, 0]); tx /= np.linalg.norm(tx); ny = np.array([tx[1], -tx[0], 0]); u = 1 if z1 > z0 else -1
        for g, s_ in ((0, 1.), (.55, .72)): c_ = np.array([x, y, EZ + z0 + (z1 - z0) * g]) + ny * lean * g; V_.extend([c_ + tx * w * s_, c_ + ny * w * s_ * .8, c_ - tx * w * s_, c_ - ny * w * s_ * .8])
        V_.append(np.array([x, y, EZ + z1]) + ny * (lean - .0008))
        for i in range(4): j = (i + 1) % 4; q = [(b + i, b + j, b + 4 + j, b + 4 + i), (b + 4 + i, b + 4 + j, b + 8)]; T_.extend(q if u > 0 else [x_[::-1] for x_ in q])
    xs = np.array([-.0225, -.0182, -.0140, -.0078, 0, .0078, .0140, .0182, .0225]); strip(xs, -.0680, np.array([-.0770, -.0766, -.0770, -.0775, -.0776, -.0775, -.0770, -.0766, -.0770]), .0060); [fang(k * .0163, .0036, -.0700, -.0816, .0036, .0010) for k in (1, -1)]
    xs = np.array([-.0205, -.0130, -.0065, 0, .0065, .0130, .0205]); strip(xs, -.0960, np.array([-.0834, -.0834, -.0832, -.0834, -.0832, -.0834, -.0834]), .0075); [fang(k * .0132, .0025, -.0930, -.0815, .0072, .0004) for k in (1, -1)]
    m3 = bpy.data.meshes.new('Teeth_low'); m3.from_pydata([tuple(map(float, x)) for x in V_], [], T_); m3.materials.append(bpy.data.materials['tooth']); m3.update(); O['Teeth'].data = m3; print('mouth: ring', n, 'teeth tris', sum(len(x) - 2 for x in T_), 'teeth normals to the front', sum(q.normal.y < 0 for q in m3.polygons), 'of', len(m3.polygons))
