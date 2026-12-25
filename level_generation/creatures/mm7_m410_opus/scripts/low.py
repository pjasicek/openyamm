"""Step 2a: the game mesh. Lofted parts keep the rows and columns that parts.py noted on them, vest, trousers, skin, arms and boots are thinned by quadric collapse; what
other parts always hide is removed. Writes work/low.blend: one object per part, material names kept, triangulated."""
import bpy, bmesh, math, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
for o in list(bpy.data.objects):                           # relief that only the bake needs, and detailed twins of ready game meshes
    if 'bake_' in o.name or o.name + 'Plain' in bpy.data.objects: bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.name.endswith('Plain'): o.name = o.name[:-5]
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
BJ = json.loads((P / 'work/body_joints.json').read_text()); J = {k: np.array(x) for k, (x, y) in BJ.items()}; TIPS = {s: [np.array(BJ[f'finger{f}-3.{s}'][1]) for f in range(1, 6)] for s in 'LR'}
FAC = .0003
def bvh(n):
    o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def tops(s):                                               # the tops of the four knuckles and the valleys between them
    j_ = {k: np.array(x[0]) for k, x in json.loads((P / 'work/body_joints.json').read_text()).items()}; k0 = [j_[f'finger{f}-1.{s}'] for f in range(2, 6)]; k1 = [j_[f'finger{f}-2.{s}'] for f in range(2, 6)]; cen = np.mean(k0, 0); al = cen - j_[f'wrist.{s}']; al /= np.linalg.norm(al); ac = k0[3] - k0[0]; dor = np.cross(al, ac / np.linalg.norm(ac)); dor /= np.linalg.norm(dor); dor *= -np.sign(dor @ (np.mean(k1, 0) - cen)); fd = dor + al * .45; fd /= np.linalg.norm(fd); ac /= np.linalg.norm(ac); return [k + fd * .011 + ac * u + al * w for k in k0 for u, w in ((0, 0), (.0055, -.001), (-.0055, -.001), (0, -.0085), (0, .0050))] + [(a + b) / 2 + dor * .007 + al * w for a, b in zip(k0, k0[1:]) for w in (.004, -.006)]
