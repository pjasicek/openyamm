"""LOD1-3 with the shared tools/build_actor_lods.py: blender -b -P lods.py -- <lod0.glb> <out.glb>. (First written for mm8_m464_opus, fitted to this body.)
Every part has its own budget per level (BUDGET). LOD1 keeps LOD0's UVs and textures. LOD2 and LOD3 get only their SHAPE here, far_maps.py gives them UVs and maps of their own (one far triangle
crosses several charts of the atlas); their UVs here are a code: u = (number of the part + .5) / 32.
Before the collapse at LOD2-3: linings, nails, gold bands and the stone go (paint and the mitten carry them, cover.py closes what stays open), what lies under a garment steps back, fingers become a
mitten and a thumb (hulls of the real fingers and nails with their weights), the eyes close. The cape keeps many triangles for its torn outline.
Four influences only: opus_wave/see_through.py reads one set of joints."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parents[2] / 'tools')); import build_actor_lods as b
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/final.npz'); K = 1.; V, F = g['v'], g['f']; PT = [str(x) for x in g['parts']]
SIDED = ('Hand', 'Nails', 'Eye', 'Boot', 'Band', 'Heel')
def fam(n): k = n.split('.')[0]; return n if k in SIDED or k == 'Jewel' or n.startswith('Tunic.skirt') or n.startswith('Tunic.collar') else 'Tunic.cufflining' if 'cuff' in n else k
FP = np.array([fam(x) for x in PT])[g['part'][F[:, 0]]]; HEADS = ('Head', 'Eye.L', 'Eye.R', 'Strap', 'Jewel.gold', 'Jewel.stone'); CEN = V[F].mean(1); SIDE = np.isin(FP, HEADS)
def tree_of(ids): t = KDTree(len(ids)); [t.insert(CEN[i], int(i)) for i in ids]; t.balance(); return t
TREE = [tree_of(np.flatnonzero(~SIDE)), tree_of(np.flatnonzero(SIDE))]
def bvh(*names): return BVHTree.FromPolygons(V.tolist(), F[np.isin(FP, names)].tolist())
pair = lambda n, k: {f'{n}.L': k, f'{n}.R': k}
BUDGET = {1: {'Head': 1150, **pair('Hand', 300), **pair('Nails', 40), **pair('Eye', 40), 'Tunic': 700, 'Leggings': 190, 'Tunic.skirtlining': 100, 'Tunic.collarlining': 44, 'Tunic.cufflining': 30, **pair('Boot', 190), **pair('Band', 66), **pair('Heel', 28), 'Capelet': 300, 'Cape': 540, 'Hair': 720, 'Locks': 220, 'Strap': 120, 'Jewel.gold': 110, 'Jewel.stone': 14},
          2: {'Head': 460, **pair('Hand', 36), 'Mitt': 60, 'Thumb': 20, 'Tunic': 290, 'Leggings': 80, **pair('Boot', 80), **pair('Band', 28), **pair('Heel', 12), 'Capelet': 190, 'Cape': 350, 'Hair': 360, 'Locks': 84, 'Strap': 60, 'Jewel.gold': 30, 'Jewel.stone': 8},
          3: {'Head': 320, **pair('Hand', 16), 'Mitt': 28, 'Thumb': 10, 'Tunic': 160, 'Leggings': 52, **pair('Boot', 46), **pair('Band', 14), **pair('Heel', 8), 'Capelet': 110, 'Cape': 260, 'Hair': 220, 'Locks': 48, 'Strap': 20, 'Jewel.gold': 14, 'Jewel.stone': 6}}
import json, os
for k_, v_ in json.loads(os.environ.get('LOD_BUDGET') or '{}').items(): BUDGET[int(k_)].update(v_)      # trial budgets: {"3": {"Head": 200, ...}}
CODE = ['Tunic', 'Leggings', 'Boot', 'Heel', 'Capelet', 'Cape', 'Hand', 'Head', 'Hair', 'Locks', 'Strap', 'Jewel', 'Band']      # far_maps.py and lod_normals.py read the same list
def code(n): return {'Mitt': 'Hand', 'Thumb': 'Hand'}.get(n.split('.')[0], n.split('.')[0])
OVER = {'Head': ('Hair', 'Strap', 'Tunic', 'Locks'), 'Tunic': ('Capelet',), 'Leggings': ('Tunic', 'Boot.L', 'Boot.R', 'Band.L', 'Band.R'), 'Hand.L': ('Tunic',), 'Hand.R': ('Tunic',), 'Hair': ('Strap',)}
STEP = {}; REACH = {'Head': .018, 'Hair': .014}; COVER = {n: [(o, bvh(o)) for o in v] for n, v in OVER.items()}; weld = b.weld_skin_seams; calls = []; GROUPS = []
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
        d = STEP.get((n, o), (.006, .010))[level - 2]
        for v in q.verts:
            h = t.ray_cast(v.co - v.normal * .003, v.normal, REACH.get(n, .03))
            if h[0] is not None: off[v.index] = max(off[v.index], d)
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in q.verts]
    for _ in range(2): off = np.array([min(off[i], np.mean(off[x])) if x else off[i] for i, x in enumerate(nb)])
    for v in q.verts: v.co -= v.normal * off[v.index]
def inner_back(q, n, level):
    """the dark inner side of hair, cape and shoulder piece steps back: after the collapse it came out through the outside"""
    ax = {'Hair': (0, -.03, None), 'Cape': (0, -.12, None), 'Capelet': (0, -.02, 1.25)}[n]; k = 0; mv = []
    for v in q.verts:
        d_ = Vector((v.co.x - ax[0], v.co.y - ax[1], v.co.z - ax[2] if ax[2] else max(v.co.z - 1.62, 0) * 4)).normalized()
        if all(f.normal.dot(d_) < -.1 for f in v.link_faces): mv.append(v)
    st = [(v, v.normal.copy()) for v in mv]
    for v, m in st: v.co += m * (.007, .011)[level - 2]
    print('LOD inner side back', n, len(mv), 'of', len(q.verts))
def fingers(q, s):
    """hulls of the four fingers and of the thumb, closed, reaching into the palm"""
    dl = q.verts.layers.deform.active; q.verts.index_update(); out = []; wrist = {v for v in q.verts if any(e.is_boundary for e in v.link_edges)}
    for n, dig in (('Mitt', '2345'), ('Thumb', '1')):
        G = {i for i, x in enumerate(GROUPS) if x.startswith(f'B_{s}_Finger') and x[10] in dig}; vs = {v for v in q.verts if sum(w for g_, w in v[dl].items() if g_ in G) > .5}; ring = {o.verts[0] if o.verts[1] is v else o.verts[1] for v in vs for o in v.link_edges} - vs; h = bmesh.new(); hd = h.verts.layers.deform.verify(); h.loops.layers.uv.new(q.loops.layers.uv.active.name)
        for v in sorted(vs | ring, key=lambda v: v.index):
            x = h.verts.new(v.co)
            for g_, w in v[dl].items(): x[hd][g_] = w
        bmesh.ops.convex_hull(h, input=list(h.verts), use_existing_faces=False); bmesh.ops.delete(h, geom=[v for v in h.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(h, faces=list(h.faces)); out.append((n, h)); bmesh.ops.delete(q, geom=[f for f in q.faces if all(v in vs for v in f.verts)], context='FACES')
    bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS')
    for loop in list(loops_of(q)):                         # the palm is closed where the fingers left
        if not any(v in wrist for e in loop for v in e.verts): bmesh.ops.triangulate(q, faces=bmesh.ops.holes_fill(q, edges=loop, sides=0)['faces'])
    return out
def openness():
    """share of the half sphere over each face of LOD0 that nothing covers within 25 cm (far_maps.py reads only from what one sees)"""
    t = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(0).normal(size=(96, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; X = V[F]; N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; out = np.ones(len(F))
    for i in range(len(F)): c = X[i].mean(0) + N[i] * 5e-4; d = [x for x in r if x @ N[i] > .15]; out[i] = np.mean([t.ray_cast(Vector(c), Vector(x), .25)[0] is None for x in d])
    np.savez(Path(a[1]).parent / 'open.npz', centre=CEN, open=out)
def close_eyes(q):
    """far away the eye is paint on a closed face: no lids, no eyeball (far_maps.py reads both from the front of LOD0)"""
    for loop in list(loops_of(q)):
        c = np.array([v.co for e in loop for v in e.verts]) / K; m = c.mean(0)
        if not (.012 < abs(m[0]) < .046 and m[1] < -.07 and 1.565 < m[2] < 1.595 and np.ptp(c[:, 0]) < .045): continue
        vs = list({v for e in loop for v in e.verts}); ctr = Vector(np.mean([v.co for v in vs], 0) + [0, -.0015, 0]); x = q.verts.new(ctr); dl = q.verts.layers.deform.active
        for g_, w in vs[0][dl].items(): x[dl][g_] = w
        want = []
        for e in loop: a_, b_ = e.verts; l = e.link_loops[0]; a_, b_ = (l.link_loop_next.vert, l.vert); f_ = q.faces.new((a_, b_, x)); f_.smooth = True; f_.material_index = e.link_faces[0].material_index
        q.normal_update(); print('LOD eye closed', len(vs), m.round(4))
def half_ring(q, level):
    """the head band with every second section left out and set 2 mm further out, so the hair stays under it; LOD3 keeps its outside only. A collapse broke it into shards"""
    c = np.mean([v.co for v in q.verts], 0); at = np.array([math.atan2(v.co.y - c[1], v.co.x - c[0]) for v in q.verts]); o = np.argsort(at); lab = np.zeros(len(at), int); cut_ = np.flatnonzero(np.diff(at[o]) > .06) + 1; lab[o] = np.searchsorted(cut_, np.arange(len(o)), side='right'); n = lab.max() + 1; assert n == 20, n
    q.verts.ensure_lookup_table(); own = {k: [i for i in range(len(at)) if lab[i] == k] for k in range(n)}
    for k in range(0, n, 2):
        for i in own[k + 1]: u = min(own[k], key=lambda j: abs(q.verts[j].co.z - q.verts[i].co.z) + 3 * abs((q.verts[j].co.xy - Vector(c[:2])).length - (q.verts[i].co.xy - Vector(c[:2])).length)); q.verts[i].co = q.verts[u].co
    bmesh.ops.remove_doubles(q, verts=list(q.verts), dist=1e-6); q.normal_update()
    if level == 3: bmesh.ops.delete(q, geom=[f for f in q.faces if abs(f.normal.z) > .7], context='FACES')
    for v in q.verts: d_ = v.co - Vector(c); d_.z = 0; v.co += d_.normalized() * (.007 if v.co.y > -.03 else .003)
    print('LOD band', len(q.faces))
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
def round_crown(r):
    """over the headband the far hair stays convex: where the collapse cut into the parting the edge goes the other way (a dark slit otherwise)"""
    q = bmesh.new(); q.from_mesh(r); n = 0; no = set(); key = lambda e: frozenset(tuple(round(c, 6) for c in v.co) for v in e.verts); out = lambda f_: f_.normal.dot((f_.calc_center_median() / K - Vector((0, -.03, 1.6))).normalized())
    for _ in range(40):
        q.normal_update(); todo = []
        for e in q.edges:
            if len(e.link_faces) != 2 or key(e) in no or min(v.co.z for v in e.verts) / K < 1.632: continue
            a, b = e.link_faces; va, vb = (next(v for v in f_.verts if v not in e.verts) for f_ in (a, b)); depth = max(a.normal.dot(vb.co - e.verts[0].co), b.normal.dot(va.co - e.verts[0].co)) / K
            if depth > .0015 and min(va.co.z, vb.co.z) / K > 1.615 and (a.calc_center_median() / K - Vector((0, -.03, 1.6))).dot(a.normal) > -.02 and not any(vb is y.other_vert(va) for y in va.link_edges): todo.append((depth, e))
        if not todo: break
        e = max(todo, key=lambda x: x[0])[1]; k = key(e); old = min(out(f_) for f_ in e.link_faces); new = bmesh.utils.edge_rotate(e, True)
        if new is None: no.add(k); continue
        q.normal_update(); n += 1
        if min(out(f_) for f_ in new.link_faces) < max(.45, old - .1) or min(f_.calc_area() for f_ in new.link_faces) < 1e-5 * K * K: bmesh.utils.edge_rotate(new, False); no.add(k); n -= 1      # it would fold a face
    q.normal_update(); q.to_mesh(r); q.free(); r.update(); print('LOD crown edges turned', n, 'left', len(todo))
def guard(o, m, crown=False):
    """LOD1 still wears LOD0's UVs: brows and lids keep their vertices, a collapse there bent the painted brow"""
    ids = [v.index for v in o.data.vertices if .004 < abs(v.co.x) / K < .062 and v.co.y < -.06 and 1.562 < v.co.z / K < 1.632] if not crown else [v.index for v in o.data.vertices if v.co.z / K > 1.632]; k = o.vertex_groups.new(name='guard'); k.add(ids, 1., 'REPLACE'); m.vertex_group = 'guard'; m.invert_vertex_group = True; m.vertex_group_factor = 1000.; print('LOD guarded', len(ids), 'of', len(o.data.vertices))
