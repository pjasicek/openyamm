"""LOD1-3 with the shared tools/build_actor_lods.py: blender -b -P lods.py -- <lod0_tiers.glb> <out.glb>.
Every part has its own budget per level (BUDGET). LOD1 keeps the UVs and textures of LOD0. LOD2 and LOD3 get only their SHAPE here, far_maps.py gives them UVs and maps of their own; their UVs here are a code: u = (number of the part + .5) / 32 (far_codes.py).
Before the collapse at LOD2-3: linings, buttons and shoe straps go (they are read into the textures), what lies under another piece steps back, fingers become a mitten and a thumb, lips and eyes close."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parents[2] / 'tools'), str(P / 'scripts')]; import build_actor_lods as b
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/final.npz'); K = 1.8453 / g['v'][:int(g['body']), 2].max(); V, F = g['v'] * K, g['f'][g['f'][:, 0] < int(g['body'])]; PT = [str(x) for x in g['parts']]
HEADS = ('Head', 'Hair', 'Eye', 'Temple', 'Strand', 'Bandanna', 'ScarfKnot', 'ScarfTail')
def fam(n): return 'Button' if n.startswith('Button') else n
FP = np.array([fam(x) for x in PT])[g['part'][F[:, 0]]]; CEN = V[F].mean(1); SIDE = np.isin([x.split('.')[0] for x in FP], HEADS)
def tree_of(ids): t = KDTree(len(ids)); [t.insert(CEN[i], int(i)) for i in ids]; t.balance(); return t
TREE = [tree_of(np.flatnonzero(~SIDE)), tree_of(np.flatnonzero(SIDE))]
def bvh(*names): return BVHTree.FromPolygons(V.tolist(), F[np.isin(FP, names)].tolist())
pair = lambda n, k: {f'{n}.L': k, f'{n}.R': k}
BUDGET = {1: {'Head': 1150, **pair('Eye', 42), 'Hair': 450, **pair('Temple', 30), **pair('Strand', 36), 'Bandanna': 220, 'Bandanna.lining': 40, 'ScarfKnot': 30, **pair('ScarfTail', 34), 'Arm.R': 410, 'Arm.L': 100, 'Glove': 300, 'GloveCuff': 100, 'GloveStrap': 34, 'Vest': 370, 'Vest.lining': 130, 'Placket': 12, 'Button': 42, **pair('Lapel', 36), 'Collar': 80, 'Midriff': 34, 'Sash': 130, 'Knot': 30, **pair('Tail', 50), 'Belt': 72, 'Buckle': 50, 'Trousers': 440, **pair('Cuff', 96), **pair('Shoe', 145), **pair('Strap', 30), **pair('ShoeBuckle', 12), **pair('Sole', 40), **pair('Heel', 18)},
          2: {'Head': 420, 'Hair': 210, **pair('Strand', 14), 'Bandanna': 106, 'ScarfKnot': 14, **pair('ScarfTail', 16), 'Arm.R': 100, 'Mitt': 56, 'Thumb': 22, 'Arm.L': 40, 'Glove': 34, 'GloveCuff': 44, 'Vest': 200, 'Placket': 6, **pair('Lapel', 20), 'Collar': 44, 'Midriff': 16, 'Sash': 74, 'Knot': 14, **pair('Tail', 22), 'Belt': 40, 'Buckle': 32, 'Trousers': 214, **pair('Cuff', 46), **pair('Shoe', 68), **pair('Sole', 22), **pair('Heel', 10)},
          3: {'Head': 304, 'Hair': 120, 'Bandanna': 64, 'ScarfKnot': 8, **pair('ScarfTail', 8), 'Arm.R': 56, 'Mitt': 24, 'Thumb': 10, 'Arm.L': 24, 'Glove': 16, 'GloveCuff': 26, 'Vest': 104, 'Placket': 4, **pair('Lapel', 12), 'Collar': 26, 'Midriff': 8, 'Sash': 40, **pair('Tail', 12), 'Belt': 24, 'Buckle': 16, 'Trousers': 142, **pair('Cuff', 27), **pair('Shoe', 40)}}
import json, os
for k_, v_ in json.loads(os.environ.get('LOD_BUDGET') or '{}').items(): BUDGET[int(k_)].update(v_)      # trial budgets: {"3": {"Head": 200, ...}}
from far_codes import CODE, code
OVER = {'Head': ('Bandanna', 'Hair', 'Collar', 'Vest'), 'Hair': ('Bandanna',), 'Trousers': ('Sash', 'Cuff.L', 'Cuff.R'), 'Arm.L': ('Vest', 'GloveCuff'), 'Arm.R': ('Vest',), 'Glove': ('GloveCuff',), 'Shoe.L': ('Cuff.L',), 'Shoe.R': ('Cuff.R',), 'Midriff': ('Vest', 'Belt'), 'Vest': ('Belt', 'Collar'), 'Sash': ('Belt',), 'Collar': ('Hair',)}
STEP = {('Head', 'Hair'): (.008, .009), ('Midriff', 'Vest'): (.004, .006), ('Vest', 'Belt'): (.004, .006), ('Vest', 'Collar'): (.003, .004), ('Hair', 'Bandanna'): (.005, .007), ('Sash', 'Belt'): (.003, .005)}; COVER = {n: [(o, bvh(o)) for o in v] for n, v in OVER.items()}; weld = b.weld_skin_seams; calls = []; GROUPS = []
def loops_of(bm):
    seen = set()
    for e in [e for e in bm.edges if e.is_boundary]:
        if e in seen: continue
        l, loop = e.link_loops[0], []
        while l.edge not in seen:
            seen.add(l.edge); loop.append(l.edge); l = l.link_loop_next
            while not l.edge.is_boundary: l = l.link_loop_radial_next.link_loop_next
        yield loop
def step_back(q, n, level):
    """what lies under another garment steps back, fading out towards what one sees"""
    q.verts.index_update(); q.normal_update(); off = np.zeros(len(q.verts))
    for o, t in COVER.get(n, ()):
        d = STEP.get((n, o), (.007, .012))[level - 2]
        for v in q.verts:
            h = t.ray_cast(v.co - v.normal * .003, v.normal, .05)
            if h[0] is not None: off[v.index] = max(off[v.index], d)
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in q.verts]
    for _ in range(2): off = np.array([min(off[i], np.mean(off[x])) if x else off[i] for i, x in enumerate(nb)])
    for v in q.verts: v.co -= v.normal * off[v.index]
def fingers(q, s):
    """hulls of the four fingers and of the thumb, closed, reaching into the palm"""
    dl = q.verts.layers.deform.active; q.verts.index_update(); out = []
    for n, dig in (('Mitt', '2345'), ('Thumb', '1')):
        G = {i for i, x in enumerate(GROUPS) if x.startswith(f'B_{s}_Finger') and x[10] in dig}; vs = {v for v in q.verts if sum(w for g_, w in v[dl].items() if g_ in G) > .5}; ring = {o.verts[0] if o.verts[1] is v else o.verts[1] for v in vs for o in v.link_edges} - vs; h = bmesh.new(); hd = h.verts.layers.deform.verify(); h.loops.layers.uv.new(q.loops.layers.uv.active.name)
        for v in sorted(vs | ring, key=lambda v: v.index):
            x = h.verts.new(v.co)
            for g_, w in v[dl].items(): x[hd][g_] = w
        bmesh.ops.convex_hull(h, input=list(h.verts), use_existing_faces=False); bmesh.ops.delete(h, geom=[v for v in h.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(h, faces=list(h.faces)); out.append((n + '.' + s, h)); bmesh.ops.delete(q, geom=[f for f in q.faces if all(v in vs for v in f.verts)], context='FACES')
    bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS')
    for loop in list(loops_of(q)):                         # the palm is closed where the fingers left
        if np.mean([v.co.z for e in loop for v in e.verts]) < .93 * K: bmesh.ops.triangulate(q, faces=bmesh.ops.holes_fill(q, edges=loop, sides=0)['faces'])
    return out
def ring(q, seg):
    """the belt buckle far away: a flat ring of seg pieces, its two radii from the detailed one (a collapsed ring becomes a crooked diamond)"""
    import numpy as np
    dl = q.verts.layers.deform.active; vs = list(q.verts); X = np.array([v.co for v in vs]); c = (X.min(0) + X.max(0)) / 2; ax = np.linalg.svd(X - c)[2]; n = ax[2] * (-1 if ax[2][1] > 0 else 1); a = np.cross([0, 0, 1.], n); a /= np.linalg.norm(a); b_ = np.cross(n, a); r = np.linalg.norm(np.c_[(X - c) @ a, (X - c) @ b_], axis=1); lift_ = ((X - c) @ n).max() * .8; ro = r.max(); ri = ro * .80; h = bmesh.new(); hd = h.verts.layers.deform.verify(); h.loops.layers.uv.new(q.loops.layers.uv.active.name); new = []
    for k in range(seg):
        for R_ in (ri, ro):
            t = 2 * np.pi * (k + .5) / seg; p = c + (a * np.cos(t) + b_ * np.sin(t)) * R_ + n * lift_; x = h.verts.new(p); m = vs[int(np.linalg.norm(X - p, axis=1).argmin())]; new.append(x)
            for g_, w in m[dl].items(): x[hd][g_] = w
    for k in range(seg):
        i, o, i2, o2 = new[2 * k], new[2 * k + 1], new[(2 * k + 2) % (2 * seg)], new[(2 * k + 3) % (2 * seg)]; h.faces.new((i, o, o2)); h.faces.new((i, o2, i2))
    h.normal_update(); out = sum((f.normal.dot(Vector(n)) for f in h.faces))
    if out < 0: bmesh.ops.reverse_faces(h, faces=list(h.faces))
    h.normal_update(); return h
def openness():
    """share of the half sphere over each face of LOD0 that nothing covers within 25 cm (far_maps.py reads only from what one sees)"""
    t = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(0).normal(size=(96, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; X = V[F]; N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; out = np.ones(len(F))
    for i in range(len(F)): c = X[i].mean(0) + N[i] * 5e-4; d = [x for x in r if x @ N[i] > .15]; out[i] = np.mean([t.ray_cast(Vector(c), Vector(x), .25)[0] is None for x in d])
    np.savez(Path(a[1]).parent / 'open.npz', centre=CEN, open=out)
def close_lips(q, level):
    for loop in list(loops_of(q)):
        c = np.array([v.co for e in loop for v in e.verts]) / K
        if not ((c[:, 1] < -.08) & (c[:, 2] > 1.50) & (c[:, 2] < 1.56)).all() or np.ptp(c[:, 0]) > .06 or np.abs(c[:, 0].mean()) > .008: continue
        vs = list({v for e in loop for v in e.verts}); x, y, z = np.array([v.co for v in vs]).T; fy, fz = np.polyfit(x, y, 3), np.polyfit(x, z, 3); w = np.ptp(x); n = 6 if level == 2 else 4
        for v in vs: k = x.min() + round((v.co.x - x.min()) / w * n) * w / n; v.co = Vector((k, np.polyval(fy, k), np.polyval(fz, k)))
        bmesh.ops.remove_doubles(q, verts=vs, dist=1e-5); print('LOD lips closed', len(vs))
def close_eyes(q):
    """far away the eye is paint on a closed face: no lids, no eyeball (far_maps.py reads both from the front of LOD0)"""
    for loop in list(loops_of(q)):
        c = np.array([v.co for e in loop for v in e.verts]) / K; m = c.mean(0)
        if not (.012 < abs(m[0]) < .046 and m[1] < -.07 and 1.585 < m[2] < 1.603 and np.ptp(c[:, 0]) < .045): continue
        vs = list({v for e in loop for v in e.verts}); ctr = Vector(np.mean([v.co for v in vs], 0) + [0, -.0015, 0]); x = q.verts.new(ctr); dl = q.verts.layers.deform.active
        for g_, w in vs[0][dl].items(): x[dl][g_] = w
        want = []
        for e in loop: a_, b_ = e.verts; l = e.link_loops[0]; a_, b_ = (l.link_loop_next.vert, l.vert); f_ = q.faces.new((a_, b_, x)); f_.smooth = True; f_.material_index = e.link_faces[0].material_index
        q.normal_update(); print('LOD eye closed', len(vs), m.round(4))
def tidy(r):
    """thin triangles the collapse turned over or folded show as dark lines across the face: their long edge goes the other way"""
    q = bmesh.new(); q.from_mesh(r); n = 0; left = 0
    for _ in range(6):
        q.normal_update(); bad = []
        for f_ in q.faces:
            e = max(f_.edges, key=lambda e: e.calc_length()); h = 2 * f_.calc_area() / max(e.calc_length(), 1e-9); o = [x for y in f_.edges for x in y.link_faces if x is not f_]
            if not o: continue
            m = sum((x.normal * x.calc_area() for x in o), Vector()); m = m.normalized() if m.length > 0 else f_.normal
            if h < .0030 * K and f_.normal.dot(m) < .75 and len(e.link_faces) == 2: bad.append((f_.normal.dot(m), e))
        left = len(bad)
        if not bad: break
        done = set()
        for _, e in sorted(bad, key=lambda x: x[0]):
            if not e.is_valid or any(x in done for x in e.link_faces): continue
            fs = set(e.link_faces); a1, a2 = [x.normal.copy() for x in fs]; around = sum((x.normal for f_ in fs for y in f_.edges for x in y.link_faces if x not in fs), Vector()); vs = [v for f_ in fs for v in f_.verts if v not in e.verts]
            if len(vs) != 2 or any(vs[1] is y.other_vert(vs[0]) for y in vs[0].link_edges): continue
            old = min(a1.dot(around), a2.dot(around)); new = bmesh.utils.edge_rotate(e, True)
            if new is None: continue
            q.normal_update(); got_ = min(x.normal.dot(around) for x in new.link_faces)
            if got_ < old: bmesh.utils.edge_rotate(new, False); q.normal_update()
            else: n += 1; done |= set(new.link_faces)
    for f_ in q.faces: f_.smooth = True
    q.to_mesh(r); q.free(); print('LOD thin triangles turned', n, 'left', left)
def tris(me):
    """triangles of a mesh: corners and their UVs"""
    me.calc_loop_triangles(); uv = me.uv_layers.active.data; return (np.array([[me.vertices[v].co[:] for v in t.vertices] for t in me.loop_triangles]), np.array([[uv[l].uv[:] for l in t.loops] for t in me.loop_triangles]))
def corner(P2, T):
    """weights of point P2 in every 2D triangle of T"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); D = np.where(np.abs(D) < 1e-14, 1e-14, D); q = P2 - a
    v = (q[:, 0] * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * q[:, 1]) / D; w = ((b[:, 0] - a[:, 0]) * q[:, 1] - q[:, 0] * (b[:, 1] - a[:, 1])) / D; return np.stack([1 - v - w, v, w], 1)