def collapse(name, n, dens=None, sym=False, fac=FAC):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True; m.use_symmetry = sym; m.symmetry_axis = 'X'
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), 0, .98)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac; m.invert_vertex_group = False
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.remove(o.vertex_groups['dens'])
KNU = {s: [np.array(json.loads((P / 'work/body_joints.json').read_text())[f'finger{f}-{i}.{s}'][0]) for f in range(2, 6) for i in (1, 2)] for s in 'LR'}
def soften(n, tips):                                       # without the nail's edges the thinned fingertip stays round
    me = O[n].data; bm = bmesh.new(); bm.from_mesh(me); vs = [v for v in bm.verts if min(np.linalg.norm(np.array(v.co) - t) for t in tips) < .013]
    for _ in range(14 if len(me.vertices) > 15000 else 3):
        new = [v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6 for v in vs]
        for v, c in zip(vs, new): v.co = c
    bm.to_mesh(me); bm.free()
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
    if name.startswith('Arm'): print('unfold', name, n_, '->', left); return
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
def pick(name, close=None):
    """The game mesh of a lofted part: chosen rows and columns of its detailed grid."""
    o = O[name]; ri, si = list(o['pr']), list(o['pc']); R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); si = [int(round(x)) % S for x in si]; ri = [int(round(x)) for x in ri]; q = v[ri][:, si]; R, S = q.shape[:2]; cv = cv if close is None else close
    f = [(r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s) for r in range(R if cv else R - 1) for s in range(S if cu else S - 1)]
    if 'sheet' in o:                            # a bent sheet: its two ends are strips, a single polygon would span the bend
        for r0, w_ in ((0, -1), (R - 1, 1)): f += [tuple(r0 * S + x for x in ((s, s + 1, S - 2 - s, S - 1 - s)[::w_])) for s in range(S // 2 - 1)]
    else:
        if c0: f.append(tuple(range(S))[::-1])
        if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(q.reshape(-1, 3).tolist(), [], f); me.materials.append(o.data.materials[0]); n0 = np.array([p.normal[:] for p in o.data.polygons]); c0_ = np.array([p.center[:] for p in o.data.polygons]); o.data = me
    kd = KDTree(len(c0_)); [kd.insert(c, i) for i, c in enumerate(c0_)]; kd.balance(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update(); d = sum(f_.normal.dot(Vector(n0[kd.find(f_.calc_center_median())[1]])) * f_.calc_area() for f_ in bm.faces)
    if d < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)      # the same side out as on the detailed part
    bm.to_mesh(me); bm.free()

# --- skin
exec(open(P / 'scripts/face_low.py').read()); cage(O['Skin']); EZL = data()[2]; eye = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0); ez = eye[2]
def face_d(c):                                             # most triangles at the eyes and ears: the mask hides the rest
    c = np.array(c); a_ = c * [np.sign(c[0]) or 1, 1, 1]; d = .22 + .3 * (c[2] > ez - .05) * (c[1] < -.09) + .55 * math.exp(-(np.linalg.norm(a_ - eye) / .024) ** 2) + .30 * float(np.clip((a_[0] - .062) / .02, 0, 1)); return min(d, .97) if c[2] > ez - .05 else .08
simplify(O['Skin'], 1900, face_d); lips(O['Skin'], EZL)
T_ = {n: bvh(n) for n in ('Mask', 'Hat', 'Collar', 'Vest')}
def covered(names, off, V_=[]):                                   # skin well inside a cover: seen from the face's own normal and with a margin all round
    def f(c, n):
        if any(T_[x].ray_cast(c + n * .0004, n, .06)[0] is not None for x in names):
            a = n.orthogonal().normalized(); b = n.cross(a)
            for i in range(8):
                q = c + (a * math.cos(i * math.pi / 4) + b * math.sin(i * math.pi / 4)) * off - n * .004
                if all(T_[x].ray_cast(q, n, .07)[0] is None for x in names): return False
            return True
        return False
    return f
def hide(o, names, off, keep=lambda c: False):                                    # a triangle goes when its middle (with a margin) and its three corners are covered
    f_ = covered(names, off); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); one = lambda c, n: any(T_[x].ray_cast(c - n * .002, n, .06)[0] is not None for x in names)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median()) and f_(f.calc_center_median(), f.normal) and all(one(v.co.lerp(f.calc_center_median(), .1), f.normal) for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def tuck(o, name, gap, edge):                              # what is left under the cover's rim lies clearly inside it
    t = T_[name]; k = 0
    for _ in range(3):
        for v in o.data.vertices:
            h = t.find_nearest(v.co, .012)
            if h[0] is None or not edge(h[0]): continue
            d = (v.co - h[0]).dot(h[1])
            if h[1].dot(Vector((v.co.x, v.co.y + .04, 0)).normalized()) > .3 and d > -gap: v.co -= h[1] * (d + gap); k += 1
    o.data.update(); print('tuck', name, k)
me_ = O['Skin'].data; n0 = len(me_.polygons); eyes(O['Skin'], O); hide(O['Skin'], ['Mask'], .008, lambda c: c.y > -.035 and c.z < 1.585);      # the neck stays whole under the mask: with the head bent forward the mask lifts off the nape
hide(O['Skin'], ['Hat'], .012); MK = np.load(P / 'work/mask.npz'); tuck(O['Skin'], 'Mask', .0032, lambda q: q.z < np.interp(abs(math.atan2(q.x, -(q.y + .04))), np.abs(MK['TH'][60:]), MK['tz'][60:]) - .0035); cut(O['Skin'], lambda c, n: c.z < np.interp(c.y, [-.10, .06], [1.425, 1.495]) or c.z < 1.50 and abs(c.x) > .074); print('Skin tris', n0, '->', len(O['Skin'].data.polygons))
for s in 'LR':
    bm = bmesh.new(); bm.from_mesh(O[f'Eye.{s}'].data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(O[f'Eye.{s}'].data); bm.free()
    top = min(v.co.z for v in O[f'Boot.{s}_cuff'].data.vertices); cut(O[f'Boot.{s}'], lambda c, n, z=top: c.z > z + .012)
# --- lofted parts
def point(o):                                              # studs and buttons: a low pyramid without a bottom
    R_, S_ = o['grid'][:2]; v = np.array([x.co[:] for x in o.data.vertices]); r = v[list(o['pc'])]; t = v[(R_ - 1) * S_:].mean(0); k = len(r); me = bpy.data.meshes.new(o.name + '_low'); f = [(i, (i + 1) % k, k) for i in range(k)]; n = np.cross(r[1] - r[0], t - r[0])
    if n @ (t - r.mean(0)) < 0: f = [q[::-1] for q in f]
    me.from_pydata([*r.tolist(), t.tolist()], [], f); me.materials.append(o.data.materials[0]); o.data = me
for n, o in O.items():
    if n.startswith('Stud') or '_button' in n: point(o)
    elif 'pr' in o: pick(n)
near = lambda c, p: (Vector((abs(c.x), c.y, c.z)) - Vector(p)).length
EL, SH, KN, HP = J['lowerarm01.L'], J['upperarm01.L'], J['lowerleg01.L'][2], J['upperleg01.L'][2]
collapse('Vest', 1000, lambda c: .30 + .35 * math.exp(-(near(c, SH) / .11) ** 2) + .15 * (c.z < 1.17)); collapse('Trousers', 860, lambda c: .3 + .5 * math.exp(-((c.z - KN) / .07) ** 2) + .35 * math.exp(-((c.z - HP) / .10) ** 2))
for s in 'LR':
    n = f'Arm.{s}'; tips = TIPS[s]; soften(n, tips); hv_ = np.array([v.co[:] for v in O[n].data.vertices]); lk_ = hv_[[int(np.linalg.norm(hv_ - t, axis=1).argmin()) for t in tops(s)]]; el, sh = EL * [1 if s == 'L' else -1, 1, 1], SH * [1 if s == 'L' else -1, 1, 1]; wr = J[f'wrist.{s}']; ad = (wr - el) / np.linalg.norm(wr - el)
    dens = lambda c, T=tips, K=KNU[s], L=lk_: 1. if np.linalg.norm(L - np.array(c), axis=1).min() < 1e-5 else (.08 + .50 * max([.8 * math.exp(-(np.linalg.norm(np.array(c) - t) / .010) ** 2) for t in T] + [.7 * math.exp(-(max(0, np.linalg.norm(np.array(c) - t) - .008) / .008) ** 2) for t in K]) if (np.array(c) - wr) @ ad > 0 else .36 + .25 * math.exp(-(np.linalg.norm(np.array(c) - el) / .06) ** 2) + .1 * math.exp(-(np.linalg.norm(np.array(c) - sh) / .09) ** 2))
    collapse(n, 1120, dens); collapse(f'Boot.{s}', 330, lambda c: .3 + .5 * (c.z < .16)); collapse(f'Boot.{s}_ball', 16); collapse(f'Boot.{s}_heel', 16); collapse(f'Boot.{s}_sole', 56)
for n in ('Vest', 'Trousers', 'Arm.L', 'Arm.R', 'Boot.L', 'Boot.R'): unfold(n)
bm = bmesh.new(); bm.from_mesh(O['Vest'].data); rim = np.array([((e.verts[0].co + e.verts[1].co) / 2)[:] for e in bm.edges if e.is_boundary]); bm.free(); vt = bvh('Vest')      # the skin under the vest near the armholes lies clearly inside it
for s in 'LR':
    k = 0
    for v in O[f'Arm.{s}'].data.vertices:
        h = vt.find_nearest(v.co, .030)
        if h[0] is None or np.linalg.norm(rim - np.array(h[0]), axis=1).min() < .006: continue
        d = (v.co - h[0]).dot(h[1])
        if d > -.0045: v.co -= h[1] * (d + .0045); k += 1
    print('armhole', s, k); O[f'Arm.{s}'].data.update()
# --- lids behind the openings: the game draws front faces only, so an open tube would show the world behind it
def lid(name, ring, mid, out, mat):
    """A fan over a ring of points, facing out."""
    c = Vector(mid); r = [Vector(x) for x in ring]; f = [(i, (i + 1) % len(r), len(r)) for i in range(len(r))]
    if sum((r[(i + 1) % len(r)] - x).cross(c - x).dot(Vector(out)) for i, x in enumerate(r)) < 0: f = [q[::-1] for q in f]
    me = bpy.data.meshes.new(name); me.from_pydata([x[:] for x in r] + [c[:]], [], f); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); O[name] = o
def loops(o):                                              # open edges as closed rings of points
    bm = bmesh.new(); bm.from_mesh(o.data); E = {e for e in bm.edges if e.is_boundary}; R_ = []
    while E:
        e = E.pop(); a, b = e.verts; ring = [a, b]
        while True:
            q = next((x for x in ring[-1].link_edges if x in E), None)
            if q is None: break
            E.remove(q); w = q.other_vert(ring[-1])
            if w is ring[0]: break
            ring.append(w)
        R_.append([v.co.copy() for v in ring])
    bm.free(); return R_
mean = lambda r: sum(r, Vector()) / len(r)
for s in 'LR':
    R_ = [r for r in loops(O[f'Boot.{s}_cuff']) if len(r) > 6]; r = min(R_, key=lambda q: max((v - mean(q)).length for v in q)); lid(f'Boot.{s}_lid', r, mean(r) - Vector((0, 0, .070)), (0, 0, 1), O[f'Boot.{s}_cuff'].data.materials[0])
    r = max(loops(O[f'Arm.{s}']), key=len); m_ = mean(r); out = Vector((-1 if s == 'L' else 1, 0, .35)); lid(f'Arm.{s}_lid', r, m_ + out * .004, out, O[f'Arm.{s}'].data.materials[0]); print('arm lid', s, len(r), [round(x, 3) for x in m_])
r = min((q for q in loops(O['Hat']) if len(q) > 6), key=lambda q: mean(q).z); lid('Hat_lid', r, mean(r) + Vector((0, 0, .012)), (0, 0, -1), O['Hat'].data.materials[0]); print('hat lid', len(r))
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if not n.startswith(('Skin', 'Eye', 'Arm', 'Vest', 'Trousers', 'Hat', 'Mask', 'Knot', 'Sack', 'Stud')): o.data.set_sharp_from_angle(angle=math.radians(52))
    tot += len(o.data.polygons)
G_ = {}
for n, o in O.items(): k = n.split('_')[0].split('.')[0].rstrip('0123456789'); G_[k] = G_.get(k, 0) + len(o.data.polygons)
print('LOW', tot, G_); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
