"""Step 2a: the game mesh. Hidden surface goes (rays from every direction, a margin stays), grids are thinned by their own rows, the rest by quadric
collapse with more triangles where she bends or is looked at. Details that only the normal map carries (laces, studs, bands) are dropped. Writes work/low.blend."""
import bpy, bmesh, math, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]; J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith(('Lace', 'Eye_', 'Bow', 'Stud', 'Quiver_', 'Buckle_pin')): bpy.data.objects.remove(o)
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
B = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}; q = lambda n, k: int(B.get(n, k))
def only(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
def rows(name, R2, S2):
    """Thins a lofted part: R2 a count or a list of rows, S2 columns chosen where the section bends."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3)
    ri = np.array(R2) if not isinstance(R2, int) else np.unique(np.linspace(0, R if cv else R - 1, R2 + (1 if cv else 0)).round().astype(int)); ri = ri[ri < R]
    d = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).mean(0); t = np.roll(v, -1, 1) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0); w_ = b / b.sum() * .5 + d / d.sum() * .5; cw = np.cumsum(w_) - w_[0]
    si = np.array(S2) if not isinstance(S2, int) else np.arange(S) if S2 >= S else np.unique([np.argmin(abs(cw - q)) for q in np.arange(S2) / S2 * cw[-1] * (1 if cu else S2 / (S2 - 1))]); q = v[ri][:, si]; R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu else S - 1): f.append((r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s))
    if c0: f.append(tuple(range(S))[::-1])
    if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(vv, [], f); me.materials.append(o.data.materials[0]); o.data = me; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return si
def collapse(name, n, dens=None, fac=.0003):
    o = O[name]; only(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True; m.use_symmetry = name in ('Skin', 'Bodice', 'Trousers'); m.symmetry_axis = 'X'
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(np.array(v.co)), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
# --- lofts straight to their final rows
SI_ = {}
for s in 'LR':
    SI = rows(f'Sleeve.{s}', [0, 11, 22, 32, 42, 51, 59, 66, 71, 73], 20); SI_[s] = SI; rows('Shirt.' + s, [4, 9, 14, 19, 23], SI); rows(f'Frill.{s}', [2, 6, 9, 11, 13, 16], 20); rows(f'Cap.{s}', 9, 10)
rows('Strap', [0, 2, 6, 8], 32); rows('Choker', [0, 2, 4, 6], 22); rows('Bracer', [0, 2, 13, 24, 26], 14); rows('Quiver', [1, 3, 6, 18, 31, 33, 36, 39, 42], 14)
for i in range(7):
    rows(f'Shaft_{i}', [0, 5], 4); rows(f'Nock_{i}', [0, 2], 3)
    for j in range(3): o = O[f'Vane_{i}_{j}']; v = np.array([x.co[:] for x in o.data.vertices]).reshape(6, 14, 3); a = [0, 6, 12, 13]; up = v[2][a] * .5 + v[3][a] * .5; lo = v[0][a] * .5 + v[5][a] * .5; me = bpy.data.meshes.new('v'); me.from_pydata([*map(tuple, lo), *map(tuple, up)], [], [(k, k + 1, k + 5, k + 4) for k in range(3)] + [(k + 4, k + 5, k + 1, k) for k in range(3)]); me.materials.append(o.data.materials[0]); o.data = me
hb_ = O['Bodice'].data; hv_ = np.array([v.co[:] for v in hb_.vertices]); ek_ = {}
for p in hb_.polygons:
    for k in p.edge_keys: ek_.setdefault(k, []).append(p.material_index)
bl_ = [k for k, m in ek_.items() if len(set(m)) > 1]; bp_ = (hv_[[k[0] for k in bl_]] + hv_[[k[1] for k in bl_]]) / 2; TB = KDTree(len(bp_)); [TB.insert(x, i) for i, x in enumerate(bp_)]; TB.balance(); HT = BVHTree.FromPolygons(hv_.tolist(), [p.vertices[:] for p in hb_.polygons]); HM = [p.material_index for p in hb_.polygons]; print('trim border', len(bl_))
def trim_f(p):                                              # signed distance to the border between leather and trim on the detailed bodice, inside the trim positive
    n = TB.find_n(p, 6); return float(np.mean([x[2] for x in n[:2]])) * (1 if HM[HT.find_nearest(p)[2]] == 1 else -1)
def trim_loop(o):
    """The trim ends on an edge loop: corners near the border move onto it, longer edges are cut there."""
    bm = bmesh.new(); bm.from_mesh(o.data); F_ = {v: trim_f(v.co) for v in bm.verts}; n0 = len(bm.faces)
    for v in list(bm.verts):
        l_ = min((e.calc_length() for e in v.link_edges), default=0)
        if 0 < abs(F_[v]) < min(.0045, .3 * l_) and not v.is_boundary:
            q_ = TB.find(v.co)[0]; h_ = HT.find_nearest(q_)[0]; v.co = h_; F_[v] = 0.
    for e in list(bm.edges):
        a, b = e.verts
        if F_[a] * F_[b] < 0 and abs(F_[a]) > 1e-9 and abs(F_[b]) > 1e-9: t = F_[a] / (F_[a] - F_[b]); _, v = bmesh.utils.edge_split(e, a, t); F_[v] = 0.
    bmesh.ops.connect_verts(bm, verts=[v for v in bm.verts if F_[v] == 0.]); bmesh.ops.triangulate(bm, faces=bm.faces)
    for f in bm.faces: w = [F_[v] for v in f.verts]; f.material_index = 1 if sum(w) > 0 or (max(map(abs, w)) == 0 and trim_f(f.calc_center_median()) > 0) else 0
    print('trim loop', n0, '->', len(bm.faces)); bm.to_mesh(o.data); bm.free()
kn = J['lowerleg01.L'][0]; el = J['lowerarm01.L'][0]; eye = {s: J['eye.' + s][0] for s in 'LR'}
def loop_of(E_):
    """Boundary edges in a ring, as a list of corners."""
    e = next(iter(E_)); H = [e.verts[0], e.verts[1]]
    while True:
        e = next((x for x in H[-1].link_edges if x in E_ and x.other_vert(H[-1]) is not H[-2]), None); v = e.other_vert(H[-1])
        if v is H[0]: return H
        H.append(v)
def sew(bm, H, A, ang):                                     # two loops round the same middle, joined by the shorter diagonal
    un = lambda x: np.unwrap([ang(v) for v in x]); A = A[::-1] if un(A + A[:1])[-1] < un(A + A[:1])[0] else list(A); H = H[::-1] if un(H + H[:1])[-1] < un(H + H[:1])[0] else list(H)
    k0 = min(range(len(H)), key=lambda i: (H[i].co - A[0].co).length); H = H[k0:] + H[:k0]; i = k = 0; na, nh = len(A), len(H); cnt = 0
    while i < na or k < nh:
        a, b, a2, b2 = A[i % na], H[k % nh], A[(i + 1) % na], H[(k + 1) % nh]; go = k >= nh or (i < na and (a2.co - b.co).length < (b2.co - a.co).length)
        bm.faces.new((a, b, a2) if go else (a, b, b2)); cnt += 1; i, k = (i + 1, k) if go else (i, k + 1)
    return cnt, nh
CUFF = {}
def cuff_on(s, N=16):
    """The turned edge of the boot is one piece with the shaft: its lowest ring is sewn to the rim of the collapsed shaft."""
    o = O['Boot.' + s]; q, cen = CUFF[s]; bm = bmesh.new(); bm.from_mesh(o.data); E_ = {e for e in bm.edges if e.is_boundary and e.verts[0].co.z > .6}; H = loop_of(E_); vv = [[bm.verts.new(p) for p in r] for r in q[1:]]
    for a, b in zip(vv, vv[1:]): [bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i])) for i in range(N)]
    cnt, nh = sew(bm, H, vv[0], lambda v: math.atan2(v.co.y - cen(v.co.z)[1], v.co.x - cen(v.co.z)[0])); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    up = sum(f.normal.dot(f.calc_center_median() - Vector(cen(f.calc_center_median().z))) * f.calc_area() for f in bm.faces if f.calc_center_median().z < .7); [f.normal_flip() for f in bm.faces] if up < 0 else 0; bm.to_mesh(o.data); bm.free(); print('cuff', s, 'rim', nh, 'of', len(E_), 'sewn with', cnt)
def boot_top(s, k, N=16):
    hp, kn = J['upperleg01.' + s][0], J['lowerleg01.' + s][0]; yaw = math.atan2(k * .16, 1.0); fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); cen = lambda z: kn + (hp - kn) * ((z - kn[2]) / (hp[2] - kn[2]))
    tree = lambda o: BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); tb, tt = tree(O['Boot.' + s]), tree(O['Trousers']); tp = lambda sa: -.004 + .756 + .060 * (np.arcsin(np.clip(sa, 0, 1)) * 2 / math.pi) ** 1.25 + .012 * np.clip(-sa, 0, 1) ** 2
    def rad(t, z, d, inner=.13): h = t.ray_cast(Vector(cen(z) + d * inner), Vector(-d)); return inner - h[3] if h[0] else .06
    P_ = []
    for u in np.arange(N) / N * 2 * math.pi:
        d = sd * math.cos(u) + fw * math.sin(u); z = tp(math.sin(u)); r1 = rad(tb, z - .034, d); r2 = rad(tb, z - .014, d); r3 = rad(tb, z - .007, d); r4 = min(rad(tt, z - .024, d), r2 - .006) - .0015
        P_.append([cen(z_) + d * r_ for z_, r_ in ((z - .042, r1 - .0045), (z - .034, r1 + .0020), (z - .012, r2 + .0016), (z - .001, r3 + .0004), (z - .003, r3 - .0040), (z - .026, r4))])
    v = np.array(P_).transpose(1, 0, 2); o = O['Boot.' + s]; bm = bmesh.new(); bm.from_mesh(o.data)
    def F(c): w = np.array(c) - cen(c[2]); return tp(w @ fw / max(np.linalg.norm(w[:2]), 1e-6)) - .024 - c[2]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if F(f.calc_center_median()) < .018], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    for x in bm.verts:
        if x.is_boundary: x.co.z += float(np.clip(F(x.co) - .018, -.004, .004))
    bm.to_mesh(o.data); bm.free(); CUFF[s] = (v, cen)
    t = O['Trousers']; bm = bmesh.new(); bm.from_mesh(t.data)                              # inside the boot the trousers lie close to the leg, and end
    for x in bm.verts:
        if x.co.x * k > 0:
            q = F(x.co)
            if q > -.014: w = x.co - Vector(cen(x.co.z)); w.z = 0; x.co -= w.normalized() * .006 * min(1, (q + .014) / .012)
    bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if f_.calc_center_median().x * k > 0 and F(f_.calc_center_median()) > .035], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bm.to_mesh(t.data); bm.free()
boot_top('L', 1); boot_top('R', -1)
RING = []
def armhole(s):
    """The binding round the armhole on the columns of the shirt: it covers the cut leather and ends on the shirt's first ring, so nothing opens or comes through there."""
    rm = np.load(P / 'work/rims.npz')[s]; q = np.load(P / 'work/gusset.npz')['trim' + s][:, SI_[s]]; R, S = q.shape[:2]; kd = KDTree(len(rm)); [kd.insert(x[0], i) for i, x in enumerate(rm)]; kd.balance(); o = O['Bodice']; bm = bmesh.new(); bm.from_mesh(o.data); dead = []
    for f in bm.faces: c = f.calc_center_median(); _, i, d = kd.find(c); dead += [f] if d < .024 and (np.array(c) - rm[i, 0]) @ -rm[i, 1] < .0118 else []
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bd = [v for v in bm.verts if v.is_boundary and kd.find(v.co)[2] < .024]; a_ = np.array([v.co[:] for v in bd]); keep = {}      # its edge becomes the first ring of the binding, corner for corner
    seg = np.linalg.norm(a_[:, None] - q[0][None], axis=2); own_ = seg.argmin(1); tm = {}
    for i in range(S):
        m = np.nonzero(own_ == i)[0]; assert len(m), ('armhole', s, i); r_ = bd[m[seg[m, i].argmin()]]; keep[i] = r_
        for x in m: tm[bd[x]] = r_
    bmesh.ops.weld_verts(bm, targetmap={a: b for a, b in tm.items() if a is not b})
    for i, r_ in keep.items(): r_.co = Vector(q[0][i])
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); print('armhole ring', s, len(bd), '->', sum(v.is_boundary and kd.find(v.co)[2] < .024 for v in bm.verts)); RING.extend(q[0].tolist()); bm.to_mesh(o.data); bm.free()
    f = [(r * S + i, r * S + (i + 1) % S, (r + 1) * S + (i + 1) % S, (r + 1) * S + i) for r in range(R - 1) for i in range(S)]; v = q.reshape(-1, 3); n = np.cross(v[f[S][1]] - v[f[S][0]], v[f[S][3]] - v[f[S][0]]); f = f if n @ rm[kd.find(v[S])[1], 2] > 0 else [x[::-1] for x in f]
    me = bpy.data.meshes.new('trim'); me.from_pydata(v.tolist(), [], f); me.materials.append(bpy.data.materials['trim']); t = bpy.data.objects.new('Trim.' + s, me); sc.collection.objects.link(t); O[t.name] = t; print('armhole', s, len(dead), 'faces cut')
