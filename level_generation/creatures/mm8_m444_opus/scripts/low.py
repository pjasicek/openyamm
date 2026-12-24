"""Step 2a: the game mesh. Parts with their own coarse version are taken as they are; jumper, trousers, boots, hands and head are thinned. What other
parts always hide is removed, openings are closed from inside. Writes work/low.blend: one object per part, material names kept, triangulated."""
import bpy, bmesh, math, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; KEEP_ = ('Jumper', 'Trousers', 'Boot.L', 'Boot.R', 'Hand.L', 'Hand.R', 'Skin', 'Eye.L', 'Eye.R')
for o in list(bpy.data.objects):
    if o.name not in KEEP_: bpy.data.objects.remove(o)
for f in ('parts', 'beard'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n.endswith('_low')]
    for o in b.objects: sc.collection.objects.link(o); o.name = o.name[:-4]
for o in bpy.data.objects:
    if o.type == 'MESH':
        for s in o.material_slots:
            n = s.material.name
            if n[-4:-3] == '.' and bpy.data.materials.get(n[:-4]): s.material = bpy.data.materials[n[:-4]]
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}; NZ = J['neck01'][0][2]
def bvh(n): o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
# --- hidden surface
exec(open(P / 'scripts/face_low.py').read()); cage(O['Skin'])
CF = np.load(P / 'work/collar_foot.npy'); an_ = np.arctan2(CF[:, 0], -(CF[:, 1] - .003)); i_ = np.argsort(an_); an_, zf_, rf_ = an_[i_], CF[i_, 2], np.hypot(CF[i_, 0], CF[i_, 1] - .003)      # where the collar's stand goes into the neck
def below(c, n): a = math.atan2(c.x, -(c.y - .003)); front = abs(a) < 1.0; z = NZ - .032 if front else float(np.interp(a, an_, zf_, period=2 * math.pi)) - .014; return c.z < z or (not front and c.z < NZ + .045 and math.hypot(c.x, c.y - .003) > float(np.interp(a, an_, rf_, period=2 * math.pi)) + .016)
cut(O['Skin'], below)
bz = np.array([v.co.z for v in O['Belt'].data.vertices]); smid = (bz.min() + bz.max()) / 2; print('belt', bz.min().round(3), bz.max().round(3))
cut(O['Jumper'], lambda c, n: c.z < smid - .006 and abs(c.x) < .25); cut(O['Trousers'], lambda c, n: c.z > smid + .010)
for s, k in (('L', 1), ('R', -1)):
    w = J['wrist.' + s][0]; e = J['lowerarm01.' + s][0]; ax = (w - e) / np.linalg.norm(w - e); cut(O[f'Hand.{s}'], lambda c, n, w=w, ax=ax: (np.array(c) - w) @ ax < -.062); cut(O['Jumper'], lambda c, n, w=w, ax=ax, k=k: c.x * k > .3 and (np.array(c) - w) @ ax > -.075)
    cut(O[f'Boot.{s}'], lambda c, n: c.z > .440 or c.z < .020)
def tuck(name, covers, depth, ramp, lim=.03, where=lambda p: True):
    T = [bvh(c) for c in covers]; me = O[name].data; me.update(); v = np.array([x.co[:] for x in me.vertices]); nn = np.array([x.normal[:] for x in me.vertices]); cov = np.array([where(q) and any(t.ray_cast(Vector(q + m * 2e-4), Vector(m), lim)[0] is not None for t in T) for q, m in zip(v, nn)])
    if not cov.any() or cov.all(): print('tuck', name, covers, int(cov.sum())); return
    u_ = v[~cov]; kd = KDTree(len(u_)); [kd.insert(q, i) for i, q in enumerate(u_)]; kd.balance(); dist = np.array([kd.find(q)[2] for q in v]); w = np.clip(dist / ramp, 0, 1) * cov; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); nb = [[e.other_vert(x).index for e in x.link_edges] for x in bm.verts]; bm.free(); mv = nn * (w * depth)[:, None]
    for _ in range(4): mv = np.array([mv[i] * .4 + mv[k].mean(0) * .6 if k else mv[i] for i, k in enumerate(nb)])
    me.vertices.foreach_set('co', (v - mv).ravel()); me.update(); print('tuck', name, covers, int(cov.sum()))