WEIGHTS = [(a_ / 6, b_ / 6, 1 - (a_ + b_) / 6) for a_ in range(7) for b_ in range(7 - a_)]
def lift(q, new, old):
    """studs on the coarser boot: each goes to where the boot's paint of it went (same UV) and every point keeps its height; with the middle alone the rims sank under the flat facets"""
    (Xo, Uo), (Xn, Un) = old, new; T = lambda X: BVHTree.FromPolygons([Vector(p) for p in X.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(X))]); was, boot = T(Xo), T(Xn); left = set(q.verts); n = 0; far = []; rise = []
    while left:
        todo_ = [left.pop()]; isl = set(todo_)
        while todo_:
            for e in todo_.pop().link_edges:
                for o in e.verts:
                    if o not in isl: isl.add(o); left.discard(o); todo_.append(o)
        c = Vector(np.mean([v.co for v in isl], 0)); p0, n0, i, _ = was.find_nearest(c); t = Xo[i]; e1, e2 = t[1] - t[0], t[2] - t[0]; m = np.linalg.lstsq(np.stack([e1, e2], 1), np.array(p0) - t[0], rcond=None)[0]; u = Uo[i][0] * (1 - m.sum()) + Uo[i][1] * m[0] + Uo[i][2] * m[1]
        w = corner(u, Un); k = np.flatnonzero(w.min(1) > -.02); at = (w[k, :, None] * Xn[k]).sum(1); d = np.linalg.norm(at - np.array(p0), axis=1); s_ = Vector((0, 0, 0))
        if len(k) and d.min() < .02: s_ = Vector(at[d.argmin()]) - p0; s_ -= n0 * s_.dot(n0)
        far.append(s_.length * 1000)
        fs = list({f for v in isl for f in v.link_faces}); up = lambda tree, p: (lambda h: (p - h).dot(n0) if h else None)(tree.ray_cast(p + n0 * .02, -n0, .04)[0]); was_ = {v: up(was, v.co) for v in isl}
        seen = [[g for g in ((k_, up(was, sum((c_ * w_ for c_, w_ in zip(t_, k_)), Vector()))) for k_ in WEIGHTS) if g[1] is not None and g[1] > .0003] for t_ in ([v.co.copy() for v in f.verts] for f in fs)]
        for v in isl:
            to = v.co + s_; h_ = up(boot, to); v.co = to + n0 * (min(max(was_[v] - h_, -.006), .006) if h_ is not None and was_[v] is not None else 0)
        lack = 0.                                      # a ridge between two flat facets pokes through between the points: up until all that was seen is seen
        for f, g in zip(fs, seen):
            for k_, a_ in g:
                h_ = up(boot, sum((v.co * w_ for v, w_ in zip(f.verts, k_)), Vector())); lack = max(lack, a_ - h_) if h_ is not None else lack
        lack = min(lack, .004); rise.append(lack * 1000)
        for v in isl: v.co += n0 * lack
        n += 1
    print('LOD studs set on the coarser boot', n, 'moved mm', np.round(sorted(far)[-6:], 1), 'raised mm', np.round(sorted(rise)[-8:], 1))