armhole('L'); armhole('R')
# --- the face keeps the loops of the body mesh (eyes, lips): its cage on the detailed surface, not the subdivided faces
cg = np.load(P / 'work/skin_cage.npz'); o = O['Skin']; v_ = np.array([x.co[:] for x in o.data.vertices])[:len(cg['v'])]; print('cage', len(cg['v']), 'verts', len(cg['q']), 'quads, off by mm', round(float(np.percentile(np.linalg.norm(v_ - cg['v'], axis=1), 90) * 1000), 1))
me = bpy.data.meshes.new('Skin_low'); me.from_pydata(v_.tolist(), [], [tuple(dict.fromkeys(q)) for q in cg['q'].tolist()]); me.materials.append(o.data.materials[0]); o.data = me
# --- first pass for the rest, then remove what is never seen
HAIR = BVHTree.FromPolygons([v.co[:] for v in O['Hair'].data.vertices], [p.vertices[:] for p in O['Hair'].data.polygons])
for n, k in (('Skin', 40000), ('Arm.L', 7000), ('Arm.R', 7000), ('Hair', 14000), ('Bodice', 9000), ('Trousers', 4000), ('Boot.L', 7000), ('Boot.R', 7000)): collapse(n, k, *(((lambda c: 1. if np.abs(np.array(RING) - c).sum(1).min() < 1e-4 else 0.),) if n == 'Bodice' else ()))
D = {n: BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in O.items()}; rays = 96; g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; DD = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
AV, AF = [], []; b_ = 0
for o in O.values(): AV += [v.co[:] for v in o.data.vertices]; AF += [tuple(b_ + i for i in p.vertices) for p in o.data.polygons]; b_ = len(AV)
ALL = BVHTree.FromPolygons(AV, AF)
def cull(name, margin, need=1, below=9, where=None):
    o = O[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); vis = []; F = list(bm.faces); C = [f.calc_center_median() for f in F]
    for f, c in zip(F, C):
        k = 0
        for d in DD:
            if d.dot(f.normal) > .05 and ALL.ray_cast(c + f.normal * 3e-4, d, 3)[0] is None:
                k += 1
                if k >= need: break
        vis.append(k >= need)
    kd = KDTree(len(F))
    for i, c in enumerate(C):
        if vis[i]: kd.insert(c, i)
    kd.balance(); dead = [f for f, c, s in zip(F, C, vis) if not s and c.z < below and (where is None or where(np.array(c))) and kd.find(c)[2] > margin]; print('cull', name, len(dead), 'of', len(F)); bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def cavity(name, rays=64):                                  # mouth cavity, nostrils, lid folds: whole pockets that no ray leaves
    o = O[name]; t = D[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bm.faces.ensure_lookup_table(); H = set()
    for f in bm.faces:
        c = f.calc_center_median(); k = sum(1 for d in DD if d.dot(f.normal) > .1 and t.ray_cast(c + f.normal * 2e-4, d, .25)[0] is None)
        if k <= 2 and min((c - Vector(J['eye.' + t_][0])).length for t_ in 'LR') > .026 and (c - Vector((0, -.140, J['eye.L'][0][2] - .069))).length > .036: H.add(f.index)      # the lids keep their inner fold, it closes the gap to the eyeball
    drop = []
    while H:
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for q_ in e.link_faces:
                    if q_.index in H: H.discard(q_.index); st.append(q_.index)
        if len(comp) > (8 if name == 'Skin' else 24): drop += comp
    print('cavity', name, len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # lips and nostrils become closed skin, so that the collapse cannot tear them open; the lids stay open round the eyes
    E_ = {e for e in bm.edges if e.is_boundary}
    while E_:
        st = [E_.pop()]; comp = []
        while st:
            e = st.pop(); comp.append(e)
            for v in e.verts:
                for x in v.link_edges:
                    if x in E_: E_.discard(x); st.append(x)
        c = sum((v.co for e in comp for v in e.verts), Vector()) / (2 * len(comp)); ln = sum(e.calc_length() for e in comp); ok = c.y < -.08 and (1.49 < c.z < 1.575 and ln < .25 or ln < .02)
        print('hole', [round(x, 3) for x in c], len(comp), round(ln, 3), 'filled' if ok else 'left')
        if ok: bmesh.ops.triangle_fill(bm, edges=comp, use_beauty=True)
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def cut_skull():                                            # the scalp under the hair goes along one clean plane
    o = O['Skin']; bm = bmesh.new(); bm.from_mesh(o.data); n = Vector((0, .49, .87)).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.139, 1.672), plane_no=n, clear_outer=True); bm.to_mesh(o.data); bm.free()
