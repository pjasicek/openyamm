"""Step 2a: the game mesh. Every part of high.blend is thinned, what other parts always hide is removed, the torn garments get an inner side
near their edges and a 3 mm rim. Writes work/low.blend: one object per part, triangulated."""
OPEN = 'high.blend'; exec(open(__file__.replace('low.py', 'helpers.py')).read())
import heapq
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; eZ = (J['eye.L'][0][2] + J['eye.R'][0][2]) / 2
def geod(me, src, lim):
    v = vco(me); D = np.full(len(v), 9.); nb = [[] for _ in v]
    for a, b in me.edge_keys: L = float(np.linalg.norm(v[a] - v[b])); nb[a].append((b, L)); nb[b].append((a, L))
    hq = [(0., int(i)) for i in src]; D[src] = 0; heapq.heapify(hq)
    while hq:
        d, i = heapq.heappop(hq)
        if d > D[i] or d > lim: continue
        for j, L in nb[i]:
            if d + L < D[j]: D[j] = d + L; heapq.heappush(hq, (d + L, j))
    return D
COV = {}
for n in ('Vest', 'Trousers', 'Boot.L_cuff', 'Boot.R_cuff', 'Boot.L', 'Boot.R'):
    me = O[n].data; v = vco(me); b = boundary(me); COV[n] = (tree(O[n]), vno(me), geod(me, np.nonzero(b)[0], .16) if b.any() else np.full(len(v), 9.), [p.vertices[:] for p in me.polygons])
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def cover(names, c, n, lim):
    """Distance from the edge of the nearest covering garment along the normal, or None when nothing covers."""
    best = None
    for x in names:
        t, _, D, F = COV[x]; h = t.ray_cast(c - n * .004, n, lim)
        if h[0] is not None: d = min(D[i] for i in F[h[2]]); best = d if best is None else max(best, d)
    return best
yf = -.17
def hidden(c, n):
    if c.z < .19: return True                              # inside the boots
    if c.z > eZ - .10 and abs(c.x) < .1:                  # scalp: a finger's width under the hair stays
        return HT.ray_cast(c + n * .0005, n, .05)[0] is not None and (HT.find_nearest(c + n * .03)[3] < .03) and SC(c)
    d = cover(('Vest', 'Trousers'), c, n, .075); chest = c.y < -.05 and math.dist((abs(c.x), c.z), (.135, 1.33)) < .045
    return d is not None and d > (.032 if chest else .030 if abs(c.x) < .078 and .66 < c.z < .87 else .090 if c.z > 1.22 and abs(c.x) > .125 else .058 if c.z > 1.0 else .042 if c.z < .60 and c.y > .02 else .080)
HT = tree(O['Hair'])
def SC(c):                                                # well inside the haired area: 20 mm above the hairline used in hair.py
    ear_y = -.03; return c.z > np.interp(c.y, [-.16, -.12, -.08, -.02, .03, .07], [eZ + .088, eZ + .080, eZ + .045, eZ + .042, eZ - .010, eZ - .045])
ST = tree(O['Skin'])
cut(O['Skin'], hidden)
def pieces(o, least):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); out = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); c = []
        while st:
            a = st.pop(); c.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b not in seen: seen.add(b); st.append(b)
        out.append(c)
    [bmesh.ops.delete(bm, geom=c, context='FACES') for c in out if len(c) < least]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); return sorted(map(len, out))[::-1][:9]
print('skin pieces', pieces(O['Skin'], 250))
def unseen(name, rays=48):                                 # mouth cavity, nostrils, lid folds
    o = O[name]; t = tree(o); g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; D_ = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
    def hid(c, n):
        k = 0
        for d in D_:
            if d.dot(n) > .1 and t.ray_cast(c + n * 2e-4, d, .25)[0] is None:
                k += 1
                if k > 1: return False
        return True
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); H = {f.index for f in bm.faces if f.calc_center_median().z > eZ - .13 and hid(f.calc_center_median(), f.normal)}; drop = []
    while H:
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for q in e.link_faces:
                    if q.index in H: H.discard(q.index); st.append(q.index)
        if len(comp) > 120: drop += comp
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
def collapse(name, n, dens=None, fac=.0004):
    o = O[name]; only(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); have = len(bm.faces); bm.to_mesh(o.data); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.clear()