def reduce(bm):
    weld(bm); calls.append(1); level = (len(calls) - 1) // 2 + 1; side = (len(calls) - 1) % 2; kd = {}; bm.faces.index_update(); src = bpy.data.meshes.new('src'); bm.to_mesh(src); mat = src.polygons[0].material_index      # generate() asks for level 1..3, two materials each
    for f in bm.faces:
        _, i, d = TREE[side].find(f.calc_center_median()); assert d < 1e-4, d; kd.setdefault(FP[i], []).append(f.index)
    bm.clear(); got = {}; todo = []
    for n, faces in sorted(kd.items()):
        if n not in BUDGET[level]: continue
        q = bmesh.new(); q.from_mesh(src); q.faces.ensure_lookup_table(); keep = set(faces); bmesh.ops.delete(q, geom=[f for f in q.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS'); q.normal_update()
        if level > 1:
            if n == 'Head': close_lips(q, level); close_eyes(q)
            step_back(q, n, level)
            if n in ('Arm.R', 'Glove'): todo += fingers(q, 'R' if n == 'Arm.R' else 'L')
            if n == 'Buckle': q = ring(q, 10 if level == 2 else 8)
            if level == 3 and n.startswith('Shoe'):
                lo = min(v.co.z for v in q.verts)
                for v in q.verts: v.co.z = (v.co.z - lo) * .06 / (.06 - lo) if v.co.z < .06 else v.co.z
        todo.append((n, q))
    boots = {}; ON = {'Button': 'Vest', 'Buckle': 'Belt', 'Strap.L': 'Shoe.L', 'Strap.R': 'Shoe.R', 'ShoeBuckle.L': 'Shoe.L', 'ShoeBuckle.R': 'Shoe.R'}; todo.sort(key=lambda x: x[0] in ON)      # small things last: they are set on the coarser piece they lie on
    for n, q in todo:
        if level == 1 and n in ON: lift(q, *boots[ON[n]])
        me = src.copy(); q.to_mesh(me); was = tris(me) if level == 1 and n in ON.values() else None; q.free(); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); [o.vertex_groups.new(name=x) for x in GROUPS]; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, BUDGET[level].get(n, BUDGET[level].get(n.split('.')[0], 0)) / max(len(me.polygons), 1)); m.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); got[n] = got.get(n, 0) + len(r.polygons); bpy.data.objects.remove(o)
        if level == 1 and n in ON.values(): boots[n] = (tris(r), was)
        if level > 1 and n in ('Head', 'Hair'): tidy(r); mat_ = [setattr(p, 'material_index', mat) for p in r.polygons]
        if level > 1:
            uv = r.uv_layers.active or r.uv_layers.new(name='UVMap'); u = (CODE.index(code(n)) + .5) / 32
            for p in r.polygons:
                for l in p.loop_indices: uv.data[l].uv = (u, .5)
                p.material_index = mat
        bm.from_mesh(r)
    print('LOD', level, sum(got.values()), got)
def hook(bm):
    if not GROUPS: GROUPS.extend(x.name for x in bpy.data.objects['PirateCrossbowwoman'].vertex_groups)
    reduce(bm)
b.weld_skin_seams = hook; openness()
print('LOD triangles:', b.generate(Path(a[0]), Path(a[1]), 'PirateCrossbowwoman', ratios=(.9999, .9998, .9997), max_influences=4, material_ratios={}))