cavity('Skin'); cut_skull()
o = O['Skin']; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > .118 and f.calc_center_median().z < 1.42], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def lid_(c): return min(np.linalg.norm((c - eye[t_] - (0, -.008, 0)) / (.0205, .024, .0115)) for t_ in 'LR') < 1       # both lids with their corners and inner folds keep their loops, the rim most of all
def lip_(c): return np.linalg.norm((c - (0, -.145, eye['L'][2] - .069)) / (.029, .026, .0125)) < 1                                             # and so do the lips
socket = lambda c: min(np.linalg.norm(c - eye[t_] - (0, .004, 0)) for t_ in 'LR') < .026; mouth = lambda c: abs(c[0]) < .04 and -.1385 < c[1] < .02 and abs(c[2] - (eye['L'][2] - .075)) < .036      # behind the eyeballs and behind the lips nothing is seen
cull('Skin', .0025, 1, 9, lambda c: socket(c) or mouth(c)); cull('Skin', float(B.get('sm', .11)), 2, 1.44); cull('Arm.L', .03); cull('Arm.R', .03); cull('Trousers', .035); cull('Hair', float(B.get('hm', .024)), 1); cull('Bodice', .02)
G_ = lambda c, p, r, k=(1, 1, 1): math.exp(-(np.linalg.norm((c - np.array(p)) * k) / r) ** 2)
def face_d(c):
    ez = eye['L'][2]; d = (.04 if c[2] < 1.485 or c[1] > -.050 else .16) + .16 * (c[2] > 1.485) * (c[2] < ez + .030) * (c[1] < -.085)
    d += max([.55 * G_(c, eye[s] + (0, -.012, 0), .021) for s in 'LR'] + [.68 * G_(c, (0, -.145, ez - .068), .022, (.60, .4, 1)), .36 * G_(c, (0, -.150, ez - .037), .020, (.9, .4, 1)), .24 * G_(c, (0, -.145, ez + .015), .026, (.8, .5, 1)), .15 * G_(c, (0, -.14, ez - .098), .02, (.7, .5, 1))] + [.18 * G_(c, (k * .040, -.12, ez - .034), .026, (1, .6, 1)) for k in (1, -1)]); rim = min(np.linalg.norm(c - eye[t_] - (0, .0012, 0)) for t_ in 'LR') < .0158; return max(.42, min(d, .5)) if rim or lid_(c) else .95 if lip_(c) else min(d * 1.25, .7)