ey = [J['eye.L'][0], J['eye.R'][0]]
hj = [np.array(J[f'finger{i}-{j}.{s}'][0]) for s in 'LR' for i in range(1, 6) for j in (2, 3)]; tips = [np.array(J[f'finger{i}-3.{s}'][1]) for s in 'LR' for i in range(1, 6)]; el = [J['lowerarm01.L'][0], J['lowerarm01.R'][0]]; sh = [J['upperarm01.L'][0], J['upperarm01.R'][0]]; wr = [J['wrist.L'][0], J['wrist.R'][0]]
def dens(c):                                               # low numbers: elsewhere the shape itself decides where triangles stay
    c = np.array(c); g = lambda P_, s: max(math.exp(-(np.linalg.norm(c - p) / s) ** 2) for p in P_); fr = c[1] < -.07
    if c[2] > eZ - .125 and abs(c[0]) < .11: return min(1, .10 + .10 * fr + .60 * g(ey, .021) + .55 * fr * math.exp(-((c[2] - eZ + .068) / .014) ** 2 - (c[0] / .030) ** 2) + .25 * fr * math.exp(-((c[2] - eZ + .042) / .014) ** 2 - (c[0] / .020) ** 2))
    if np.min([np.linalg.norm(c - w) for w in wr]) < .20 and c[2] < wr[0][2] + .02: return min(1, .14 + .22 * g(hj, .010) + .9 * g(tips, .0085))
    return .02 + .26 * g(el, .060) + .12 * g(sh, .10) + .08 * g(wr, .04)
SKIN, HAIR, VEST, TROU, VIN, TIN = (int(x) for x in (sys.argv[sys.argv.index('--') + 1:] or ['4150,1380,1680,1560,420,330'])[0].split(','))
def taubin(name, it, w):                                    # small relief goes into the bake, not into the triangles: smoothed without shrinking before the collapse
    me = O[name].data; v = vco(me); e, cnt = nbrs(me); b = boundary(me); k = w(v)[:, None] * ~b[:, None]
    for i in range(it):
        for l in (.5, -.53): a = np.zeros_like(v); np.add.at(a, e[:, 0], v[e[:, 1]]); np.add.at(a, e[:, 1], v[e[:, 0]]); v = v + l * k * (a / np.maximum(cnt, 1) - v)
    setco(me, v)
taubin('Skin', 40, lambda v: np.max([gau(np.linalg.norm(v - p, axis=1), .013) for p in tips], 0)); taubin('Skin', 10, lambda v: ss(.19, .15, np.min([np.linalg.norm(v - w, axis=1) for w in wr], 0)))
taubin('Vest', 10, lambda v: np.ones(len(v))); taubin('Trousers', 10, lambda v: np.ones(len(v)))
collapse('Skin', SKIN, dens)
o = O['Hair']; app(o, 'DISPLACE', strength=.0025, mid_level=0); app(o, 'REMESH', mode='VOXEL', voxel_size=.0018); app(o, 'DISPLACE', strength=-.0025, mid_level=0); app(o, 'SMOOTH', factor=.5, iterations=3); e, cnt = nbrs(o.data);      # slots between locks closed
v = vco(o.data); k_ = ss(eZ + .040, eZ + .070, v[:, 2])[:, None]; setco(o.data, v * (1 - k_) + relax(v, e, cnt, 40) * k_); collapse('Hair', HAIR)      # the top is smoothed first: kinks of single locks are for the bake
from mathutils.kdtree import KDTree
def near_edge(name, s=.012):                               # torn edges keep their teeth
    v = vco(O[name].data)[boundary(O[name].data)]; k = KDTree(len(v)); [k.insert(x, i) for i, x in enumerate(v)]; k.balance(); return lambda c: math.exp(-(k.find(c)[2] / s) ** 2)
EV, ET = near_edge('Vest'), near_edge('Trousers')
collapse('Vest', VEST, lambda c: .30 * EV(c)); collapse('Trousers', TROU, lambda c: .30 * ET(c))
for s in 'LR':
    collapse(f'Boot.{s}', 360, lambda c: .35 + .4 * (c.z < .13)); collapse(f'Boot.{s}_cuff', 150); collapse(f'Boot.{s}_ball', 22); collapse(f'Boot.{s}_heel', 20); collapse(f'Boot.{s}_sole', 84); cut(O[f'Eye.{s}'], lambda c, n: n.y > -.15); collapse(f'Eye.{s}', 48)
    collapse(f'Loop.{s}', 64); collapse(f'End.{s}', 54)