tuck('Jumper', ['Belt'], .006, .012, .05, lambda p: abs(p[0]) < .25); tuck('Trousers', ['Belt'], .006, .012, .05, lambda p: p[2] > 1.0); tuck('Jumper', ['Bandolier'], .004, .009); tuck('Jumper', ['Collar'], .005, .012)
for s in 'LR': tuck('Jumper', [f'Cuff.{s}'], .003, .010); tuck(f'Boot.{s}', ['Trousers'], .010, .015, .06)
tuck('Trousers', ['ThighStrap'], .0035, .008); tuck('Trousers', ['Pocket', 'PocketFlap'], .012, .014); tuck('Skin', ['Beard', *[f'Moustache.{m}.{s}' for m in 'abc' for s in 'LR']], .003, .010, .04); tuck('Skin', ['NeckBand'], .002, .006)
import json; J_ = json.loads((P / 'work/body_joints.json').read_text()); TIPS = {s: [J_[f'finger{f}-3.{s}'][1] for f in range(1, 6)] for s in 'LR'}
FAC = float(dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('fac', .0003))
def collapse(name, n, dens=None, sym=False):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True; m.use_symmetry = sym; m.symmetry_axis = 'X'
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = FAC; m.invert_vertex_group = False
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.remove(o.vertex_groups['dens'])
def soften(n, tips):                                       # without the nail's edges the thinned fingertip stays round
    me = O[n].data; bm = bmesh.new(); bm.from_mesh(me); vs = [v for v in bm.verts if min(np.linalg.norm(np.array(v.co) - t) for t in tips) < .013]
    for _ in range(14):
        new = [v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6 for v in vs]
        for v, c in zip(vs, new): v.co = c
    bm.to_mesh(me); bm.free()

SKIN_N = 2120; eye = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0); ez = eye[2]
def face_d(c):                                             # most triangles at eyes, nose, mouth and ears, few on neck and chest
    c = np.array(c); a_ = c * [np.sign(c[0]) or 1, 1, 1]; d = .22 + .5 * (c[2] > ez - .13) * (c[1] < -.09) + .40 * math.exp(-(np.linalg.norm(a_ - eye) / .020) ** 2) + .45 * math.exp(-(np.linalg.norm(c - [0, -.15, ez - .07]) / .028) ** 2) + .25 * float(np.clip((a_[0] - .062) / .02, 0, 1)) + .30 * math.exp(-(np.linalg.norm((a_ - [.010, -.155, ez + .020]) / [1, 1.6, 1]) / .016) ** 2); return min(d, .97) if c[2] > ez - .15 else .1
simplify(O['Skin'], SKIN_N, face_d); print('Skin tris', len(O['Skin'].data.polygons))
el, wr = J['lowerarm01.L'][0], J['wrist.L'][0]; NJ_, NT_ = 1900, 1500
collapse('Jumper', NJ_, lambda c: .30 + .45 * math.exp(-((Vector((abs(c.x), c.y, c.z)) - Vector(el)).length / .13) ** 2) + .25 * math.exp(-((abs(c.x) - .20) / .06) ** 2) + .2 * math.exp(-((c.z - 1.09) / .03) ** 2))
collapse('Trousers', NT_, lambda c: .30 + .5 * math.exp(-((c.z - .49) / .09) ** 2) + .2 * math.exp(-((c.z - .90) / .08) ** 2))
for s in 'LR':
    tips = [np.array(x) for x in TIPS[s]]; soften(f'Hand.{s}', tips); collapse(f'Hand.{s}', 680, lambda c, T=tips: .28 + .6 * max(math.exp(-(np.linalg.norm(np.array(c) - t) / .013) ** 2) for t in T)); collapse(f'Boot.{s}', 440, lambda c: .3 + .5 * (c.z < .16))