def hair_d(c):                                              # the fringe edge and the ends keep their shape, the crown can do with less
    z = c[2] - eye['L'][2]; return .10 + .85 * (c[1] < -.085) * math.exp(-((z - .022) / .022) ** 2) + .40 * math.exp(-((z + .112) / .026) ** 2) + .15 * (c[1] < -.05) * (z < .03)
def flange(bm, c, out=.0045, back=.0035):                    # a thin collar behind the lids: without it the hair shows through at the corners of the eye
    ed_ = [x for x in bm.edges if x.is_boundary]; g = bmesh.ops.extrude_edge_only(bm, edges=ed_)['geom']; c = Vector(c)
    for v in [x for x in g if isinstance(x, bmesh.types.BMVert)]: d = v.co - c; d.y = 0; v.co += d.normalized() * out + Vector((0, back, 0))
    fs = [x for x in g if isinstance(x, bmesh.types.BMFace)]; bm.normal_update(); [x.normal_flip() for x in fs if x.normal.y > 0]; bmesh.ops.triangulate(bm, faces=fs); print('eye collar', len(fs))
def tuck():                                                 # under the bodice the trousers lie closer, so that they do not come through its hem when she bends
    b = O['Bodice']; t = BVHTree.FromPolygons([v.co[:] for v in b.data.vertices], [p.vertices[:] for p in b.data.polygons]); n_ = 0
    for v in O['Trousers'].data.vertices:
        c = Vector((0, .0, v.co.z)); d = (v.co - c); d.z = 0; d.normalize(); h = t.ray_cast(v.co - d * .004, d, .06)
        if h[0]: v.co -= d * (.009 if abs(v.co.x) < .04 else .013); n_ += 1
    print('tucked', n_)
