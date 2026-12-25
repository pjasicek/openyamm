"""Step 2a: the game mesh. Grids (skirt, belt, front cloth, collar, cuffs) are thinned by their own rows and columns, the face by its loops (face_low.py), the trunk with both arms from the base mesh's
quads (welded to the head along one line), the rest by quadric collapse. What other parts always hide is removed; every opening one can look into has a lining, because the game draws front faces only.
Writes work/game.blend and work/low.npz."""
exec(open(__file__.replace('low.py', 'helpers.py')).read())
import heapq
from collections import defaultdict
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
O = {}; [O.update(take(f)) for f in ('skin', 'top', 'skirt', 'hair')]
for o in O.values():
    for sl in o.material_slots:
        n = sl.material.name
        if n[-4:-3] == '.' and bpy.data.materials.get(n[:-4]): sl.material = bpy.data.materials[n[:-4]]
TL = np.load(P / 'work/top_lines.npz'); SL_ = np.load(P / 'work/skirt_lines.npz'); EZ = J['eye.L'][0][2]; mat('sole'); mat('iris'); mat('eye'); mat('face'); mat('lining')
def bvh(n): return BVHTree.FromPolygons(coords(O[n]).tolist(), [p.vertices[:] for p in O[n].data.polygons])
HI = {n: bvh(n) for n in ('Hair', 'Top', 'Skin')}; STRANDS = O.pop('HairStrands'); O['Hair'].data = O['HairCap'].data.copy(); O.pop('HairCap')      # the game mesh's hair: a thinned cap and one tube per free strand
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median(), f.normal)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
# ---- grids
def thin(name, ri, ci, open_at=None):
    """Keeps rows ri and columns ci of a grid part; orientation and material from the detailed faces. open_at: no faces between these two neighbouring columns (inner side of a rim)."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; ri, ci = np.asarray(ri), np.asarray(ci); v = coords(o); q = v[:R * S].reshape(R, S, 3)[np.ix_(ri, ci)]; r_, s_ = len(ri), len(ci); F, M = [], []; hp = o.data.polygons; HM = np.empty(len(hp), int); hp.foreach_get('material_index', HM); HN = np.array([p.normal[:] for p in hp]); q_ = q.reshape(-1, 3); nq = (R if cv else R - 1); wc = (S if cu else S - 1); vote = 0
    for r in range(r_ if cv else r_ - 1):
        for s in range(s_ if cu else s_ - 1):
            if open_at is not None and s == open_at: continue
            f = (r * s_ + s, r * s_ + (s + 1) % s_, (r + 1) % r_ * s_ + (s + 1) % s_, (r + 1) % r_ * s_ + s); hr = (ri[(r + 1) % r_] - 1) % nq; hs = min(ci[s], wc - 1); k = hr * wc + hs; F.append(f); M.append(int(HM[min(k, len(HM) - 1)])); vote += np.sign(np.cross(q_[f[2]] - q_[f[0]], q_[f[3]] - q_[f[1]]) @ HN[min(k, len(HM) - 1)])
    V_ = q_.tolist()
    for cap, base in ((c0 and ri[0] == 0, 0), (c1 and ri[-1] == R - 1, r_ - 1)):
        if cap:
            V_.append(q[base].mean(0)); c = len(V_) - 1
            for s in range(s_): a, b = base * s_ + s, base * s_ + (s + 1) % s_; F.append((c, b, a) if base == 0 else (c, a, b)); M.append(int(HM[-1]) if base else int(HM[0]))
    if vote < 0: F = [f[::-1] for f in F]
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(V_, [], F); [me.materials.append(m) for m in o.data.materials]; me.polygons.foreach_set('material_index', M); o.data = me; o['rows'] = [int(x) for x in ri]; o['cols'] = [int(x) for x in ci]; return q
even = lambda n, k: np.unique((np.arange(k) * n / k).round().astype(int))
def pick(v, n, k=.5, closed=True):
    """Columns where the sheet bends most, over the given rows."""
    if closed: d = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).mean(0); t = np.roll(v, -1, 1) - v
    else: t = np.concatenate([np.diff(v, axis=1), (v[:, -1:] - v[:, -2:-1])], 1); d = np.linalg.norm(t, axis=2).mean(0)
    t = t / (np.linalg.norm(t, axis=2)[..., None] + 1e-12); b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0); b[0] = 0 if not closed else b[0]; w = b / b.sum() * k + d / d.sum() * (1 - k); c = np.cumsum(w) - w[0]
    return np.unique([np.argmin(abs(c - q)) for q in np.arange(n) / n]) if closed else np.unique(np.r_[0, [np.argmin(abs(c / c[-1] - q)) for q in np.linspace(0, 1, n)], v.shape[1] - 1])
def raw(name, V_, F, m): o = obj(name, V_, F, m); O[name] = o; return o
sk = coords(O['Skirt']); R, S = O['Skirt']['grid'][:2]; G = sk[:R * S].reshape(R, S, 3); prof = np.linalg.norm(G[70:120, :, :2] - G[70:120, :, :2].mean(1, keepdims=True), axis=2).mean(0); W_ = 61; prof = prof - np.convolve(np.pad(prof, W_ // 2, mode='wrap'), np.ones(W_) / W_, 'valid'); prof = np.convolve(np.pad(prof, 2, mode='wrap'), np.ones(5) / 5, 'valid'); ext = [i for i in range(S) if (prof[i] >= max(prof[(i + k) % S] for k in range(-7, 8))) or (prof[i] <= min(prof[(i + k) % S] for k in range(-7, 8)))]; ci = sorted(ext)
while True:                                                # between crest and trough one column on the flank, none closer than 5
    gaps = [((b - a) % S, a) for a, b in zip(ci, ci[1:] + ci[:1])]; g, a = max(gaps)
    if len(ci) >= 46 or g < 9: break
    ci = sorted(ci + [(a + g // 2) % S])
SK = thin('Skirt', [2, 8, 12, 18, 26, 36, 48, 61, 75, 89, 103, 117, R - 1], np.array(ci)); print('skirt columns', len(ci), 'folds', len(ext))
lr = [10, 11, 12]; q = SK[lr]; C2 = SK.shape[1]; V_ = [x for r in q for x in r] + [q[0].mean(0) + [0, 0, .03]]; c = len(V_) - 1; F = [[i * C2 + a, i * C2 + (a + 1) % C2, (i + 1) * C2 + (a + 1) % C2, (i + 1) * C2 + a] for i in range(len(lr) - 1) for a in range(C2)] + [[(a + 1) % C2, a, c] for a in range(C2)]
ref = np.array(V_); f = F[3]; nn = np.cross(ref[f[1]] - ref[f[0]], ref[f[2]] - ref[f[0]]); F = F if nn @ (ref[f[0]] - ref.mean(0)) < 0 else [x[::-1] for x in F]; raw('SkirtIn', V_, F, 'lining')      # exactly the outer cloth's points turned inside out, closed by a dark ceiling above the feet
thin('Belt', np.unique(even(560, 42) // 10 * 10 + 5), [12, 15, 1, 4], open_at=3)
fc = [0, 4, 8, 13]
for s in ('.L', '.R'): thin('ShortRed' + s, [0, 14, 30, 46, 63], fc); thin('ShortCream' + s, [0, 18, 38, 63], fc); thin('LongCream' + s, [0, 9, 19, 30, 41, 52, 63], fc)
thin('Band', [0, 8, 16, 24, 32, 40, 48, 56, 63], fc); thin('Tab', [0, 14, 29], fc)
NV = O['Collar']['nv']; full = TL['collar']; ci = pick(full[[NV - 1, NV - 6, 12]], 19, .22, closed=False); ci = np.unique(np.r_[ci, full.shape[1] - 1 - ci]); print('collar columns', len(ci)); thin('Collar', [0, 7, 13, 18, 22, NV - 1, NV, NV + 3, NV + 7, NV + 12, NV + 18, 2 * NV - 1], ci); thin('CollarRim', ci, [0, 3, 6, 10, 13])
for s in ('.L', '.R'): thin('Cuff' + s, [0, 3, 6, 9, 11, 15], even(48, 24))
vs, fs = [], []; bpy.context.view_layer.update(); BB = bvh('Band')
for x, z, r in SL_['stones']:                              # the game mesh's stones sit on the game mesh's band
    h = BB.ray_cast(Vector((x, -.7, z)), Vector((0, 1, 0))); y0 = h[0][1]; n = 5 if r < .011 else 7; b = len(vs); A = np.linspace(0, 2 * math.pi, n, endpoint=False) + .3; hh = .0082 * min(1, r / .012 + .25); two = r > .011; sl = (np.array(h[1]) if h[1].y < 0 else -np.array(h[1])); yp = lambda X, Z: y0 - ((X - x) * sl[0] + (Z - z) * sl[2]) / sl[1]
    for q, k in ((1.02, -.0004), (.74, .72)) if two else ((1.02, -.0004),): X, Z = x + np.cos(A) * r * q, z + np.sin(A) * r * q; vs += np.c_[X, yp(X, Z) - k * hh * (k > 0) + .0004 * (k < 0), Z].tolist()
    vs.append([x, y0 - hh, z]); t = b + (n if two else 0); fs += [(b + j, b + (j + 1) % n, b + n + (j + 1) % n, b + n + j) for j in range(n)] * int(two) + [(t + j, t + (j + 1) % n, len(vs) - 1) for j in range(n)]
bpy.data.objects.remove(O.pop('Stones')); st_ = raw('Stones', vs, fs, 'stone')
if np.mean([p.normal.y for p in st_.data.polygons]) > 0: st_.data.flip_normals()
# ---- collapse
def collapse(name, n, dens=None, fac=.0003):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free(); o.vertex_groups.clear()
    if have <= n: return
    for step in (24000, 7000):
        if have > step * 1.2 and step > n * 1.5: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = step / have; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); have = len(o.data.polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens: g = o.vertex_groups.new(name='dens'); [g.add([i], float(np.clip(1 - dens(v), 0, 1)), 'REPLACE') for i, v in enumerate(coords(o))]; m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
# ---- top with its lining: a strip turned inside at the front edges and the arm holes
def topd(c): return .25 + .45 * (c[2] < 1.19) + .30 * (abs(c[0]) > .150) * (c[2] > 1.24)
def rag(name):                                             # quadric collapse eats a loose border: first a clean line along it
    o = O[name]; bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(4):
        bv = [v for v in bm.verts if v.is_boundary]; new = [v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) * .25 for v in bv]
        for v, c in zip(bv, new): v.co = c
    bm.to_mesh(o.data); bm.free()
rag('Top'); collapse('Top', 1050, topd)
bm = bmesh.new(); bm.from_mesh(O['Top'].data); bm.normal_update(); V_, F_ = [], []; ix = {}
SKB = HI['Skin']; TLB = BVHTree.FromBMesh(bm)
def pt(co):
    V_.append(list(co)); return len(V_) - 1
bd = [e for e in bm.edges if e.is_boundary]; inw = defaultdict(lambda: np.zeros(3))
for e in bd:
    f = e.link_faces[0]; a, b = np.array(e.verts[0].co), np.array(e.verts[1].co); d = np.array(f.calc_center_median()) - (a + b) / 2; t = (b - a) / np.linalg.norm(b - a); d -= t * (d @ t); d /= np.linalg.norm(d); inw[e.verts[0]] += d; inw[e.verts[1]] += d
CW = TL['collar'].reshape(-1, 3)
def need(c): return c[2] > 1.093 and not (abs(c[0]) < .125 and c[1] > -.120 and c[2] > 1.38)      # not at the waist, not where the collar stands on it
for v, d in inw.items():
    co = np.array(v.co); n = np.array(v.normal); d = d / np.linalg.norm(d)
    for w_ in ([.045, .036, .028] if abs(co[0]) < .135 and co[1] < -.03 else [.034, .028]) + [.022]:      # as wide as the strip stays under the cloth
        p = co + d * w_ - n * .0085; o_ = []
        for t in (.45, .7, 1.): q = Vector(co + (p - co) * t); h = TLB.find_nearest(q); o_.append((q - h[0]).dot(h[1]))
        if max(o_) < -.0045: break
    arm_ = abs(co[0]) > .135 and co[2] > 1.10; m_ = (CW[:, 2] > co[2] + .010) & (CW[:, 2] < co[2] + .024); cw = co
    h = None; h = SKB.find_nearest(Vector(p)); dd = (Vector(p) - h[0]).dot(h[1]); p = p + np.array(h[1]) * max(0, .0015 - dd); h = TLB.find_nearest(Vector(p)); dd = (Vector(p) - h[0]).dot(h[1]); p = p - np.array(h[1]) * max(0, .0035 + dd) * (h[2] is not None); h = SKB.find_nearest(Vector(p)); p = np.array(h[0]) - np.array(h[1]) * .010 if arm_ else p; ix[v] = (pt(co if np.linalg.norm(cw - co) > .045 else cw), pt(p), n, pt(np.array(h[0]) - np.array(h[1]) * .013) if not arm_ and co[2] > 1.093 and (co[1] < -.03 or co[2] > 1.40) else None)
for e in bd:
    m_ = np.array((e.verts[0].co + e.verts[1].co) / 2); foot_ = not need(m_)
    if m_[2] < 1.093: continue
    (a, a2, na, a3), (b, b2, nb, b3) = ix[e.verts[0]], ix[e.verts[1]]; q = np.array([V_[i] for i in (a, b, b2, a2)]); nn = np.cross(q[1] - q[0], q[2] - q[0]); o_ = nn @ (na + nb) < 0; 
    if foot_:      # under the collar: one strip from the cloth's edge down to the skin
        if a3 is not None and b3 is not None: F_.append((a, b, b3, a3) if o_ else (a3, b3, b, a))
        continue
    F_.append((a, b, b2, a2) if o_ else (a2, b2, b, a))
    if a3 is not None and b3 is not None: F_.append((a2, b2, b3, a3) if o_ else (a3, b3, b2, a2))      # and closed against the chest: nobody looks into the top beside it
bm.free(); o_ = raw('TopIn', V_, F_, 'lining'); o_.data.materials.append(mat('robe'))
for p_ in o_.data.polygons:                                 # what closes the foot of the collar is seen from in front: cloth, not dark lining
    if p_.center.z > 1.375 and abs(p_.center.x) < .150: p_.material_index = 1
print('top lining', len(F_) * 2)
# ---- face and trunk
exec(open(P / 'scripts/face_low.py').read()); hi_skin = O['Skin']; cage(hi_skin)
def hidden(c, n):
    a = abs(c.x)
    if c.z < EZ - .09: return False
    return c.z > EZ + .072 and c.y > -.095 or (c.y > -.028 and c.z > EZ - .050) or (a > .0755 and c.z > EZ - .070 and c.y > -.062)
cut(hi_skin, hidden); eye = np.array([.0296, -.139, EZ])
def face_d(c):
    c = np.array(c); a_ = c * [np.sign(c[0]) or 1, 1, 1]; d = .22 + .45 * (c[2] > EZ - .13) * (c[1] < -.08) + .45 * math.exp(-(np.linalg.norm(a_ - eye) / .022) ** 2) + .40 * math.exp(-(np.linalg.norm(c - [0, -.15, EZ - .07]) / .030) ** 2) + .30 * math.exp(-(np.linalg.norm((a_ - [.010, -.150, EZ + .020]) / [1, 1.6, 1]) / .018) ** 2); return min(d, .97) if c[2] > EZ - .14 else .12
simplify(hi_skin, 1620, face_d); v = coords(hi_skin); nn = normals(hi_skin); under = np.array([v_[2] > EZ + .035 and HI['Hair'].ray_cast(Vector(v_ - n_ * .010), Vector(n_), .030)[0] is not None for v_, n_ in zip(v, nn)]); v[under] -= nn[under] * .005; lobe = (np.abs(v[:, 0]) > .077) & (v[:, 2] > EZ - .095) & (v[:, 2] < EZ); v[lobe, 0] = np.sign(v[lobe, 0]) * (.077 + (np.abs(v[lobe, 0]) - .077) * .2); setco(hi_skin, v); print('scalp tucked under the hair', int(under.sum()))
d = np.load(P / 'work/trunk_cage.npz'); hc = np.load(P / 'work/skin_cage.npz'); X, FQ, bid = d['X'], [[int(i) for i in f if i >= 0] for f in d['F']], d['bid']; head_b = {int(hc['bid'][i]) for f, u in zip(hc['F'], hc['up']) if u for i in f if i >= 0}; join = {i for i, b in enumerate(bid) if int(b) in head_b}
edge = np.vstack([TL['neck'], TL['armL'], TL['armR']]); kd = __import__('mathutils').kdtree.KDTree(len(edge)); [kd.insert(p, i) for i, p in enumerate(edge)]; kd.balance(); NX = np.zeros_like(X)
for f in FQ: NX[f] += np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]])
NX /= np.linalg.norm(NX, axis=1)[:, None]; TB = HI['Top']; covered = np.array([TB.ray_cast(Vector(p - n * .002), Vector(n), .075)[0] is not None and kd.find(p)[2] > (.125 if abs(p[0]) < .175 and p[2] > 1.38 else .070 if abs(p[0]) < .14 else .042) for p, n in zip(X, NX)]); FQ = [f for f in FQ if not all(covered[i] for i in f)]; print('trunk faces that show', len(FQ), 'points on the neck line', len(join))
def slim(X, FQ, lock, dens, target):
    """Half edge collapses with area-weighted quadrics; points of `lock` never move."""
    co = {i: X[i] for f in FQ for i in f}; T = []
    for f in FQ:
        if len(f) == 4: a, b, c, e = f; T += [(a, b, c), (a, c, e)] if np.linalg.norm(X[a] - X[c]) <= np.linalg.norm(X[b] - X[e]) else [(a, b, e), (b, c, e)]
        else: T.append(tuple(f))
    vf = defaultdict(set); Q = defaultdict(lambda: np.zeros((4, 4))); E = defaultdict(int); nrm = lambda a, b, c: crs((b - a).tolist(), (c - a).tolist())
    for k, t in enumerate(T):
        n = nrm(*(co[i] for i in t)); A = np.linalg.norm(n) + 1e-12; n = n / A; pl = np.r_[n, -n @ co[t[0]]]
        for i in t: vf[i].add(k); Q[i] += np.outer(pl, pl) * A * .5
        for a, b in zip(t, t[1:] + t[:1]): E[min(a, b), max(a, b)] += 1
    border = set()
    for (a, b), c in E.items():
        if c == 1: border |= {a, b}; k = next(iter(vf[a] & vf[b])); n = nrm(*(co[i] for i in T[k])); g = np.cross(co[b] - co[a], n); g /= np.linalg.norm(g) + 1e-12; pl = np.r_[g, -g @ co[a]]; Q[a] += np.outer(pl, pl) * np.sum((co[b] - co[a]) ** 2) * .3; Q[b] += np.outer(pl, pl) * np.sum((co[b] - co[a]) ** 2) * .3
    alive = [True] * len(T); W = {i: .15 + 2.2 * dens(co[i]) ** 2 for i in co}; nb = lambda v: {i for k in vf[v] for i in T[k]} - {v}
    def ok(u, v):
        if u in lock or (u in border and (v not in border or len(vf[u] & vf[v]) != 1)): return None
        sh = vf[u] & vf[v]
        if len(nb(u) & nb(v)) != len(sh): return None
        bad = 0
        for k in vf[u] - sh:
            t = T[k]; p = [co[i] for i in t]; q = [co[v] if i == u else co[i] for i in t]; a, b = nrm(*p), nrm(*q); lb = np.linalg.norm(b)
            if lb < 1e-9 or a @ b < .5 * np.linalg.norm(a) * lb: return None
            L = sum(np.sum((q[i] - q[i - 1]) ** 2) for i in range(3)); bad += max(0, .5 - 2 * math.sqrt(3) * lb / L) ** 2
        h = np.r_[co[v], 1]; g = np.sum((co[u] - co[v]) ** 2); return (max(0., float(h @ (Q[u] + Q[v]) @ h)) + 4e-9 * bad + 9e-6 * g * g ** .5) * (W[u] + W[v])
    heap = []; st = defaultdict(int)
    def push(u):
        for v in nb(u):
            for a, b in ((u, v), (v, u)):
                c = ok(a, b)
                if c is not None: heapq.heappush(heap, (c, a, b, st[a], st[b]))
    [push(u) for u in list(vf)]; n = len(T)
    while n > target and heap:
        c, u, v, a, b = heapq.heappop(heap)
        if u not in vf or v not in vf or st[u] != a or st[v] != b or v not in nb(u): continue
        c2 = ok(u, v)
        if c2 is None: continue
        if c2 > c * 1.02 + 1e-18: heapq.heappush(heap, (c2, u, v, a, b)); continue
        n -= len(vf[u] & vf[v])
        for k in list(vf[u]):
            if v in T[k]:
                alive[k] = False
                for i in T[k]: vf[i].discard(k)
            else: T[k] = tuple(v if i == u else i for i in T[k]); vf[v].add(k)
        Q[v] += Q[u]; vf.pop(u); border.discard(u); st[v] += 1; push(v)
    return [t for t, a in zip(T, alive) if a]
JT = np.array([J[k + s][0] for k in ('upperarm01', 'lowerarm01') for s in ('.L', '.R')])
def trunk_d(c): return min(.95, .36 + .34 * math.exp(-(min(np.linalg.norm(JT - c, axis=1)) / .070) ** 2) + .34 * (abs(c[0]) < .115) * (c[1] < -.05))
TT = slim(X, FQ, join, trunk_d, 1490); me = hi_skin.data; cid = np.empty(len(me.vertices), int); me.attributes['cid'].data.foreach_get('value', cid); hv = coords(hi_skin); at = {int(hc['bid'][c]): i for i, c in enumerate(cid)}      # base mesh number -> vertex of the head's low mesh
V_ = hv.tolist(); nw = {}
def ref_(i):
    b = int(bid[i])
    if i in join: return at[b]
    if i not in nw: V_.append(X[i].tolist()); nw[i] = len(V_) - 1
    return nw[i]
TT = [[ref_(i) for i in t] for t in TT]; HF = [list(p.vertices) for p in me.polygons]
VA = np.array(V_, float); nbr = defaultdict(set); [nbr[a].update(t) for t in HF + TT for a in t]; cx = {int(c): i for i, c in enumerate(cid)}; SP = VA[[cx[int(i)] for i in hi_skin['seam'] if int(i) in cx]]; AX = VA * [0, 1, 1] + np.abs(VA) * [1, 0, 0]
def calm(centre, rad, times, share, skip=np.array([], int)):
    """Smooths the game mesh round a point and its mirror image, less towards the border of the ball."""
    d = np.linalg.norm(AX - centre, axis=1); w = ss(rad, rad * .55, d) * share; w[skip] = 0; k = np.flatnonzero(w > 0); q = VA.copy()
    for _ in range(times): VA[k] += w[k, None] * (np.array([VA[[j for j in nbr[i] if j != i]].mean(0) for i in k]) - VA[k])
    mid = np.abs(q[:, 0]) < 1e-6; VA[mid, 0] = 0; print('calmed', len(k), 'points, at most mm', round(float(np.linalg.norm(VA - q, axis=1).max()) * 1000, 1))
calm(SP[-1], .0095, 10, .5, np.flatnonzero((np.linalg.norm(AX[:, None] - SP[None, :-1], axis=2).min(1) < 1e-5))); calm(np.array([.034, float(np.median(VA[(np.abs(AX[:, 0] - .034) < .012) & (np.abs(VA[:, 2] - 1.487) < .02) & (VA[:, 1] < -.01), 1])), 1.487]), .034, 12, .5); V_ = VA.tolist(); HM = [p.material_index for p in me.polygons]; names = [m.name for m in me.materials]; new = bpy.data.meshes.new('Skin_low'); new.from_pydata(V_, [], HF + TT); [new.materials.append(bpy.data.materials['face' if m == 'skin' else m]) for m in names]; new.materials.append(bpy.data.materials['skin']); new.polygons.foreach_set('material_index', HM + [len(names)] * len(TT)); at_ = new.attributes.new('cid', 'INT', 'POINT'); at_.data.foreach_set('value', cid.tolist() + [-1] * (len(V_) - len(cid)))
for p in new.polygons: p.use_smooth = True
hi_skin.data = new; e_ = defaultdict(int); [e_.__setitem__(frozenset(x), e_[frozenset(x)] + 1) for f in HF + TT for x in zip(f, f[1:] + f[:1])]; print('skin: head', len(HF), 'trunk', len(TT), 'edges with more than two faces', sum(v > 2 for v in e_.values()))
SKL = BVHTree.FromPolygons(V_, HF + TT)                      # brows lie on the game mesh's own ridge
for s in ('.L', '.R'):                                     # one strip that follows the bone, its edges on the skin, a low ridge along the middle
    g_ = coords(O['Brow' + s])[:40 * 16].reshape(40, 16, 3)[[0, 3, 7, 11, 16, 21, 26, 31, 35, 39]]; V_, F_ = [], []
    for r_ in g_:
        lo, hi = r_[r_[:, 2].argmin()], r_[r_[:, 2].argmax()]
        for q, hh in ((0, .0003), (.33, .0013), (.67, .0013), (1, .0003)): p = lo * (1 - q) + hi * q; h = SKL.ray_cast(Vector((p[0], -.5, p[2])), Vector((0, 1, 0))); V_.append((np.array(h[0]) + np.array(h[1]) * hh).tolist())
    for i in range(len(g_) - 1):
        for j in range(3): f = (4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4); F_.append(f if s == '.R' else f[::-1])
    me = bpy.data.meshes.new('Brow_low'); me.from_pydata(V_, [], F_); me.materials.append(mat('hair')); me.update(); me.flip_normals() if np.mean([p.normal.y for p in me.polygons]) > 0 else None; O['Brow' + s].data = me
# ---- hands and feet
def soften(n, tips):
    me = O[n].data; bm = bmesh.new(); bm.from_mesh(me); vs = [v for v in bm.verts if min(np.linalg.norm(np.array(v.co) - t) for t in tips) < .012]
    for _ in range(8):
        new = [v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6 for v in vs]
        for v, c in zip(vs, new): v.co = c
    bm.to_mesh(me); bm.free()
for s in ('.L', '.R'):
    w = J['wrist' + s][0]; O['Hand' + s].data.polygons.foreach_set('material_index', [0] * len(O['Hand' + s].data.polygons)); tips = [J[f'finger{f}-3' + s][1] for f in range(1, 6)]; kn = [J[f'finger{f}-{j}' + s][0] for f in range(1, 6) for j in (1, 2, 3)]; soften('Hand' + s, tips); ax = w - J['lowerarm01' + s][0]; ax /= np.linalg.norm(ax)
    collapse('Hand' + s, 660 if s == '.R' else 600, lambda c: .20 + .62 * math.exp(-(min(np.linalg.norm(c - t) for t in tips) / .012) ** 2) + .55 * math.exp(-(min(np.linalg.norm(c - t) for t in kn) / .013) ** 2) - .15 * ((c - w) @ ax < -.01)); O['Foot' + s].data.polygons.foreach_set('material_index', [0] * len(O['Foot' + s].data.polygons)); cut(O['Foot' + s], lambda c, n: c.z > .245); collapse('Foot' + s, 290, lambda c: .30 + .42 * (c[1] < -.115))
def inner(c, n):                                            # the side of the hair that faces the scalp is never seen
    if c.z < EZ + .050 or c.y < -.066: return False
    return BV.ray_cast(c + n * .002, n, .030)[0] is not None
def capd(c): return .34 + .34 * (abs(c[0]) < .022) * (c[2] > EZ + .045) * (c[1] < .03) + .22 * (c[2] > EZ - .02) - .12 * (c[2] < 1.55)
O['Hair'].modifiers.clear(); apply(O['Hair'], 'REMESH', mode='VOXEL', voxel_size=.0024); apply(O['Hair'], 'SMOOTH', factor=.5, iterations=2); cut(O['Hair'], inner); collapse('Hair', 910, capd); v = coords(O['Hair'])
setco(O['Hair'], v); eyes(hi_skin, O)
def unfold(name):
    me = O[name].data
    for it in range(30):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .10: bad |= {v for v in f.verts if not v.is_boundary}
        if it == 0: n0 = len(bad)
        for v in bad: v.co = v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .5
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n0, '->', left)
for n in ('Hand.L', 'Hand.R', 'Foot.L', 'Foot.R', 'Hair', 'Top'): unfold(n)
cv, cb = coords(O['Hair']), bvh('Hair'); sv = coords(STRANDS); far_ = lambda p: (lambda h: (Vector(p) - h[0]).dot(h[1]) if h[0] is not None else 1.)(cb.find_nearest(Vector(p), .03)); dp = np.array([far_(p) for p in sv]); sf = [t for p in STRANDS.data.polygons for t in [[p.vertices[0], p.vertices[i], p.vertices[i + 1]] for i in range(1, len(p.vertices) - 1)] if max(dp[list(t)]) > -.0012]; n0 = len(cv)      # what of a strand lies under the cap goes
us = np.unique(sf); V_ = np.vstack([cv, sv[us]]); F_ = [list(p.vertices) for p in O['Hair'].data.polygons] + (np.searchsorted(us, sf) + n0).tolist(); me = bpy.data.meshes.new('Hair_low'); me.from_pydata(V_.tolist(), [], F_); me.materials.append(mat('hair')); O['Hair'].data = me; print('hair: cap', len(O['Hair'].data.polygons) - len(sf), 'strands', len(sf), 'of', sum(len(p.vertices) - 2 for p in STRANDS.data.polygons)); np.savez(P / 'work/hair_split.npz', cap=n0)
tot = 0; D = {}
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); me = o.data; tot += len(me.polygons)
    for p in me.polygons: p.use_smooth = True
    f = np.array([p.vertices[:] for p in me.polygons]); vv = coords(o)
    if n[:3] in ('Sho', 'Lon', 'Ban', 'Tab'):               # flat strips: front and back do not share their edge, so neither shades round it
        nb_ = np.cross(vv[f[:, 1]] - vv[f[:, 0]], vv[f[:, 2]] - vv[f[:, 0]])[:, 1] > 0; f[nb_] += len(vv); vv = np.vstack([vv, vv]); us = np.unique(f); f = np.searchsorted(us, f); vv = vv[us]
        m2 = bpy.data.meshes.new(n + '_split'); m2.from_pydata(vv.tolist(), [], f.tolist()); [m2.materials.append(m) for m in me.materials]; [setattr(p, 'use_smooth', True) for p in m2.polygons]; o.data = me = m2
    D[n + '|v'] = vv; D[n + '|f'] = f; D[n + '|m'] = np.array([me.materials[p.material_index].name for p in me.polygons]); c = np.array([m.diffuse_color[:3] for m in me.materials]); D[n + '|c'] = c[[p.material_index for p in me.polygons]]
np.savez(P / 'work/low.npz', **D); print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/game.blend'))