def unfold(name):                                          # triangles that the thinning turned over in a cloth fold: relax them
    me = O[name].data; n_ = 0
    for it in range(40):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if name == 'Skin' and abs(f.calc_center_median().x) > .060: continue
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary}
        if it == 0: n_ = len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    if name in ('Hair',) or name.startswith('Hand'): print('unfold', name, n_, '->', left); return
    bm = bmesh.new(); bm.from_mesh(me); k = 0              # what relaxing cannot turn back: the short edge of the folded triangle goes
    for it in range(40):
        bm.normal_update(); bad = []
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if name == 'Skin' and abs(f.calc_center_median().x) > .062: continue      # the ears are thin on purpose
            if (m.length and f.normal.dot(m.normalized()) < .1) or f.calc_area() < 2e-8: bad.append(f)
        E = [min((e for e in f.edges if not e.is_boundary), key=lambda e: e.calc_length(), default=None) for f in bad]; E = [e for e in E if e]; k = len(bad)
        if not E: break
        e = min(E, key=lambda e: e.calc_length()); bmesh.ops.pointmerge(bm, verts=list(e.verts), merge_co=(e.verts[0].co + e.verts[1].co) / 2); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); print('unfold', name, n_, '->', left, '->', k)
for n in ('Jumper', 'Trousers', 'Hand.L', 'Hand.R', 'Boot.L', 'Boot.R'): unfold(n)
# --- straps and bands lie proud of the thinned cloth
def proud(name, base, gap, lim=.03):
    t = bvh(base); me = O[name].data; n = 0
    for _ in range(2):
        for f in list(me.polygons) + list(me.edges):
            c = sum((me.vertices[i].co for i in f.vertices), Vector()) / len(f.vertices); h = t.find_nearest(c, lim)
            if h[0] is None: continue
            d = (c - h[0]).dot(h[1])
            if d < gap and (c - h[0] - h[1] * d).length < .006:
                for i in f.vertices: me.vertices[i].co += h[1] * (gap - d) * .6; n += 1
    me.update(); print('proud', name, base, n)
proud('Bandolier', 'Jumper', .0015); proud('Collar', 'Jumper', .003); proud('Collar', 'Bandolier', .0035); proud('Collar', 'Bandolier', .0035); proud('ThighStrap', 'Trousers', .0015); proud('PocketFlap', 'Pocket', .0040); proud('HangStrap', 'Trousers', .0030); proud('HangStrap', 'Trousers', .0030);
def sink(name, base, deep=.0035, lim=.02):                 # open rims go under the cloth, so that no gap shows the inside of a strap
    T = [bvh(b) for b in base]; me = O[name].data; bm = bmesh.new(); bm.from_mesh(me); vs = {v for e in bm.edges if e.is_boundary for v in e.verts}; n = 0
    for v in vs:
        h = min((q for q in (t_.find_nearest(v.co, lim) for t_ in T) if q[0] is not None), key=lambda q: q[3], default=None)
        if h is None: continue
        d = (v.co - h[0]).dot(h[1])
        if -.001 < d + deep and d > -deep: v.co -= h[1] * (d + deep); n += 1
    bm.to_mesh(me); bm.free(); me.update(); print('sink', name, n, 'of', len(vs))