print('LIPS before', sum(lip_(np.array(f.center)) for f in O['Skin'].data.polygons)); print('LIDS before', sum(lid_(np.array(f.center)) for f in O['Skin'].data.polygons), len(O['Skin'].data.polygons)); collapse('Skin', 14000); collapse('Skin', 6000, face_d, .02); collapse('Skin', q('Skin', 2400), face_d, float(B.get("ff", .06))); collapse('Hair', 5000); collapse('Hair', q('Hair', 1600), hair_d, float(B.get('hf', .00004)))
def lids(N=14):
    """The lids come in as loops of their own (sculpt.py): inner fold, rim, lid edge, lid plate, crease; the collapsed skin is cut out round them and sewn to the outer loop."""
    L_ = json.loads((P / 'work/lids.json').read_text()); o = O['Skin']; bm = bmesh.new(); bm.from_mesh(o.data); kd = KDTree(len(v_)); [kd.insert(x, i) for i, x in enumerate(cg['v'])]; kd.balance()
    for s in 'LR':
        R = {int(r): np.array([v_[kd.find(p)[1]] for p in x]) for r, x in L_[s].items()}; n = len(R[18]); j1 = int(np.argmax((R[18][:, 0] - eye[s][0]) * (1 if s == 'L' else -1))); up = np.linspace(0, j1, N // 2 + 1).round().astype(int); lo = np.linspace(j1, n, N // 2 + 1).round().astype(int)[1:-1]; ci = np.r_[up, lo]; q = np.array([R[r][ci] for r in (17, 18, 19, 20, 21)])
        out = R[21][:, [0, 2]]; m = out.mean(0); poly = m + (out - m) * (1 + .0022 / np.linalg.norm(out - m, axis=1))[:, None]
        def inside(p):
            a, b = poly, np.roll(poly, -1, 0); t = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); x = a[:, 0] + (p[1] - a[:, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]); return (t & (p[0] < x)).sum() % 2 == 1
        front = lambda c: c.y < eye[s][1] + .012 and abs(c.x - eye[s][0]) < .03 and abs(c.z - eye[s][2]) < .03
        def cut(d): bmesh.ops.delete(bm, geom=d, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        xz = lambda c: (c.x, c.z); dead = [f for f in bm.faces if front(f.calc_center_median()) and any(inside(xz(p)) for p in [f.calc_center_median()] + [v.co for v in f.verts] + [(e.verts[0].co + e.verts[1].co) / 2 for e in f.edges])]; cut(dead)
        isl = [f for f in bm.faces if (f.calc_center_median() - Vector(eye[s])).length < .045]; seen_ = set()      # crumbs of the old lids
        for f in isl:
            if f in seen_: continue
            st = [f]; c_ = {f}
            while st:
                for e in st.pop().edges:
                    for y in e.link_faces:
                        if y not in c_: c_.add(y); st.append(y)
            seen_ |= c_
            if len(c_) < 60: cut(list(c_)); print('crumb', len(c_))
        for _ in range(6):                                  # ears of the hole that hang by one corner or stick into it
            sp = {v for v in bm.verts if sum(e.is_boundary for e in v.link_edges) > 2 and front(v.co)}; d = [f for v in sp for f in v.link_faces]
            if not d: break
            cut(list(set(d)))
        E_ = {e for e in bm.edges if e.is_boundary and front((e.verts[0].co + e.verts[1].co) / 2)}; e = next(iter(E_)); H = [e.verts[0], e.verts[1]]
        while True:
            e = next((x for x in H[-1].link_edges if x in E_ and x.other_vert(H[-1]) is not H[-2]), None); v = e.other_vert(H[-1])
            if v is H[0]: break
            H.append(v)
        vv = [[bm.verts.new(p) for p in r] for r in q]
        for a, b in zip(vv, vv[1:]): [bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i])) for i in range(N)]
        cnt, nh = sew(bm, H, vv[-1], lambda v: math.atan2(v.co.z - m[1], v.co.x - m[0]))
        print('lids', s, len(dead), 'faces cut, edge', nh, 'of', len(E_), 'sewn with', cnt)
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
lids()
bt_ = BVHTree.FromPolygons([v.co[:] for v in O['Bodice'].data.vertices], [p.vertices[:] for p in O['Bodice'].data.polygons]); tr_ = [p.center[:] for p in O['Bodice'].data.polygons if p.material_index == 1]; kd_ = KDTree(len(tr_)); [kd_.insert(c, i) for i, c in enumerate(tr_)]; kd_.balance()
o = O['Skin']; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); mt_ = [p.material_index for p in O['Bodice'].data.polygons]; near = lambda v: bt_.find_nearest(v.co); cov = {v for v in bm.verts if v.co.z < 1.42 and kd_.find(v.co)[2] > (.11 if v.co.z > 1.33 and v.co.y < .05 else .014) and near(v)[3] < .035 and mt_[near(v)[2]] == 0}; fd = [f for f in bm.faces if all(v in cov for v in f.verts)]      # her skin well under the bodice goes
print('skin under the bodice', len(fd)); bmesh.ops.delete(bm, geom=fd, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
o = O['Skin']; nv = [v.normal.copy() for v in o.data.vertices]; k_ = 0        # what is left of the skin under the bodice lies deeper the further it is from the edge, so that it does not come through when the shoulders move
for v, n_ in zip(o.data.vertices, nv):
    r = bt_.find_nearest(v.co); d_ = kd_.find(v.co)[2]
    if v.co.z > 1.20 and r[3] < .035 and d_ > .010 and mt_[r[2]] == 0: v.co -= n_ * min(.012, (d_ - .010) * .6); k_ += 1
print('skin tucked', k_)
print('LIPS', sum(lip_(np.array(f.center)) for f in O['Skin'].data.polygons)); print('LIDS', sum(lid_(np.array(f.center)) for f in O['Skin'].data.polygons), 'triangles of', len(O['Skin'].data.polygons))
for s in 'LR':
    w = J['wrist.' + s][0]; e = J['lowerarm01.' + s][0]; collapse('Arm.' + s, q('Arm', 800), lambda c, w=w, e=e: .75 if np.linalg.norm(c - w) > .055 and (c - w) @ (w - e) > 0 else .2 + .35 * math.exp(-(np.linalg.norm(c - e) / .05) ** 2) + .4 * math.exp(-(np.linalg.norm(c - w) / .03) ** 2))
    collapse('Boot.' + s, q('Boot', 430), lambda c: .25 + .55 * math.exp(-((c[2] - kn[2]) / .07) ** 2) + .35 * math.exp(-((c[2] - .13) / .06) ** 2)); cuff_on(s); collapse(f'Boot.{s}_sole', 64); collapse(f'Boot.{s}_heel', 24)
    e_ = O['Eye.' + s]; ms = list(e_.data.materials); rows('Eye.' + s, [1, 3, 6, 9], 10); e_.data.materials.clear(); [e_.data.materials.append(m) for m in ms]; bm = bmesh.new(); bm.from_mesh(e_.data); F_ = [f for f in bm.faces if f.calc_center_median().y > eye[s][1] - .002]; bmesh.ops.delete(bm, geom=F_, context='FACES'); flange(bm, eye[s]); bm.to_mesh(e_.data); bm.free(); ga = np.array([(1 if s == 'L' else -1) * .02, -1., .0]); ga /= np.linalg.norm(ga)
    for p in e_.data.polygons: q_ = (np.array(p.center) - eye[s]) * (.905, 1, 1); an = math.asin(min(1, math.hypot(q_[0], q_[2]) / .0130)); p.material_index = 2 if an < .23 else 1 if an < .50 else 0
tk = KDTree(len(O['Bodice'].data.polygons)); nt = 0
for p in O['Bodice'].data.polygons:
    if p.material_index == 1: tk.insert(p.center, p.index); nt += 1
tk.balance(); print('bodice materials', [m.name for m in O['Bodice'].data.materials], nt)
RG = np.array(RING); collapse('Bodice', q('Bodice', 1100), lambda c: 1 if np.abs(RG - c).sum(1).min() < 1e-4 else .25 + .15 * (tk.find(c)[2] < .010) + .30 * math.exp(-((c[2] - 1.26) / .06) ** 2) + .3 * math.exp(-((c[2] - 1.09) / .05) ** 2), float(B.get('bf', .0003))); trim_loop(O['Bodice']); collapse('Trousers', q('Trousers', 460)); tuck(); collapse('Buckle', 48)
tuck_ = 1
def unfold(name):
    me = O[name].data; n_ = left = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for x in v.link_faces:
                    if x is not f: m += x.normal * x.calc_area()
            if name == 'Skin' and min((f.calc_center_median() - Vector(eye[t_])).length for t_ in 'LR') < .024: continue
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary}
        n_ = n_ or len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
