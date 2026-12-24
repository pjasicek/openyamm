"""Step 2a: the game mesh. Hard parts keep chosen rows and columns of their own detailed grids, cloth, skin, hands and boots are thinned by quadric collapse; what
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
    if 'bake_' in o.name or o.name + 'Plain' in bpy.data.objects or '_buckle' in o.name: bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.name.endswith('Plain'): o.name = o.name[:-5]
with bpy.data.libraries.load(str(P / 'work/parts.blend')) as (a, b): b.objects = [n for n in a.objects if n.startswith('lo_')]
for o in b.objects: sc.collection.objects.link(o); o.name = o.name[3:]; o.data.materials[0] = bpy.data.materials['steel']
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
J = {k: np.array(x) for k, (x, y) in json.loads((P / 'work/body_joints.json').read_text()).items()}; TIPS = {s: [np.array(json.loads((P / 'work/body_joints.json').read_text())[f'finger{f}-3.{s}'][1]) for f in range(1, 6)] for s in 'LR'}
FAC = .0003
def bvh(n):
    o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
B = {n: bvh(n) for n in ('Yoke', 'Rim', 'Cowl', 'Hair', 'Belt')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def under(names, c, n, lim):
    """Covered from outside: a ray along the normal meets one of the covers within lim."""
    return any(B[x].ray_cast(c + n * .0005, n, lim)[0] is not None for x in names)
def rim_dist(name):
    bm = bmesh.new(); bm.from_mesh(O[name].data); e = [e for e in bm.edges if e.is_boundary]; p = np.array([((a.co + b.co) / 2)[:] for a, b in (x.verts for x in e)]); bm.free(); return p
def tuck(name, covers, depth, ramp, lim=.03, where=lambda p: True):
    T = [bvh(c) for c in covers]; me = O[name].data; me.update(); v = np.array([x.co[:] for x in me.vertices]); nn = np.array([x.normal[:] for x in me.vertices]); cov = np.array([where(q) and any(t.ray_cast(Vector(q + m * 2e-4), Vector(m), lim)[0] is not None for t in T) for q, m in zip(v, nn)])
    if not cov.any() or cov.all(): print('tuck', name, covers, int(cov.sum())); return
    u_ = v[~cov]; kd = KDTree(len(u_)); [kd.insert(q, i) for i, q in enumerate(u_)]; kd.balance(); dist = np.array([kd.find(q)[2] for q in v]); w = np.clip(dist / ramp, 0, 1) * cov; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); nb = [[e.other_vert(x).index for e in x.link_edges] for x in bm.verts]; bm.free(); mv = nn * (w * depth)[:, None]
    for _ in range(4): mv = np.array([mv[i] * .4 + mv[k].mean(0) * .6 if k else mv[i] for i, k in enumerate(nb)])
    me.vertices.foreach_set('co', (v - mv).ravel()); me.update(); print('tuck', name, covers, int(cov.sum()))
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
    if name in ('Hair', 'Cuff.L', 'Cuff.R') or name.startswith('Hand'): print('unfold', name, n_, '->', left); return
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
def pick(name, ri, si, close=None):
    """The game mesh of a lofted part: chosen rows and columns of its detailed grid."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); si = [int(round(x)) % S for x in si]; ri = [int(round(x)) for x in ri]; q = v[ri][:, si]; R, S = q.shape[:2]; cv = cv if close is None else close
    f = [(r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s) for r in range(R if cv else R - 1) for s in range(S if cu else S - 1)]
    if name.startswith('Flap'):                            # a bent sheet: its two ends are strips, a single polygon would span the bend
        for r0, w_ in ((0, -1), (R - 1, 1)): f += [tuple(r0 * S + x for x in ((s, s + 1, S - 2 - s, S - 1 - s)[::w_])) for s in range(S // 2 - 1)]
    else:
        if c0: f.append(tuple(range(S))[::-1])
        if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(q.reshape(-1, 3).tolist(), [], f); me.materials.append(o.data.materials[0]); n0 = np.array([p.normal[:] for p in o.data.polygons]); c0_ = np.array([p.center[:] for p in o.data.polygons]); o.data = me
    kd = KDTree(len(c0_)); [kd.insert(c, i) for i, c in enumerate(c0_)]; kd.balance(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update(); d = sum(f_.normal.dot(Vector(n0[kd.find(f_.calc_center_median())[1]])) * f_.calc_area() for f_ in bm.faces)
    if d < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)      # the same side out as on the detailed part
    bm.to_mesh(me); bm.free()
ev = lambda S, n, o=0: [o + i * S / n for i in range(n)]
# --- hidden surface
exec(open(P / 'scripts/face_low.py').read()); cage(O['Skin']); EZL = data()[2]; eye = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0); ez = eye[2]; SK_ = bvh('Skin')
RIM = np.array([v.co[:] for v in O['Rim'].data.vertices])[::7]
cut(O['Jerkin'], lambda c, n: abs(c.x) < .12 and c.z > 1.36 and (c.z > 1.455 or under(['Cowl'], c, n, .05)))
cut(O['Skin'], lambda c, n: c.z < np.interp(c.y, [-.142, -.12, -.08, -.044, .005, .054], [1.414, 1.418, 1.442, 1.462, 1.474, 1.476]) - .020)
def scalp(c, n):                                           # skin under the hair, away from the hairline
    if c.z < ez - .06 or not under(['Hair'], c, n, .05): return False
    a = n.orthogonal().normalized(); b = n.cross(a)
    for i in range(8):
        d = a * math.cos(i * math.pi / 4) + b * math.sin(i * math.pi / 4); q = c + d * .017 + n * .06; h = B['Hair'].ray_cast(q, -n, .09); k = SK_.ray_cast(q, -n, .09)
        if h[0] is None or (k[0] is not None and k[3] < h[3]): return False
    return True
cut(O['Skin'], scalp)
for s in 'LR':
    e, w = J[f'lowerarm01.{s}'], J[f'wrist.{s}']; d = (w - e) / np.linalg.norm(w - e); cut(O[f'Hand.{s}'], lambda c, n: (np.array(c) - w) @ d < -.026); cut(O['Jerkin'], lambda c, n: (np.array(c) - w) @ d > -.092 and np.linalg.norm(np.array(c) - w) < .13)
    bm = bmesh.new(); bm.from_mesh(O[f'Eye.{s}'].data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(O[f'Eye.{s}'].data); bm.free()
    z = max(v.co.z for v in O[f'Boot.{s}_cuff'].data.vertices); cut(O[f'Boot.{s}'], lambda c, n, z=z: c.z > z - .030)
tuck('Jerkin', ['Yoke', 'Rim'], .004, .012, .05); tuck('Skin', ['Hair'], .006, .012, .05, where=lambda p: p[2] > ez - .06); tuck('Trousers', ['Hangbelt', 'Belt'], .003, .008)
# --- hard parts
half = [0, 4, 8, 11, 13, 15, 17, 19, 21, 23, 26, 29, 32, 36, 41, 47, 53, 58]; NP = O['Yoke']['grid'][1]; assert NP == 116; YC = half + [NP - j for j in half[-2:0:-1]]
def prof(name, pts): q = np.array(O[name]['prof']).reshape(-1, 2) * [.3, 1]; return [int(np.argmin(np.hypot(*(q - [t * .3, o_]).T))) for t, o_ in pts]
pick('Yoke', prof('Yoke', [(.012, .0018), (.33, .0009), (.64, .0007), (.90, .0002), (.90, -.006), (.50, -.0070), (.05, -.0075)]), YC, close=0)
pick('Rim', prof('Rim', [(.864, .002), (.885, .0063), (.960, .0068), (1.004, .0010), (.985, -.0084), (.868, -.0062)]), YC, close=1)
pick('Cowl', [4, 13, 24, 34, 41, 52, 64, 72, 79, 86, 93], ev(144, 18))
for s, k in (('L', 1), ('R', -1)):
    pick(f'Bracer.{s}', [0, 7, 14, 24, 42, 50, 59], ev(72, 14), close=1); q = [0, 5, 9, 13, 17, 21, 26]; pick(f'Flap.{s}', [0, 7, 13, 17], q + [53 - i for i in q[::-1]]); pick(f'Boot.{s}_cuff', [2, 7, 18, 25, 30, 39], ev(72, 12), close=1)
for n in [n for n in O if n.startswith(('Spike', 'Ystud', 'Horn_v'))]: pick(n, [0, 5], ev(16, 5))
for n in [n for n in O if n.startswith(('Horn_L', 'Horn_R'))]: pick(n, [0, 5, 10, 15, 19, 22, 25], ev(14, 5))
for n in [n for n in O if '_buckle' in n or n == 'Sheath_guard']: pick(n, [0, 3], [3, 9, 15, 21])
pick('Buckle', [2, 8, 14, 19], ev(64, 14)); pick('Belt', [0, 5, 24, 29], ev(192, 20), close=1); pick('Hangbelt', [0, 5, 24, 29], ev(192, 15), close=1); pick('Thighstrap', [0, 5, 18, 23], ev(96, 12), close=1)
pick('Sheath', [0, 4, 17, 31, 44, 54, 59], ev(40, 8)); pick('Sheath_grip', [0, 13, 26, 39], ev(40, 7)); pick('Sheath_pommel', [0, 1, 3, 4], ev(40, 7)); pick('Knife_sheath', [0, 11, 22, 29], ev(40, 6)); pick('Knife_grip', [0, 1, 2, 3, 5, 6, 8], ev(40, 5))
# --- cloth, skin, hands, boots
def face_d(c):                                             # most triangles at eyes, nose, mouth and ears, few on the neck
    c = np.array(c); a_ = c * [np.sign(c[0]) or 1, 1, 1]; d = .22 + .5 * (c[2] > ez - .125) * (c[1] < -.09) + .40 * math.exp(-(np.linalg.norm(a_ - eye) / .020) ** 2) + .45 * math.exp(-(np.linalg.norm(c - [0, -.15, ez - .061]) / .028) ** 2) + .25 * float(np.clip((a_[0] - .062) / .02, 0, 1)) + .30 * math.exp(-(np.linalg.norm((a_ - [.010, -.155, ez + .020]) / [1, 1.6, 1]) / .016) ** 2); return min(d, .97) if c[2] > ez - .14 else .1
me_ = O['Skin'].data; bm = bmesh.new(); bm.from_mesh(me_)  # the frown's furrows are left to the bake: thinned out they become dents
fw = [(v_, float(math.exp(-(max(0, abs(v_.co.x) - .012) / .008) ** 2) * math.exp(-(max(0, abs(v_.co.z - ez - .022) - .012) / .006) ** 2))) for v_ in bm.verts if v_.co.y < -.09 and abs(v_.co.x) < .035 and ez < v_.co.z < ez + .062 and not v_.is_boundary]
for _ in range(3):
    q_ = [v_.co.lerp(sum((e.other_vert(v_).co for e in v_.link_edges), Vector()) / len(v_.link_edges), w_) for v_, w_ in fw]
    for (v_, _w), c_ in zip(fw, q_): v_.co = c_
bm.to_mesh(me_); bm.free(); simplify(O['Skin'], 2150, face_d); lips(O['Skin'], EZL); print('Skin tris', len(O['Skin'].data.polygons))
EL = Vector(J['lowerarm01.L']); SH = Vector(J['upperarm01.L']); KN = J['lowerleg01.L'][2]; HP = J['upperleg01.L'][2]; near = lambda c, p: (Vector((abs(c.x), c.y, c.z)) - p).length
collapse('Jerkin', 1560, lambda c: .25 + .5 * math.exp(-(near(c, EL) / .08) ** 2) + .4 * math.exp(-(near(c, SH) / .10) ** 2)); collapse('Trousers', 780, lambda c: .3 + .5 * math.exp(-((c.z - KN) / .07) ** 2) + .3 * math.exp(-((c.z - HP) / .09) ** 2))
for s in 'LR':
    tips = TIPS[s]; soften(f'Hand.{s}', tips); hv_ = np.array([v.co[:] for v in O[f'Hand.{s}'].data.vertices]); lk_ = hv_[[int(np.linalg.norm(hv_ - t, axis=1).argmin()) for t in tops(s)]]; collapse(f'Hand.{s}', 640, lambda c, T=tips, K=KNU[s], L=lk_: 1. if np.linalg.norm(L - np.array(c), axis=1).min() < 1e-5 else .08 + .50 * max([.8 * math.exp(-(np.linalg.norm(np.array(c) - t) / .010) ** 2) for t in T] + [.7 * math.exp(-(max(0, np.linalg.norm(np.array(c) - t) - .008) / .008) ** 2) for t in K])); collapse(f'Boot.{s}', 350, lambda c: .3 + .5 * (c.z < .16)); collapse(f'Boot.{s}_ball', 16); collapse(f'Boot.{s}_heel', 16); collapse(f'Boot.{s}_sole', 60)
for n in ('Jerkin', 'Trousers', 'Hand.L', 'Hand.R', 'Boot.L', 'Boot.R'): unfold(n)
# --- what lies under a belt or a plate and came through it when the meshes were thinned goes back under it
def settle(name, covers, gap, reach, where=lambda p: True):
    me = O[name].data; T = [bvh(c) for c in covers]; n = 0
    for _ in range(4):
        for v in me.vertices:
            if not where(v.co): continue
            for t in T:
                h = t.find_nearest(v.co, reach)
                if h[0] is None: continue
                d = (v.co - h[0]).dot(h[1])
                if d > -gap and (v.co - h[0] - h[1] * d).length < .004: v.co -= h[1] * (d + gap); n += 1
    me.update(); print('settle', name, covers, n)
for s in 'LR':
    plug(f'Hand.{s}', [f'Bracer.{s}'], back=.001, fill=8); plug('Trousers', [f'Boot.{s}_cuff'], back=-.001, fill=8, where=lambda p, k=1 if s == 'L' else -1: p[2] < .7 and p[0] * k > 0)
plug('Skin', ['Hair'], .05, back=.004, where=lambda p: p[2] > ez - .055 and (p[1] > -.05 or p[2] > ez + .04)); eyes(O['Skin'], O)
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if not n.startswith(('Skin', 'Eye', 'Hand', 'Hair', 'Tail', 'Lock', 'Jerkin', 'Trousers', 'Cowl')): o.data.set_sharp_from_angle(angle=math.radians(52))
    tot += len(o.data.polygons)
G_ = {}
for n, o in O.items(): k = n.split('_')[0].split('.')[0].rstrip('0123456789'); G_[k] = G_.get(k, 0) + len(o.data.polygons)
print('LOW', tot, G_); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