sink('Bandolier', ['Jumper', 'Collar']); sink('ThighStrap', ['Trousers']); sink('HangStrap', ['Trousers', 'Belt']); sink('Pocket', ['Trousers'])
def plug(name, covers, lim=.05, back=.0, where=lambda p: True, blind=.012, fill=0):
    """Closes an opening from inside (the game draws front faces only): from every open edge of this part that lies inside the covers a strip of the
    same cloth runs outwards to the cover, facing the opening. back: how far it stays short of the cover (negative: into a cover with two sides)."""
    me = O[name].data; T = [bvh(c) for c in covers]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update(); E = [e for e in bm.edges if e.is_boundary and where((e.verts[0].co + e.verts[1].co) / 2)]; new = {}; n = 0
    vs = {v for e in E for v in e.verts}; D_ = {}
    for v in vs:
        m = v.normal.copy(); h = [t.ray_cast(v.co + m * 1e-4, m, lim) for t in T]; h = [x[3] for x in h if x[0] is not None]; D_[v] = (m, min(h) if h else None)
    for _ in range(fill):                                  # edges whose ray misses the cover: as far as their neighbours reach
        for v, d in [(v, [D_[e.other_vert(v)][1] for e in v.link_edges if e in E and D_[e.other_vert(v)][1] is not None]) for v in vs if D_[v][1] is None]: D_[v] = (D_[v][0], min(d) if d else None)
    for v in vs:
        m, d = D_[v]
        if d is None:                                      # no cover on the ray: as its neighbours along the edge
            q = [D_[e.other_vert(v)][1] for e in v.link_edges if e in E and D_[e.other_vert(v)][1] is not None]; d = sum(q) / len(q) if q else blind
        new[v] = (v.co + m * max(d - back, .0005))
    E = [e for e in E if all(D_[v][1] is not None for v in e.verts)]; new = {v: c for v, c in new.items() if any(v in e.verts for e in E)}
    made = {v: bm.verts.new(c) for v, c in new.items()}; mi = bm.faces[0].material_index if hasattr(bm.faces, 'ensure_lookup_table') and not bm.faces.ensure_lookup_table() else 0
    INW = {e: (e.link_faces[0].calc_center_median() - (e.verts[0].co + e.verts[1].co) / 2).normalized() for e in E}; ring = sum(INW.values(), Vector()) / max(1, len(E))
    for e in E:
        x, y = e.verts; inward = INW[e] + ring * 2        # the whole ring looks the same way
        for t in ((x, y, made[y]), (x, made[y], made[x])):
            q = (t[1].co - t[0].co).cross(t[2].co - t[0].co)
            if q.length < 1e-9: continue
            F_ = bm.faces.new(t if q.dot(inward) > 0 else t[::-1]); F_.material_index = mi; F_.smooth = True; n += 1
    bm.to_mesh(me); bm.free(); print('plug', name, covers, n, 'tris, covers found for', sum(1 for x in D_.values() if x[1] is not None), 'of', len(D_))

for s in 'LR':
    k_ = 1 if s == 'L' else -1; plug('Jumper', [f'Cuff.{s}'], back=.0012, where=lambda p, k=k_: p[0] * k > .36, fill=4)
def hem_floor(name, cover, where, into=.004):              # from the open hem inwards and a little up to the boot, facing down: nobody looks up the trouser leg
    me = O[name].data; T = bvh(cover); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table(); mi = bm.faces[0].material_index; E = [e for e in bm.edges if e.is_boundary and where((e.verts[0].co + e.verts[1].co) / 2)]; vs = {v for e in E for v in e.verts}; c = sum((v.co for v in vs), Vector()) / len(vs); new = {}; miss = 0
    for v in vs:
        r = Vector((c.x - v.co.x, c.y - v.co.y, 0)); l = r.length; r.normalize(); h = T.ray_cast(v.co + Vector((0, 0, .004)), r, l); miss += h[0] is None; new[v] = bm.verts.new(h[0] + r * into if h[0] else v.co + r * .03 + Vector((0, 0, .004)))
    n = 0
    for e in E:
        x, y = e.verts
        for q in ((x, y, new[y]), (x, new[y], new[x])):
            m = (q[1].co - q[0].co).cross(q[2].co - q[0].co)
            if m.length > 1e-9: F_ = bm.faces.new(q if m.z < 0 else q[::-1]); F_.material_index = mi; F_.smooth = True; n += 1
    bm.to_mesh(me); bm.free(); print('hem floor', name, cover, n, 'tris, boot missed by', miss, 'of', len(vs))