ck = BVHTree.FromPolygons([v.co[:] for v in O['Choker'].data.vertices], [p.vertices[:] for p in O['Choker'].data.polygons])
for v in O['Skin'].data.vertices:                           # the neck stays under the choker
    h = ck.find_nearest(v.co)
    if h[3] < .012 and 1.38 < v.co.z < 1.50: r = Vector((v.co.x, v.co.y + .035, 0)); v.co -= r.normalized() * .0035
for n in ('Trousers', 'Skin', 'Boot.L', 'Boot.R', 'Hair'): unfold(n)
def valleys():
    """The valleys between the broad locks (hair.py) as real edge loops from the crown into the hem: corners near a valley move onto it, longer edges are cut there, then the line sinks to the floor of the valley."""
    V_ = json.loads((P / 'work/valleys.json').read_text()); C = np.array(V_['C']); o = O['Hair']; bm = bmesh.new(); bm.from_mesh(o.data); n0 = len(bm.faces); top, bot = V_['crown'] - float(B.get('vt', .030)), V_['hem'] + .004; cnt = 0; sunk = []
    for a0, ln in V_['val']:
        bm.normal_update()
        def fn(c): az = math.degrees(math.atan2(c.x - C[0], -(c.y - C[1]))); return (az - a0 - ln * min(1, max(0, (c.z - V_['hem']) / .20)) + 180) % 360 - 180
        out = lambda v: v.normal.dot(Vector((v.co.x - C[0], v.co.y - C[1], max(0, v.co.z - C[2]))).normalized()) > .25 and bot < v.co.z < top
        F_ = {v: fn(v.co) for v in bm.verts if out(v)}; on = set()
        for v in list(F_):
            r = math.hypot(v.co.x - C[0], v.co.y - C[1]); l_ = min(e.calc_length() for e in v.link_edges); w = math.radians(F_[v]) * r
            if abs(w) < min(.006, .32 * l_) and v.co.z > bot + .008:
                t = math.radians(-F_[v]); x, y = v.co.x - C[0], v.co.y - C[1]; v.co.x, v.co.y = C[0] + x * math.cos(t) - y * math.sin(t), C[1] + x * math.sin(t) + y * math.cos(t); F_[v] = 0.; on.add(v)
        for e in list(bm.edges):
            a, b = e.verts
            if a in F_ and b in F_ and F_[a] * F_[b] < 0 and abs(F_[a]) + abs(F_[b]) < 60: _, v = bmesh.utils.edge_split(e, a, F_[a] / (F_[a] - F_[b])); F_[v] = 0.; on.add(v)
        bmesh.ops.connect_verts(bm, verts=list(on)); bmesh.ops.triangulate(bm, faces=bm.faces); cnt += len(on)
        for v in on:                                        # down to the floor of the valley on the detailed hair, a little deeper so that it still reads
            d = Vector((v.co.x - C[0], v.co.y - C[1], max(0, v.co.z - C[2]) * .9)).normalized(); h = HAIR.ray_cast(v.co + d * .03, -d, .06)[0]
            if h is None: continue
            k = min(1, (top - v.co.z) / .03 + .35); q_ = h - d * float(B.get('vd', .008)) * k
            if (q_ - v.co).length < .02: sunk.append((v.co - q_).dot(d) * 1e3); v.co = q_
    print('hair valleys', len(V_['val']), 'corners', cnt, 'faces', n0, '->', len(bm.faces), 'sunk mm median, most', np.round([np.median(sunk), max(sunk)], 1)); bm.to_mesh(o.data); bm.free()
