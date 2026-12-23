"""Step 2a: the game mesh. Lofts keep chosen rows and columns, the rest is thinned by quadric collapse; what other parts always hide is removed.
Writes work/low.blend: one object per part, triangulated."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; JB = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
for s in 'LR':                                             # the plait's simple outline stands for the plait
    bpy.data.objects.remove(bpy.data.objects[f'Braid.{s}']); bpy.data.objects[f'BraidSrc.{s}'].name = f'Braid.{s}'
for n in [o.name for o in bpy.data.objects if 'rivets' in o.name]: bpy.data.objects.remove(bpy.data.objects[n])
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
_h = (P / 'scripts/helpers.py').read_text(); exec(_h[_h.index('YC = '):_h.index('def bump')]); exec((P / 'scripts/eyelid.py').read_text())      # outline of the armour; eyelids
def sleeve(c): return np.hypot(c.x, c.y - YC) > np.hypot(*(trunk(min(max(c.z, .42), 1.07), .001, [math.atan2(c.y - YC, c.x)])[0, :2] - [0, YC])) and .74 < c.z < .96 and abs(c.x) > .10
def bvh(n): o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
B = {n: bvh(n) for n in ('Plate_front', 'Plate_back', 'Helm', 'Beard', 'Collar', 'Pauldron.L', 'Pauldron.R', 'Hair', 'Helm_rim', 'Mail')}
def cut(n, drop):
    o = O[n]; bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    isl, seen = [], set()
    for x in bm.faces:                                     # crumbs left by the cut
        if x in seen: continue
        st, c = [x], []; seen.add(x)
        while st:
            y = st.pop(); c.append(y)
            for e in y.edges:
                for z in e.link_faces:
                    if z not in seen: seen.add(z); st.append(z)
        isl.append(c)
    for c in isl:
        if len(c) < .02 * len(bm.faces): bmesh.ops.delete(bm, geom=c, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def under(names, c, n, lim): return any(B[x].ray_cast(c + n * .0005, n, lim)[0] is not None for x in names)
def border(n):                                             # points of an open or folded plate's edge
    o = O[n]; R, S = o['grid'][:2]; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); return np.concatenate([v[1], v[-2], v[:, 1], v[:, -2]])
eb = np.concatenate([border('Plate_front'), border('Plate_back')])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
bm = bmesh.new(); bm.from_mesh(O['Mail'].data)          # the shirt runs on under the collar to |x| .097 and ends there in straight cuts, so that no torn edge shows when an arm goes up
for co, no in (((0, 0, 1.014), (0, 0, 1)), ((.097, 0, 0), (1, 0, 0)), ((-.097, 0, 0), (1, 0, 0))): f_ = [f for f in bm.faces if f.calc_center_median().z > .99]; bmesh.ops.bisect_plane(bm, geom=f_ + list({e for f in f_ for e in f.edges}) + list({v for f in f_ for v in f.verts}), plane_co=co, plane_no=no, dist=1e-5)
for v in bm.verts: v.co.z -= .003 * float(ss(1.028, 1.040, v.co.z))
bm.to_mesh(O['Mail'].data); bm.free()
cut('Mail', lambda c, n: c.z < .698 or c.z > 1.060 or (abs(c.x) < .19 and not sleeve(c) and under(['Plate_front', 'Plate_back'], c, n, .040) and np.linalg.norm(eb - np.array(c), axis=1).min() > .044) or (c.z > 1.014 and abs(c.x) < .097))
rim = lambda y: 1.1985 - .215 * (y + .190); gv = lambda n, U: np.array([v.co[:] for v in O[n].data.vertices])[:O[n]['grid'][0] * O[n]['grid'][1]].reshape(O[n]['grid'][0], -1, 3)[:, :U]; _b, _h = gv('Beard', O['Beard']['front']), gv('Hair', 150); hb = np.concatenate([_b[0], _b[:70, 0], _b[:70, -1], _h[:60, 0], _h[:60, -1]])
cut('Skin', lambda c, n: c.z > rim(c.y) + .013 or c.z < 1.050 or (c.y < -.045 and under(['Beard'], c, n, .06) and np.linalg.norm(hb - np.array(c), axis=1).min() > .012) or (under(['Hair'], c, n, .06) and c.y > .008 and np.linalg.norm(hb - np.array(c), axis=1).min() > .012))
def unseen(name, rays=48):                                 # mouth, nostrils and lids: whole cavities that no ray leaves
    o = O[name]; t = bvh(name); g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; D_ = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
    def hid(c, n):
        k = 0
        for d in D_:
            if d.dot(n) > .1 and t.ray_cast(c + n * 2e-4, d, .25)[0] is None:
                k += 1
                if k > 1: return False
        return True
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); H = {f.index for f in bm.faces if hid(f.calc_center_median(), f.normal)}; drop = []
    while H:
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for q in e.link_faces:
                    if q.index in H: H.discard(q.index); st.append(q.index)
        c = np.mean([bm.faces[i].calc_center_median()[:] for i in comp], 0)
        print('LOW cavity', len(comp), np.round(c, 3)) if len(comp) > 60 else None
        if len(comp) > 150 and c[1] < -.05 and c[2] < 1.16: drop += comp      # mouth and the sheet behind the nose
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
HS = bvh('Skin'); _m = O['Skin'].data.copy(); O_HS = _m.vertices
bm = bmesh.new(); bm.from_mesh(O['Mail'].data); lay = bm.verts.layers.int['roll']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v[lay] for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(O['Mail'].data); bm.free()
# --- thinning
def idx(v, n, closed, axis, want=None, sharp=.6):
    """n rows or columns where the outline bends most."""
    N = v.shape[axis]
    if want is not None: return np.unique(np.clip(np.asarray(want).round().astype(int), 0, N - 1))
    w = np.moveaxis(v, axis, 0); d = np.linalg.norm(np.roll(w, -1, 0) - w, axis=2); t = (np.roll(w, -1, 0) - w) / (d[..., None] + 1e-12); b = np.linalg.norm(t - np.roll(t, 1, 0), axis=2)
    if not closed: d[-1] = 0; b[0] = 0; b[-1] = 0
    d, b = d.mean(1), b.mean(1); q = b / (b.sum() + 1e-9) * sharp + d / d.sum() * (1 - sharp); cw = np.r_[0, np.cumsum(q)[:-1]]
    if closed: return np.unique([np.argmin(abs(cw - x)) for x in np.arange(n) / n * cw[-1] * (N / (N - 1))])
    r = [np.argmin(abs(cw - x)) for x in np.arange(n) / (n - 1) * cw[-1]]; r[0] = 0; r[-1] = N - 1; return np.unique(r)
def rows(name, R2, S2, wantr=None, wants=None, sharp=.6):
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); q = v[idx(v, R2, cv, 0, wantr, sharp)][:, idx(v, S2, cu, 1, wants, sharp)]; R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu else S - 1): f.append((r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s))
    if c0: f.append(tuple(range(S))[::-1])
    if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    old = O[name].data; hv = np.array([x.co[:] for x in old.vertices]); T = BVHTree.FromPolygons([x.co[:] for x in old.vertices], [p.vertices[:] for p in old.polygons]); me = bpy.data.meshes.new(name + '_low'); me.from_pydata(vv, [], f); me.materials.append(old.materials[0]); o.data = me; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bm.normal_update()
    a = b = 0                                              # same side out as the detailed surface
    for x in bm.faces:
        h = T.find_nearest(x.calc_center_median()); a += x.calc_area() * (1 if h[1].dot(x.normal) > 0 else -1)
    if a < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
def collapse(name, n, dens=None, fac=.0004):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        o.vertex_groups.clear(); g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.clear()
def sleeve_edge():
    """The hem of the mail sleeve: the cut brought to one plane and one smooth outline, then turned in."""
    bm = bmesh.new(); bm.from_mesh(O['Mail'].data)
    for s, k in (('.L', 1), ('.R', -1)):
        sh, e = JB['upperarm01' + s][0], JB['lowerarm01' + s][0]; ln = np.linalg.norm(e - sh); d = (e - sh) / ln; es = [x for x in bm.edges if x.is_boundary and all((np.array(q.co) - sh) @ d / ln > .54 and q.co.x * k > .19 for q in x.verts)]; vs = sorted({q for x in es for q in x.verts}, key=lambda q: q.index); p = np.array([q.co[:] for q in vs]) - sh; h = p @ d; r = p - np.outer(h, d); ax_ = np.cross(d, (0, 1, 0)); ax_ /= np.linalg.norm(ax_); ay = np.cross(d, ax_); c0 = r.mean(0); a = np.arctan2((r - c0) @ ay, (r - c0) @ ax_); l = np.linalg.norm(r - c0, axis=1)
        M = np.stack([np.ones_like(a)] + [f(m * a) for m in (1, 2, 3) for f in (np.cos, np.sin)], 1); l2 = M @ np.linalg.lstsq(M, l, rcond=None)[0]; print('LOW sleeve hem', s, len(vs), 'points, moved along mm', round(float(np.ptp(h)) * 1000, 1), 'out mm', round(float(np.abs(l2 - l).max()) * 1000, 1)); u = np.outer(np.cos(a), ax_) + np.outer(np.sin(a), ay); at = {v: i for i, v in enumerate(vs)}; ref = {}
        for v in vs: i = at[v]; v.co = Vector(sh + d * ln * .600 + c0 + u[i] * (l2[i] + .002)); ref[v] = i
        for dr, da in ((-.0065, .0012), (-.019, -.012)):
            g_ = bmesh.ops.extrude_edge_only(bm, edges=es); nv = [x for x in g_['geom'] if isinstance(x, bmesh.types.BMVert)]; es = [x for x in g_['geom'] if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
            for v in nv: q = np.array(v.co) - sh - d * ln * .600 - c0; i = int(np.argmin(np.abs(np.angle(np.exp(1j * (a - math.atan2(q @ ay, q @ ax_))))))); v.co = Vector(sh + d * (ln * .600 + da) + c0 + u[i] * (l2[i] + .002 + dr))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(O['Mail'].data); bm.free()
def lay_on(name, on, high, edges=False):
    """Rows of a strand (7 columns, the fourth is its back) laid on the low meshes under it: high[row] = how far its two crests stand out, negative = sunk in."""
    o = O[name]; T = [bvh(x) for x in on]; v = np.array([x.co[:] for x in o.data.vertices]); pr = (.80, 1., 0, None, 0, 1., .94)
    for r, m in enumerate(high):
        if m is None: continue
        q_ = v[r * 7:r * 7 + 7]; q_[:, [0, 2]] = q_[:, [0, 2]].mean(0) + (q_[:, [0, 2]] - q_[:, [0, 2]].mean(0)) * (1, 1, 1, 1, 1, 1, .96, .90, .80)[r]
        for c in ((2, 3, 4) if edges else range(7)):
            x = v[r * 7 + c]; g_ = ((0, 0), (.006, 0), (-.006, 0), (0, .007), (0, -.007)) if m > 0 and pr[c] else ((0, 0),); h = [t.ray_cast(Vector((x[0] + a_, -.5, x[2] + b_)), Vector((0, 1, 0)))[0] for t in T for a_, b_ in g_]; y = min(q.y for q in h if q); x[1] = y + (.008 if pr[c] is None else .0036) if not pr[c] else y - (m * pr[c] if m > 0 else m - .001 * (pr[c] < 0))
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
def face_d(c):
    d = .12 + .55 * (c.y < -.085) * (abs(c.x) < .062); a = abs(c.x); d += .75 * math.exp(-(math.hypot(a - .032, (c.z - 1.160) * 1.5) / .019) ** 2) + .45 * math.exp(-((c.z - 1.1668 - .30 * (a - .010)) / .007) ** 2) * (a < .052) + .60 * math.exp(-(math.hypot(a - .040, c.z - 1.128) / .024) ** 2) + .35 * math.exp(-(math.hypot(a, c.z - 1.122) / .020) ** 2) + .25 * math.exp(-(math.hypot(a / 2, c.z - 1.092) / .012) ** 2); return .05 + .85 * min(d, 1.02)
cut('Skin', lambda c, n: inside(c, 1, 1.002) or inside(c, -1, 1.002)); collapse('Skin', 1150, face_d); bm = bmesh.new(); bm.from_mesh(O['Skin'].data)
for s, k in (('L', 1), ('R', -1)):                         # the lids by hand: 14 points round the eye, four rings, the corners kept
    K = 14; want = [2 * math.pi * i / K for i in range(K)]; near = {}; tm = {}
    for w_ in want:                                        # a point of the cut for every wanted angle
        vs = loop(bm, k); an = [angle(q.co, k) for q in vs]; dl = [abs((x - w_ + math.pi) % (2 * math.pi) - math.pi) for x in an]
        if min(dl) > math.pi / K * .5:
            i = max((i for i in range(len(vs))), key=lambda i: an[i] if an[i] <= w_ else an[i] - 9); q0, q1 = vs[i], vs[(i + 1) % len(vs)]; e_ = bm.edges.get((q0, q1)); assert e_, 'no edge'; sp = (an[(i + 1) % len(vs)] - an[i]) % (2 * math.pi); bmesh.utils.edge_split(e_, q0, float(np.clip(((w_ - an[i]) % (2 * math.pi)) / sp, .05, .95)))
    vs = loop(bm, k)
    for q in vs: near.setdefault(min(range(K), key=lambda i: abs((angle(q.co, k) - want[i] + math.pi) % (2 * math.pi) - math.pi)), []).append(q)
    assert len(near) == K, (s, len(vs), sorted(near))
    for i, qs in near.items():
        x, z = edge(want[i]); h = HS.ray_cast(Vector((x * k * 1.0 + k * .0004 * math.cos(want[i]), -.5, z + .0004 * math.sin(want[i]))), Vector((0, 1, 0)))[0]
        for q in qs: q.co = Vector((x * k, h.y, z)); tm[q] = qs[0]
    bmesh.ops.weld_verts(bm, targetmap={a_: b_ for a_, b_ in tm.items() if a_ is not b_}); vs = loop(bm, k); print('LOW lids', s, 'loop', len(vs)); patch(bm, k, vs, KEYS[:-1], sink=.0008)
    vv, f, m_ = eyeball(k, [PUPIL, IRIS, .0143], 10); old = O[f'Eye.{s}'].data; e_ = bpy.data.meshes.new(f'Eye.{s}'); e_.from_pydata([tuple(map(float, q)) for q in vv], [], f); [e_.materials.append(x) for x in old.materials]; e_.polygons.foreach_set('material_index', m_); O[f'Eye.{s}'].data = e_
bm.to_mesh(O['Skin'].data); bm.free()
for s in 'LR':
    collapse(f'Hand.{s}', 650 if s == 'R' else 560); collapse(f'Arm.{s}', 200); rows(f'Moustache.{s}', 10, 7, [0, 7, 17, 28, 38, 48, 58, 68, 79], [2, 7, 14, 28, 42, 49, 53]); rows(f'Pauldron.{s}', 0, 0, [8, 32, 54, 69, 74, 79, 83, 84, 86], np.arange(16) * 6); rows(f'Horn.{s}', 9, 8, sharp=.35); rows(f'Horn_ring.{s}', 5, 10, [1, 6, 23, 29]); rows(f'Braid.{s}', 0, 0, O[f'Braid.{s}']['turns'], [0, 5, 10, 14, 19]); rows(f'Bead.{s}', 6, 7, [2, 7, 20, 33, 39]); collapse(f'Tuft.{s}', 60)
    rows(f'Bracer.{s}', 2, 12, [0, 1, 2, 31, 32, 33], np.arange(12) * 6); rows(f'Bracer_top.{s}', 5, 12, [0, 5, 16, 29], np.arange(12) * 6); rows(f'Bracer_low.{s}', 5, 12, [0, 5, 16, 29], np.arange(12) * 6);
    e_ = list(O[f'Boot.{s}_foot']['edges']); R_ = O[f'Boot.{s}_foot']['grid'][0]; rows(f'Boot.{s}', 0, 0, [2, 22, 38, 50, 60, 66, 70, 71, 73], [0, 7, 13, 18, 23, 29, 36, 45, 54, 63]); rows(f'Boot.{s}_rim', 6, 14, [0, 8, 18, 29, 40], np.arange(14) * 72 / 14)
    rows(f'Boot.{s}_foot', 0, 0, [0, 4, 12, 26] + [x + d for x in e_ for d in (0, 1)] + [R_ - 12, R_ - 5, R_ - 1], [2, 8, 14, 20, 26, 31, 36, 48, 53]); rows(f'Boot.{s}_sole', 0, 0, [0, 3, 5], [0, 3, 9, 17, 27, 36, 42, 47, 48, 53, 59, 68, 78, 86, 92, 95])
    for j in (0, 1): rows(f'Strap{j}.{s}', 6, 4)
legs = lambda c: .12 + .7 * math.exp(-((c.z - .41) / .055) ** 2); cut('Legs', lambda c, n: c.z < .312); collapse('Legs', 300, legs); collapse('Breeches', 190)
collapse('Mail', 660, lambda c: .3 + .4 * (abs(c.x) > .16)); sleeve_edge()
qc = lambda q: np.r_[0, 1 + 48 * (1 + np.r_[-np.array(q)[::-1], 0, np.array(q)]), 98]; rows('Plate_front', 0, 0, [0, 1, 3, 6, 9, 13, 16, 20, 24, 27, 31, 36, 42, 48, 56, 70, 84], qc([.17, .32, .44, .60, .78, .93, 1])); rows('Plate_back', 0, 0, [0, 1, 3, 7, 22, 33, 39, 47, 56, 70, 84], qc([.10, .22, .42, .66, .92, 1])); rows('Collar', 0, 0, [1, 3, 8, 15, 22, 31, 41, 51, 61, 68, 74], np.arange(22) * 8); rows('Helm', 7, 0, wants=np.arange(20) * 6.4, sharp=.2); rows('Helm_rim', 0, 0, [0, 2, 9, 17, 26, 33, 35], np.arange(20) * 6.4); rows('Spike_ring', 0, 0, [0, 2, 4, 7], np.arange(10) * 4); rows('Spike', 3, 8)
U_, K_ = O['Beard']['front'], O['Beard']['lock']; c = [x for l_, q_ in enumerate(((0, .32, .62), (0, .26, .55, .80), (0, .24, .50, .76), (0, .22, .46, .74), (0, .38, .70))) for x in (l_ + np.array(q_)) * K_] + [U_ - 1]; bk = [(l_ + x) * K_ for l_, x in ((4, .38), (4, 0), (3, .46), (3, 0), (2, .50), (2, 0), (1, .55), (1, 0), (0, .62))]
rows('Beard', 0, 0, [0, 8, 18, 30, 44, 60, 78, 97, 116, 134, 150, 161, 169], np.r_[c, 2 * U_ - 1 - np.array(bk)]); [lay_on(f'Moustache.{t_}', ('Beard', 'Skin'), [None, None, .0095, .0090, .0080, .0052, .0018, -.0025, -.0060]) for t_ in 'LR']
def beard_under():                                       # no ridge of the beard comes through the upper two thirds of the moustache
    me = O['Beard'].data; T = [bvh(f'Moustache.{t}') for t in 'LR']; n_ = 0
    for it in range(6):
        up = {}
        for ids in [(v.index,) for v in me.vertices] + [tuple(e.vertices) for e in me.edges]:
            for q in ((.5,) if len(ids) < 2 else (.25, .5, .75)):
                c = me.vertices[ids[0]].co.lerp(me.vertices[ids[-1]].co, q)
                if not 1.040 < c.z < 1.100 or c.y > -.12: continue
                for t in T:
                    h = t.ray_cast(Vector((c.x, -.5, c.z)), Vector((0, 1, 0)))[0]
                    if h and c.y < h.y + .0015 and h.y < c.y + .012:
                        for i in ids: up[i] = max(up.get(i, 0), h.y + .0025 - c.y)
        for i, a_ in up.items(): me.vertices[i].co.y += min(a_, .006)
        n_ += len(up)
        if not up: break
    print('LOW beard points under the moustache', n_, 'rounds', it + 1)
beard_under(); [lay_on(f'Moustache.{t_}', ('Beard', 'Skin'), [None, .01, .01, .01, .01, .01, .01, .01, None], True) for t_ in 'LR']      # its edges back into the beard
c = np.arange(13) * 149 / 12; rows('Hair', 7, 0, [0, 14, 30, 48, 64, 78, 89], np.r_[c, 150 + 149 - c[::-1]])
rows('Belt', 4, 18, [0, 2, 5, 7]); rows('Buckle', 0, 5, [0, 1, 2, 3, 4, 5, 6, 7]); collapse('Buckle_pin', 14); collapse('Belt_loop', 16)
rows('Mailskirt', 0, 0, [6, 13, 26, 39, 42], np.arange(36) * 5); rows('Rags', 0, 0, [0, 13, 25, 26, 29, 30], np.arange(48) * 4)
def unfold(name):
    me = O[name].data; n_ = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary and not (name == 'Mail' and .79 < v.co.z < .97 and .14 < abs(v.co.x) < .225) and not (name == 'Skin' and any(inside(v.co, k, 1.1) for k in (1, -1)))}      # armpit and lids are folds on purpose
        if it == 0: n_ = len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
def flip_cheeks():                                       # every edge of the cheeks runs along the detailed face, else it prints a long streak
    bm = bmesh.new(); bm.from_mesh(O['Skin'].data); bmesh.ops.triangulate(bm, faces=bm.faces); n_ = 0
    off = lambda p, q: sum(HS.find_nearest(p.lerp(q, t))[3] for t in (.25, .5, .75))
    for it in range(6):
        k_ = 0
        for e in list(bm.edges):
            if not e.is_valid or not e.is_manifold: continue
            m = (e.verts[0].co + e.verts[1].co) / 2
            if not (abs(m.x) < .075 and 1.085 < m.z < 1.190 and m.y < -.055) or any(inside(v.co, k, 1.30) for v in e.verts for k in (1, -1)): continue
            a, b = [next(v for v in f.verts if v not in e.verts) for f in e.link_faces]
            if bm.edges.get((a, b)): continue
            p, q = e.verts; now, new = off(p.co, q.co), off(a.co, b.co); N0 = e.link_faces[0].normal + e.link_faces[1].normal
            t1, t2 = (p.co - a.co).cross(b.co - a.co), (b.co - a.co).cross(q.co - a.co); asp = lambda *t: min(((t[1] - t[0]).cross(t[2] - t[0])).length / max((t[i] - t[j]).length for i, j in ((0, 1), (1, 2), (2, 0))) ** 2 for t in [t])
            if t1.dot(t2) <= 0: continue
            o0 = min(asp(p.co, q.co, a.co), asp(p.co, q.co, b.co)); o1 = min(asp(a.co, b.co, p.co), asp(a.co, b.co, q.co))
            if new + .0012 * (o0 - o1) < now - 1e-4 and o1 > .10:
                r = bmesh.utils.edge_rotate(e, True)
                if r: k_ += 1; bm.normal_update()
        n_ += k_
        if not k_: break
    print('LOW cheek edges turned', n_); bm.to_mesh(O['Skin'].data); bm.free()
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def settle_neck():                                         # nape hair on the collar, the neck's lower edge inside it
    t = bvh('Collar'); o = O['Hair']; q0 = Vector((0, -.005, .900))
    for x in o.data.vertices:
        d = (x.co - q0); l = d.length; d.normalize(); h = t.ray_cast(q0 + d * .5, -d, .5)
        if h[0] and .5 - h[3] + .0015 > l and x.co.z < 1.085: x.co = q0 + d * (.5 - h[3] + .0015)
    me = O['Collar'].data; T = [bvh(n) for n in ('Pauldron.L', 'Pauldron.R', 'Mail', 'Plate_front', 'Plate_back')]; n_ = 0      # the cloth lies on plates and mail with its edges and faces too; its first row is the turned-in hem
    for it in range(8):
        up = {}
        for ids in [tuple(p.vertices) for p in me.polygons] + [tuple(e.vertices) for e in me.edges] + [(i,) for i in range(len(me.vertices))]:
            if min(ids) < 22: continue
            c = sum((me.vertices[i].co for i in ids), Vector()) / len(ids); d = c - q0; l = d.length; d.normalize()
            for t_ in T:
                h = t_.ray_cast(q0 + d * .5, -d, .5)
                if h[0] and h[0].z < 1.07 and .5 - h[3] + .004 > l + 1e-4:
                    for i in ids: up[i] = max(up.get(i, 0), .5 - h[3] + .004 - l)
        for i, a_ in up.items(): d = me.vertices[i].co - q0; me.vertices[i].co += d.normalized() * min(a_, .02)
        n_ += len(up)
        if not up: break
    print('LOW collar points lifted', n_, 'rounds', it + 1)
    for x in O['Skin'].data.vertices:
        k = ss(1.085, 1.058, x.co.z) * ss(.055, .085, abs(x.co.x)) * .11; x.co.x *= 1 - k
settle_neck()
for n in ('Mail', 'Collar', 'Skin', 'Hand.L', 'Hand.R'): unfold(n)
flip_cheeks()
def face_normals():                                      # the face takes the soft normals of the detailed one: no shading streaks across its few triangles
    me = O['Skin'].data; q = np.array([v.co[:] for v in O_HS]); fn = np.array([v.normal[:] for v in O_HS]); out = []
    for v in me.vertices:
        c = np.array(v.co)
        if not (c[1] < -.02 and 1.085 < c[2] < 1.215) or any(inside(v.co, k, 1.25) for k in (1, -1)): out.append((0, 0, 0)); continue
        w = np.exp(-(((q - c) ** 2).sum(1)) / .0070 ** 2); m = (w[:, None] * fn).sum(0); out.append(tuple(m / (np.linalg.norm(m) + 1e-12)))
    a = me.attributes.new('face_n', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array(out, 'f4').ravel())
face_normals()
import json as _j
_g = {k: np.array(v) for k, v in _j.loads((P / 'work/grip.json').read_text()).items()}; _a = _g['axis'] / np.linalg.norm(_g['axis']); o = bpy.data.objects['Hand.R']; v = np.array([x.co[:] for x in o.data.vertices])
for _ in range(6):                                       # corners and face middles stay on the shaft's surface (19.8 mm at the socket)
    F_ = np.array([p.vertices[:] for p in o.data.polygons]); q = np.concatenate([v, v[F_].mean(1), (v[F_] + v[F_[:, [1, 2, 0]]]).reshape(-1, 3) / 2]); own = [np.arange(len(v))[:, None], F_, np.stack([F_, F_[:, [1, 2, 0]]], -1).reshape(-1, 2)]; mv = np.zeros_like(v); cnt = 0
    for q_, id_ in zip((v, v[F_].mean(1), ((v[F_] + v[F_[:, [1, 2, 0]]]) / 2).reshape(-1, 3)), own):
        d = q_ - _g['centre']; h_ = d @ _a; r_ = d - np.outer(h_, _a); l_ = np.linalg.norm(r_, axis=1); need = np.where(np.abs(h_) < .11, np.maximum(0, .0200 - l_), 0); cnt += int((need > .0005).sum()); s_ = r_ / np.maximum(l_, 1e-6)[:, None] * need[:, None]
        for c_ in range(id_.shape[1]): m_ = np.linalg.norm(s_, axis=1) > np.linalg.norm(mv[id_[:, c_]], axis=1); mv[id_[m_, c_]] = s_[m_]
    v = v + mv
    print('GRIP low round', _, 'points inside', cnt, 'moved up to mm', round(float(np.linalg.norm(mv, axis=1).max()) * 1000, 2))
o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0 if n == 'Skin' else p.material_index
    if n not in ('Skin', 'Hand.L', 'Hand.R', 'Arm.L', 'Arm.R', 'Legs', 'Mail', 'Breeches', 'Collar') and n.split('.')[0] not in ('Braid', 'Beard', 'Hair', 'Tuft', 'Moustache', 'Horn'): o.data.set_sharp_from_angle(angle=math.radians({'Pauldron': 36, 'Boot': 58, 'Plate_front': 50, 'Plate_back': 50, 'Strap0': 35, 'Strap1': 35}.get(n.split('.')[0], 62)))
    if n.split('.')[0] in ('Plate_front', 'Plate_back', 'Beard', 'Moustache'):      # furrows between muscles and locks stay furrows in the shading
        bm = bmesh.new(); bm.from_mesh(o.data); lim = math.radians(22 if n[0] == 'P' else 26)
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle_signed(0) < -lim and (n[0] == 'P' and min(q.co.z for q in e.verts) > .800 or n[0] != 'P' and max(q.co.z for q in e.verts) < 1.06): e.smooth = False
        bm.to_mesh(o.data); bm.free()
    if n == 'Skin': a = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.attributes['face_n'].data.foreach_get('vector', a); o.data.normals_split_custom_set_from_vertices(a.reshape(-1, 3).tolist())
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
