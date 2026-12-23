"""LOD1-3 with the shared tools/build_actor_lods.py: lods.py -- <lod0.glb> <out.glb>.
LOD1 is its plain collapse at half the triangles and keeps LOD0's UVs. LOD2 and LOD3 get a budget per part (BUDGET) and only their SHAPE here: at that size one triangle crosses several of the
atlas' charts (28 on the face, 83 on the hair) and showed foreign texels, so far_maps.py gives them UVs and maps of their own. Their UVs here are only a code: u = (number of the part + .5) / 32.
Before the collapse: the lining goes, a tear is filled with a patch that gets skin (LOD3: drawn shut), skin under cloth steps back a little, fingers become a mitten and a thumb (hulls of the
real fingers with their weights), the lips close, the rims of neck and head keep the same points, the boot takes over the place of its sole.
Four influences only: opus_wave/see_through.py reads one set of joints and called every vertex with more of them a hole."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parents[2] / 'tools')); import build_actor_lods as b
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig_split.npz'); V, F = g['v'], g['f']
def fam(n):
    k = n.split('.')[0].split('_')[0]
    if k == 'Boot': return 'Sole' if n.endswith(('_ball', '_heel', '_sole')) else 'Cuff' + n[5] if n.endswith('_cuff') else 'Boot' + n[5]
    return 'Cord' if k in ('Cord', 'Knot', 'Loop', 'End') else 'Face' if k == 'Mouth' else k
PT = [fam(str(x)) for x in g['parts']]; VP = np.array(PT)[g['part']]
def near(names): i = np.nonzero(np.isin(VP, names))[0]; t = KDTree(len(i)); [t.insert(V[k], int(k)) for k in i]; t.balance(); return t
HEAD = ('Face', 'Hair', 'Eye'); TREE = [near([n for n in set(PT) if n not in HEAD]), near(HEAD)]; CLOTH = BVHTree.FromPolygons(V.tolist(), F[np.isin(VP[F[:, 0]], ('Vest', 'Trousers')) & (g['inner'][F].min(1) == 0)].tolist())
BUDGET = {1: dict(all=.5), 2: dict(Vest=420, Trousers=285, Skin=530, Mitt=44, Thumb=20, BootL=90, BootR=90, CuffL=64, CuffR=64, Cord=72, Face=540, Hair=360, Eye=32), 3: dict(Vest=250, Trousers=180, Skin=360, Mitt=20, Thumb=10, BootL=36, BootR=36, CuffL=44, CuffR=44, Cord=40, Face=250, Hair=155, Eye=16)}
import os, json
for k_, v_ in json.loads(os.environ.get('LOD_BUDGET') or '{}').items(): BUDGET[int(k_)].update(v_)      # trial budgets of scripts/reduce: {"3": {"Face": 200, ...}}
SHOULDER = eval(os.environ.get('SHOULDER', '{2: (.010, 0.), 3: (.018, 0.)}')); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))      # skin under the vest there: step back in m, how much dearer a collapse is
CODE = ['Vest', 'Trousers', 'Skin', 'Boot', 'Cuff', 'Cord', 'Face', 'Hair', 'Eye']      # far_maps.py reads the same list
W_ = np.unique(V.round(5), axis=0); RIM = np.array([p for p in W_ if p[2] < 1.56 and p[2] > 1.50 and any(np.abs(V[VP == 'Skin'] - p).max(1) < 2e-5) and any(np.abs(V[VP == 'Face'] - p).max(1) < 2e-5)]); RIM = RIM[np.argsort(np.arctan2(RIM[:, 1] - RIM[:, 1].mean(), RIM[:, 0]))]; print('LOD neck rim', len(RIM)); weld = b.weld_skin_seams; calls = []; GROUPS = []
VEST = BVHTree.FromPolygons(V.tolist(), F[(VP[F[:, 0]] == 'Vest') & (g['inner'][F].min(1) == 0)].tolist())
def loops_of(bm):
    """every open outline by itself, walked face by face: two that touch in one point (a tear at the hem) stay two"""
    seen = set()
    for e in [e for e in bm.edges if e.is_boundary]:
        if e in seen: continue
        l, loop = e.link_loops[0], []
        while l.edge not in seen:
            seen.add(l.edge); loop.append(l.edge); l = l.link_loop_next
            while not l.edge.is_boundary: l = l.link_loop_radial_next.link_loop_next
        yield loop
def tears(bm, level):
    for loop in list(loops_of(bm)):
        if sum(x.calc_length() for x in loop) > .36: continue
        if level == 3 or sum(x.calc_length() for x in loop) < .09: vs = {v for x in loop for v in x.verts}; c = sum((v.co for v in vs), start=Vector()) / len(vs); bmesh.ops.pointmerge(bm, verts=list(vs), merge_co=c); continue
        r = bmesh.ops.holes_fill(bm, edges=loop, sides=0)['faces']; r = bmesh.ops.triangulate(bm, faces=r)['faces'] if r else []
        for f in r: f.material_index = 7
def soften(bm, vs, n):
    for _ in range(n): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
def rim(bm, level):
    """both sides of the neck seam keep the same few points, so head and body stay closed"""
    n = len(RIM) if level == 2 else 12; k = np.unique(np.round(np.linspace(0, len(RIM), n, endpoint=False)).astype(int)); to = {i: int(k[np.abs((k - i + len(RIM) / 2) % len(RIM) - len(RIM) / 2).argmin()]) for i in range(len(RIM))}; at = {}
    for v in bm.verts:
        d = np.abs(RIM - np.array(v.co)).max(1); i = int(d.argmin())
        if d[i] < 2e-5: at[i] = v
    bmesh.ops.weld_verts(bm, targetmap={at[i]: at[j] for i, j in to.items() if i != j and i in at and j in at}); level == 2 or soften(bm, [v for v in bm.verts if np.linalg.norm(RIM - np.array(v.co), axis=1).min() < .028 and np.abs(RIM[k] - np.array(v.co)).max(1).min() > 2e-5], 4); return [RIM[j] for j in k]
def fingers(q):
    """hulls of the four fingers and of the thumb, closed, reaching into the palm"""
    dl = q.verts.layers.deform.active; out = []
    for s in 'LR':
        for n, dig in (('Mitt', '2345'), ('Thumb', '1')):
            G = {i for i, x in enumerate(GROUPS) if x.startswith(f'B_{s}_Finger') and x[10] in dig}; vs = {v for v in q.verts if sum(w for g_, w in v[dl].items() if g_ in G) > .5}; ring = {o.verts[0] if o.verts[1] is v else o.verts[1] for v in vs for o in v.link_edges} - vs; h = bmesh.new(); hd = h.verts.layers.deform.verify(); h.loops.layers.uv.new(q.loops.layers.uv.active.name)
            for v in vs | ring:
                x = h.verts.new(v.co)
                for g_, w in v[dl].items(): x[hd][g_] = w
            r = bmesh.ops.convex_hull(h, input=list(h.verts), use_existing_faces=False); bad = [v for v in h.verts if not v.link_faces]; bmesh.ops.delete(h, geom=bad, context='VERTS'); bmesh.ops.recalc_face_normals(h, faces=list(h.faces)); out.append((n, h)); bmesh.ops.delete(q, geom=[f for f in q.faces if all(v in vs for v in f.verts)], context='FACES')
    bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS')
    for loop in list(loops_of(q)):                         # the palm is closed where the fingers left, or the fist shows a hole at the wrist
        if min(abs(v.co.x) for e in loop for v in e.verts) > .46: bmesh.ops.triangulate(q, faces=bmesh.ops.holes_fill(q, edges=loop, sides=0)['faces'])
    return out
def openness():
    """share of the half sphere over each face of LOD0 that nothing covers within 25 cm (far_maps.py reads hair and face only from what one sees)"""
    t = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(0).normal(size=(96, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; X = V[F]; N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; out = np.ones(len(F))
    for i in np.nonzero(np.isin(VP[F[:, 0]], HEAD))[0]:
        c = X[i].mean(0) + N[i] * 5e-4; d = [x for x in r if x @ N[i] > .15]; out[i] = np.mean([t.ray_cast(Vector(c), Vector(x), .25)[0] is None for x in d])
    np.savez(Path(a[1]).parent / 'open.npz', centre=X.mean(1), open=out)
HOLD = {}
HEM = eval(os.environ.get('HEM', '{2: 1.22, 3: 1.22}')); BODY = BVHTree.FromPolygons(V.tolist(), F[VP[F[:, 0]] == 'Skin'].tolist())
def hem(r, level):
    """the lining gave the vest its thickness; without it the sky shows between strap and skin. The rim over the height HEM is folded down into the body, with the weights of the rim;
    fewer points inside than on the rim. Tears are left out, and the armpit, where the nearest skin is the arm."""
    q = bmesh.new(); q.from_mesh(r); dl = q.verts.layers.deform.active; n = 0; apart = .040 if level == 2 else .055
    for loop in list(loops_of(q)):
        if sum(e.calc_length() for e in loop) < .45: continue
        L = []                                             # the rim in the order of the faces' own winding, each entry one edge: its two points and its face
        for e in loop: l = e.link_loops[0]; L.append((l.vert, l.link_loop_next.vert, l.face.material_index))
        if len(L) > 1 and L[0][1] is not L[1][0]: L.reverse()
        new, last = {}, None
        for k, (a_, b_, m) in enumerate(L):
            v = a_
            if v in new: continue
            if v.co.z < HEM[level] or abs(v.co.x) > .13 and v.co.z < 1.40: new[v] = last = None; continue
            if last is not None and (last[0] - v.co).length < apart: new[v] = last[1]; continue
            p, nn, _, dist = BODY.find_nearest(v.co, .06); new[v] = last = None
            if p is None or dist < .002: continue
            x = q.verts.new(p + (p - v.co).normalized() * (.010 if level == 2 else .016) if (v.co - p).dot(nn) > 0 else v.co - nn * .012); new[v] = x; last = (v.co.copy(), x)
            for g_, w in v[dl].items(): x[dl][g_] = w
        for a_, b_, m in L:
            x, y = new.get(a_), new.get(b_)
            for t in ([(b_, a_, x)] if x and (y is x or not y) else [(b_, a_, y)] if y and not x else [(b_, a_, x), (b_, x, y)] if x and y else []): k = q.faces.new(t); k.material_index = m; k.smooth = True; n += 1
    q.to_mesh(r); q.free(); print('LOD', level, 'hem triangles', n)
def side_material(src): return src.polygons[0].material_index
def close_lips(q, level):
    for loop in list(loops_of(q)):
        c = [v.co for e in loop for v in e.verts]
        if not all(1.585 < p.z < 1.60 and p.y < -.14 for p in c): continue
        vs = list({v for e in loop for v in e.verts}); x, y, z = np.array([v.co for v in vs]).T; fy, fz = np.polyfit(x, y, 4), np.polyfit(x, z, 4); w = x.max() - x.min(); n = 6
        for v in vs: k = x.min() + round((v.co.x - x.min()) / w * n) * w / n; v.co = Vector((k, np.polyval(fy, k), np.polyval(fz, k)))      # both lips meet on one line
        bmesh.ops.remove_doubles(q, verts=vs, dist=1e-5); m = Vector((x.mean(), y.min(), z.mean())); soften(q, [v for v in q.verts if v.co.y < -.10 and ((v.co.x - m.x) / .036) ** 2 + ((v.co.z - m.z) / .015) ** 2 < 1], 3 if level == 2 else 8); print('LOD lips closed', len(vs))
def reduce(bm):
    weld(bm); calls.append(1); level = (len(calls) - 1) // 2 + 1; side = (len(calls) - 1) % 2; kd = {}; bm.faces.index_update(); src = bpy.data.meshes.new('src'); bm.to_mesh(src)      # generate() asks for level 1..3, two materials each
    for f in bm.faces:
        i = [TREE[side].find(v.co)[1] for v in f.verts]; n = [VP[k] for k in i]; n = max(sorted(set(n)), key=n.count); n = 'Mouth' if level > 1 and side == 1 and all(PT[g['part'][k]] == 'Face' and 'Mouth' in str(g['parts'][g['part'][k]]) for k in i) else n; kd.setdefault('all' if level == 1 else 'lining' if g['inner'][i].min() > 0 else n, []).append(f.index)
    bm.clear(); got = {}; todo = []
    for n, faces in kd.items():
        if n not in BUDGET[level]: continue
        q = bmesh.new(); q.from_mesh(src); q.faces.ensure_lookup_table(); keep = set(faces); bmesh.ops.delete(q, geom=[f for f in q.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS'); q.normal_update()
        if n in ('Vest', 'Trousers'): tears(q, level)
        if n in ('Trousers', 'Cord') and level > 1:            # the dark waistband showed through the coarse vest
            q.verts.index_update(); off = np.array([VEST.ray_cast(v.co - v.normal * .004, v.normal, .06)[0] is not None for v in q.verts], float); under = {v for v in q.verts if off[v.index]}
            if n == 'Cord': bmesh.ops.delete(q, geom=[f for f in q.faces if all(v in under for v in f.verts) or level == 3 and any(abs(v.co.x) > .085 or v.co.y > 0 for v in f.verts)], context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS')
            else:                                          # the step fades out towards what one sees
                nb = [[e.other_vert(v).index for e in v.link_edges] for v in q.verts]
                for _ in range(3): off = np.array([min(off[i], np.mean(off[x])) if x else off[i] for i, x in enumerate(nb)])
                for v in q.verts: v.co -= v.normal * off[v.index] * (.018 if level == 2 else .026)
        if n == 'Skin':
            for v in q.verts:
                h = CLOTH.ray_cast(v.co - v.normal * .004, v.normal, .045)
                if h[0] is not None: k = ss(1.24, 1.36, v.co.z); v.co -= v.normal * ((.010 if level == 2 else .024) * (1 - k) + SHOULDER[level][0] * k)      # at the shoulders the body stays right under the strap, or the sky shows between them
            todo += fingers(q); hold = rim(q, level)
        if n == 'Face': close_lips(q, level); hold = rim(q, level)
        if n[:4] == 'Boot':
            lo = min(v.co.z for v in q.verts)
            for v in q.verts: v.co.z = (v.co.z - lo) * .06 / (.06 - lo) if v.co.z < .06 else v.co.z
        todo.append((n, q)); HOLD[n] = hold if n in ('Skin', 'Face') and level > 1 else []
    for n, q in todo:
        me = src.copy(); q.to_mesh(me); q.free(); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); [o.vertex_groups.new(name=x) for x in GROUPS]; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .5 if level == 1 else min(1, BUDGET[level][n] / len(me.polygons)); m.use_collapse_triangulate = True; hold = np.array(HOLD.get(n) or [[9, 9, 9]])
        if level > 1 and n in ('Skin', 'Face'): w = o.vertex_groups.new(name='give'); [w.add([v.index], 0. if np.abs(hold - np.array(v.co)).max(1).min() < 2e-5 else 1. - (SHOULDER[level][1] / 1000 if n == 'Skin' and v.co.z > 1.30 and abs(v.co.x) < .27 else 0), 'REPLACE') for v in me.vertices]; m.vertex_group = 'give'; m.vertex_group_factor = 1000
        dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if n == 'Vest' and level > 1: hem(r, level)
        got[n] = got.get(n, 0) + len(r.polygons); bpy.data.objects.remove(o)
        if n in ('Skin', 'Face') and level > 1: X = np.array([v.co for v in r.vertices]); print('LOD', level, n, 'rim points kept', sum(np.abs(X - h).max(1).min() < 1e-4 for h in hold), 'of', len(hold))
        if level > 1:
            uv = r.uv_layers.active or r.uv_layers.new(name='UVMap'); name = n[:4] if n[:4] in ('Boot', 'Cuff') else 'Skin' if n in ('Mitt', 'Thumb') else n
            for p in r.polygons:
                u = (CODE.index('Skin' if p.material_index == 7 else name) + .5) / 32
                for l in p.loop_indices: uv.data[l].uv = (u, .5)
                p.material_index = side_material(src)
        bm.from_mesh(r)
    dl = bm.verts.layers.deform.active; k = len(GROUPS)
    for v in bm.verts:
        if k in v[dl]: del v[dl][k]
    print('LOD', level, got)
def hook(bm):
    if not GROUPS: GROUPS.extend(x.name for x in bpy.data.objects['Peasant'].vertex_groups)
    reduce(bm)
b.weld_skin_seams = hook; openness()
print('LOD triangles:', b.generate(Path(a[0]), Path(a[1]), 'Peasant', ratios=(.9999, .9998, .9997), max_influences=4, material_ratios={}))