valleys(); unfold('Hair')
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
for n, o in O.items():                                       # closed pieces look outwards: the signed volume of each piece decides
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6) if n.startswith(('Vane', 'Strap')) or 'cuff' in n else None; seen = set(); rep_ = []
    if n == 'Strap': bmesh.ops.triangulate(bm, faces=bmesh.ops.bridge_loops(bm, edges=[e for e in bm.edges if e.is_boundary])['faces'])      # its back, seen where it spans the waist
    if n.startswith('Vane'):                                # a feather is a sheet: one triangle for each side, on vertices of its own
        mi_ = o.data.polygons[0].material_index; q_ = np.array([v.co[:] for v in bm.verts]); c_ = q_.mean(0); ax_ = np.linalg.svd(q_ - c_)[2]; xy = (q_ - c_) @ ax_[:2].T; idx = sorted(range(len(xy)), key=lambda i: tuple(xy[i])); cr = lambda a, b, c: (xy[b][0] - xy[a][0]) * (xy[c][1] - xy[a][1]) - (xy[b][1] - xy[a][1]) * (xy[c][0] - xy[a][0]); hull = []
        for seq in (idx, idx[::-1]):
            h_ = []
            for i in seq:
                while len(h_) > 1 and cr(h_[-2], h_[-1], i) <= 1e-9: h_.pop()
                h_.append(i)
            hull += h_[:-1]
        while len(hull) > 6: ar = [abs(cr(hull[i - 1], hull[i], hull[(i + 1) % len(hull)])) for i in range(len(hull))]; hull.pop(int(np.argmin(ar)))      # the points that shape it least go
        bm.clear()
        for sd in (0, 1): vs = [bm.verts.new((c_ + xy[i] @ ax_[:2]).tolist()) for i in (hull if sd else hull[::-1])]; fc = bm.faces.new(vs); fc.material_index = mi_; fc.normal_update(); nn = fc.normal.copy(); [setattr(v_, 'co', v_.co + nn * .0002) for v_ in vs]
        bmesh.ops.triangulate(bm, faces=bm.faces)
    for f0 in bm.faces:
        if f0 in seen: continue
        st, comp = [f0], []; seen.add(f0)
        while st:
            f = st.pop(); comp.append(f)
            for e in f.edges:
                for g_ in e.link_faces:
                    if g_ not in seen: seen.add(g_); st.append(g_)
        op = sum(e.is_boundary for f in comp for e in f.edges); nm = sum(not e.is_contiguous and not e.is_boundary for f in comp for e in f.edges); c0 = sum((f.calc_center_median() for f in comp), Vector()) / len(comp); vol = sum((f.verts[0].co - c0).dot((f.verts[1].co - c0).cross(f.verts[2].co - c0)) for f in comp) / 6
        if vol < 0 and (op == 0 and not n.startswith('Vane') or 'cuff' in n): bmesh.ops.reverse_faces(bm, faces=comp)
        if vol < 0 or op or nm: rep_.append((len(comp), 'open', op, 'crossed', nm, 'cm3', round(vol * 1e6, 2)))
    if rep_: print('winding', n, rep_[:4])
    bm.to_mesh(o.data); bm.free()
o = O['Skin']; o.data.materials.append(bpy.data.materials['sleeve']); n_ = 0                    # what shows of her between bodice and sleeve is the shirt
for p in o.data.polygons:
    if abs(p.center.x) > .135 and p.center.z < 1.425: p.material_index = len(o.data.materials) - 1; n_ += 1
print('shirt faces', n_); c = {}
for n, o in O.items(): k = n.split('.')[0].split('_')[0]; c[k] = c.get(k, 0) + len(o.data.polygons)
print('LOW', sum(c.values()), c); bpy.ops.wm.save_as_mainfile(filepath=str(P / ('work/' + B.get('out', 'low') + '.blend')))