collapse('Cord_1', 130); collapse('Cord_2', 130); collapse('Knot', 70)
KN = [0, 0, J['lowerleg01.L'][0][1] + .015, J['lowerleg01.R'][0][1] + .015]
def lift(name, gap, zlo, zhi=9., where=lambda p: True):                                    # big triangles cut corners: keep the whole cloth surface off the skin
    me = O[name].data; F = np.array([p.vertices[:] for p in me.polygons]); B_ = [(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1, 0, 0), (0, 1, 0), (0, 0, 1)]; v = vco(me); v0 = v.copy()
    for it in range(12):
        n = vno(me); push = np.zeros(len(v)); w = 0
        for f in F:
            for b in B_:
                p = np.array(b) @ v[f]
                if not zlo < p[2] < zhi or not where(p): continue
                h = ST.find_nearest(Vector(p), .04)
                if h[0] is None: continue
                d = (Vector(p) - h[0]).dot(h[1]); need = gap - d
                if need > .0004 and need < .03: push[f] = np.maximum(push[f], need * (np.array(b) > .1)); w += 1
        v = v + n * (push * .6)[:, None]; setco(me, v); me.update()
        if not w: break
    print('lift', name, 'left', w, 'moved most mm', round(1000 * float(np.linalg.norm(v - v0, axis=1).max()), 1))
lift('Vest', .0115, 1.10); lift('Trousers', .011, .34, .62); lift('Trousers', .020, .43, .60, lambda p: p[1] > KN[2 if p[0] > 0 else 3])      # room behind the knee
def thin(top=.24):                                         # the leg inside the trousers a little leaner round the knee, so the bent calf stays inside
    me = O['Skin'].data; v = vco(me); import json; J = json.loads((P / 'work/body_joints.json').read_text())
    for s in 'LR':
        k = (v[:, 0] > 0) == (J[f'lowerleg01.{s}'][0][0] > 0); line = np.array([J[f'upperleg02.{s}'][0], J[f'lowerleg01.{s}'][0], J[f'foot.{s}'][0]]); line = line[np.argsort(line[:, 2])]; ax = np.stack([np.interp(v[:, 2], line[:, 2], line[:, i]) for i in (0, 1)], 1); w = top * ss(.395, .455, v[:, 2]) * ss(.70, .60, v[:, 2]) * k * (np.linalg.norm(v[:, :2] - ax, axis=1) < .14); v[:, :2] = ax + (v[:, :2] - ax) * (1 - w)[:, None]
    setco(me, v)
thin()
def unfold(name):
    me = O[name].data
    for it in range(14):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .10: bad |= {v for v in f.verts if not v.is_boundary}
        if it == 0: n_ = len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