for s, k_ in (('L', 1), ('R', -1)): hem_floor('Trousers', f'Boot.{s}', lambda p, k=k_: p[2] < .55 and p[0] * k > 0)
def floor_disc(name, z, cover, r_in=0.0, n=16):            # a round floor inside the belt, facing down: whatever the hips do, nothing looks up into the vest
    me = O[name].data; t = bvh(cover); c = Vector((0, -.022, z)); bm = bmesh.new(); bm.from_mesh(me); q = [bm.verts.new(c + Vector((math.cos(a), math.sin(a), 0)) * ((t.ray_cast(c, Vector((math.cos(a), math.sin(a), 0)), .4)[3] or .15) - .001)) for a in np.arange(n) * 2 * math.pi / n]; f = bm.faces.new(q[::-1]); f.smooth = False; bm.normal_update(); print('disc', name, 'normal', f.normal[:]); bm.to_mesh(me); bm.free()
floor_disc('Belt', bz.min() + .012, 'Belt')
def deep(name, off):                                       # faces whose inside nobody can look at: no free line of sight from there, nor from the faces around
    vs, fs = [], []
    for o in O.values():
        k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[k + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, fs); g_ = math.pi * (3 - 5 ** .5); D = [Vector((math.cos(g_ * i) * math.sqrt(1 - z * z), math.sin(g_ * i) * math.sqrt(1 - z * z), z)) for i in range(240) for z in [1 - (2 * i + 1) / 240]]
    def test(bm):
        seen = set()
        for f in bm.faces:
            c = f.calc_center_median(); P_ = [c] + [c.lerp(v.co, .8) for v in f.verts]
            if any(d.dot(f.normal) < -.03 and t.ray_cast(p - f.normal * (off + 1e-4), d)[0] is None for p in P_ for d in D): seen.add(f)
        for _ in range(1): seen |= {g for f in seen for v in f.verts for g in v.link_faces}
        return seen
    return test
def lining(name, dist, off=.0015, where=lambda p: True, cull=None):     # the cloth's inside near its rims, where an open edge lets one look in
    me = O[name].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); bm.normal_update(); E = [(e.verts[0].co + e.verts[1].co) / 2 for e in bm.edges if e.is_boundary]; E = [x for x in E if where(x)]; kd = KDTree(len(E)); [kd.insert(x, i) for i, x in enumerate(E)]; kd.balance(); rim_ = {v for e in bm.edges if e.is_boundary for v in e.verts}; new = {}; n = 0; src = []; O[name]['lin_start'] = len(bm.verts); see = cull(bm) if cull else None
    for f in [f for f in bm.faces if (see is None or f in see) and kd.find(f.calc_center_median())[2] < dist]:
        for v in f.verts:
            if v not in new: src.append(v.index); new[v] = bm.verts.new(v.co - v.normal * (0 if v in rim_ else off))      # the rim itself is shared, so no gap shows there
        if bm.faces.get([new[v] for v in f.verts]): continue
        g = bm.faces.new([new[v] for v in f.verts][::-1]); g.smooth = True; g.material_index = f.material_index; n += 1
    bm.to_mesh(me); bm.free(); O[name]['lin_src'] = src; print('lining', name, n)

lining('Collar', 1.0, off=.0012, cull=deep('Collar', .0012)); eyes(O['Skin'], O)
tot = 0; SH_ = ('Belt', 'Cuff', 'Pocket', 'Collar', 'Boot', 'Buckle', 'Tongue', 'Case', 'Box', 'Hip', 'Sheath', 'Bandolier', 'ThighStrap', 'HangStrap', 'Shirt')
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if n.startswith(SH_): o.data.set_sharp_from_angle(angle=math.radians(62))
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