def reduce(bm):
    weld(bm); calls.append(1); level = (len(calls) - 1) // 2 + 1; side = (len(calls) - 1) % 2; kd = {}; bm.faces.index_update(); src = bpy.data.meshes.new('src'); bm.to_mesh(src); mat = src.polygons[0].material_index      # generate() asks for level 1..3, two materials each
    for f in bm.faces:
        _, i, d = TREE[side].find(f.calc_center_median()); assert d < 1e-4, d; kd.setdefault(FP[i].replace('Nails', 'Hand') if level > 1 else FP[i], []).append(f.index)
    bm.clear(); got = {}; todo = []
    for n, faces in sorted(kd.items()):
        if n not in BUDGET[level]: continue
        q = bmesh.new(); q.from_mesh(src); q.faces.ensure_lookup_table(); keep = set(faces); bmesh.ops.delete(q, geom=[f for f in q.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS'); q.normal_update()
        if level > 1:
            if n == 'Head': close_eyes(q)
            if n == 'Strap': half_ring(q, level)
            step_back(q, n, level)
            if n in ('Hair', 'Cape', 'Capelet'): inner_back(q, n, level)
            if n.startswith('Hand'): todo += fingers(q, n[-1])
        todo.append((n, q))
    for n, q in todo:
        me = src.copy(); q.to_mesh(me); q.free(); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); [o.vertex_groups.new(name=x) for x in GROUPS]; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, BUDGET[level][n] / max(len(me.polygons), 1)); m.use_collapse_triangulate = True
        if level == 1 and n in ('Head', 'Hair'): guard(o, m, n == 'Hair')
        dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); got[n] = got.get(n, 0) + len(r.polygons); bpy.data.objects.remove(o)
        if level > 1 and n in ('Head', 'Hair'): tidy(r); n == 'Hair' and round_crown(r); mat_ = [setattr(p, 'material_index', mat) for p in r.polygons]
        if level > 1:
            uv = r.uv_layers.active or r.uv_layers.new(name='UVMap'); u = (CODE.index(code(n)) + .5) / 32
            for p in r.polygons:
                for l in p.loop_indices: uv.data[l].uv = (u, .5)
                p.material_index = mat
        bm.from_mesh(r)
    print('LOD', level, sum(got.values()), got)
def hook(bm):
    if not GROUPS: GROUPS.extend(x.name for x in bpy.data.objects['Necromancer'].vertex_groups)
    reduce(bm)
b.weld_skin_seams = hook; openness()
print('LOD triangles:', b.generate(Path(a[0]), Path(a[1]), 'Necromancer', ratios=(.9999, .9998, .9997), max_influences=4, material_ratios={}))