for n in ('Vest', 'Trousers', 'Skin'): unfold(n)
def line(name, n_in):
    """The inner side of a garment: a coarser copy with turned winding whose torn edge is the same, 3 mm inside at the edge and deeper further in, never through the outer side."""
    me = O[name].data; v = vco(me); b = boundary(me); F = [tuple(p.vertices) for p in me.polygons]; to = tree(O[name]); L = O[name].copy(); L.data = me.copy(); L.name = 'Lin'; sc.collection.objects.link(L); only(L); g = L.vertex_groups.new(name='w')
    for i in range(len(v)): g.add([i], 0. if b[i] else 1., 'REPLACE')
    m = L.modifiers.new('d', 'DECIMATE'); m.ratio = n_in / len(F); m.use_collapse_triangulate = True; m.vertex_group = 'w'; m.vertex_group_factor = 50; bpy.ops.object.modifier_apply(modifier='d'); lm = L.data; q = vco(lm); lb = boundary(lm); k = KDTree(int(b.sum())); [k.insert(v[i], int(i)) for i in np.nonzero(b)[0]]; k.balance(); far = 0
    for i in np.nonzero(lb)[0]: h = k.find(q[i]); far = max(far, h[2]); q[i] = v[h[1]]
    setco(lm, q); D = geod(lm, np.nonzero(lb)[0], .12); n = vno(lm); th = np.where(lb, .0004, .0034 + .0090 * ss(.02, .07, D)); q = q - n * th[:, None]; G = np.array([p.vertices[:] for p in lm.polygons]); B_ = [(1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for it in range(60):                                   # keep it under the outer side
        push = np.zeros((len(q), 3)); w = 0
        for f in G:
            for c in B_:
                p = np.array(c) @ q[f]; h = to.find_nearest(Vector(p), .05)
                if h[0] is None: continue
                s = (Vector(p) - h[0]).dot(h[1]); e_ = min(D[f] @ np.array(c), .02) / .02; need = s + .0035 * e_
                if need > .0003 and e_ > .15:
                    w += 1
                    for i, c_ in zip(f, c):
                        if not lb[i] and c_ > .1 and need > np.linalg.norm(push[i]): push[i] = -np.array(h[1]) * need
        q = q + push
        if not w: break
    nv = len(v); nm = bpy.data.meshes.new(name + '_low'); nm.from_pydata(v.tolist() + q.tolist(), [], F + [tuple(int(x) + nv for x in f[::-1]) for f in G]); nm.materials.append(me.materials[0]); at = nm.attributes.new('inner', 'INT', 'POINT'); at.data.foreach_set('value', [0] * nv + [1] * len(q)); O[name].data = nm; bpy.data.objects.remove(L); print('lined', name, len(F), '+', len(G), 'inner; edge moved most mm', round(far * 1000, 2), 'edge verts', int(b.sum()), int(lb.sum()), 'still through', w)
line('Vest', VIN); line('Trousers', TIN)      # fully lined: the game draws front faces only; see.py drops the lining no view reaches
def cap(name, least):                                      # trimmed borders are closed inside the body, so no view looks into the open skin
    me = O[name].data; v = vco(me); F = [tuple(p.vertices) for p in me.polygons]; D = {(a, c) for f in F for a, c in zip(f, f[1:] + f[:1])}; nx = {}
    for a, c in D:
        if (c, a) not in D: nx.setdefault(c, []).append(a)
    nv, nf, done = [], [], 0
    while nx:
        s = next(iter(nx)); L = [s]; q = s
        while q in nx:
            t = nx[q].pop()
            if not nx[q]: del nx[q]
            if t == s: break
            L.append(t); q = t
        x = v[L]; ln = np.linalg.norm(x - np.roll(x, 1, 0), axis=1).sum()
        if ln < least or x[:, 2].mean() > eZ - .10: continue
        if len(x) > 24: x = sum(np.roll(x, q, 0) for q in range(-3, 4)) / 7; x = x[np.linspace(0, len(x), max(8, round(ln / .040)), endpoint=False).astype(int)]; L = list(range(len(x)))      # hidden inside, so a coarse outline will do
        b = len(v) + len(nv); nv += x.tolist() + [x.mean(0).tolist()]; m = len(L); nf += [(b + i, b + (i + 1) % m, b + m) for i in range(m)]; done += 1; print('cap', name, m, 'edges', round(float(ln), 2), 'm at', x.mean(0).round(2))
    nm = bpy.data.meshes.new(name + '_low'); nm.from_pydata(v.tolist() + nv, [], F + nf); nm.materials.append(me.materials[0]); at = nm.attributes.new('inner', 'INT', 'POINT'); at.data.foreach_set('value', [0] * len(v) + [1] * len(nv)); O[name].data = nm
cap('Skin', .10)
def plug(z0, m=14):                                        # a dark cloth disc in each trouser leg: nobody looks down a tear and out of the hem
    me = O['Trousers'].data; v = vco(me); at = np.array([a.value for a in me.attributes['inner'].data]); F = [tuple(p.vertices) for p in me.polygons]; t = BVHTree.FromPolygons(v.tolist(), [f for f in F if not at[list(f)].any()]); nv, nf = [], []
    for s in 'LR':
        a, b = J['upperleg01.' + s][0], J['lowerleg01.' + s][0]; u = (z0 - a[2]) / (b[2] - a[2]); c = np.array(a) * (1 - u) + np.array(b) * u; an = np.arange(m) * 2 * math.pi / m; r = [t.ray_cast(Vector(c), Vector((math.cos(q), math.sin(q), 0)), .25)[3] for q in an]; ok = [i for i, x in enumerate(r) if x]; r = np.interp(np.arange(m), ok, [r[i] for i in ok], period=m); print('plug', s, 'radii mm', (1000 * r).round().astype(int).tolist())
        for side in (0, 1):
            i0 = len(v) + len(nv); nv += [[c[0] + math.cos(q) * (x - .007), c[1] + math.sin(q) * (x - .007), z0 + .001 * side] for q, x in zip(an, r)] + [[c[0], c[1], z0 + .001 * side]]; nf += [(i0 + i, i0 + (i + 1) % m, i0 + m) if side else (i0 + (i + 1) % m, i0 + i, i0 + m) for i in range(m)]
    nm = bpy.data.meshes.new('Trousers_plug'); nm.from_pydata(v.tolist() + nv, [], F + nf); nm.materials.append(me.materials[0]); a_ = nm.attributes.new('inner', 'INT', 'POINT'); a_.data.foreach_set('value', at.tolist() + [1] * len(nv)); O['Trousers'].data = nm
plug(.545)
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in O.items()}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
