"""Step 2a: the game mesh from high.blend: lofted parts by their own rows and columns, the rest by quadric collapse; what is always hidden is
removed. The game draws front faces only: banners have a back sheet, sleeves and hem a lining that is closed further in (parts named Z...). Writes work/low.blend (one object per part, triangulated)."""
import bpy, bmesh, math, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; b_ = O.pop('Band_plain'); O['Band'].data = b_.data; bpy.data.objects.remove(b_)
J = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median(), f.normal)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def tree(n): o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def pick(name, ri, si, cap0=False, cap1=False, cv=None, cu=None):
    o = O[name]; R, S, c_u, c_v = list(o['grid'])[:4]; cv = c_v if cv is None else cv; cu = c_u if cu is None else cu; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); q = v[np.asarray(ri, int)][:, np.asarray(si, int) % S]; R, S = q.shape[:2]; f = []; full = cu and len(si) > 2
    for r in range(R if cv else R - 1):
        for s in range(S if full else S - 1):
            a, b, c, d = r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s; p = q.reshape(-1, 3); f += [(a, b, c), (a, c, d)] if np.linalg.norm(p[a] - p[c]) <= np.linalg.norm(p[b] - p[d]) else [(a, b, d), (b, c, d)]
    if cap0: f.append(tuple(range(S))[::-1])
    if cap1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(q.reshape(-1, 3).tolist(), [], f); me.materials.append(o.data.materials[0]); o.data = me; return q
def bends(name, n, axis, must=(), closed=False, rng=None):
    """Indices along rows (0) or columns (1) where the sheet bends most, evenly mixed with distance."""
    o = O[name]; R, S = list(o['grid'])[:2]; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); v = v if axis == 0 else v.transpose(1, 0, 2)
    if rng: v = v[:, rng[0]:rng[1]]
    d = np.linalg.norm(np.diff(v, axis=0), axis=2).mean(1); t = np.diff(v, axis=0); t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.r_[0, np.linalg.norm(np.diff(t, axis=0), axis=2).mean(1)]; w = .55 * b / b.sum() + .45 * d / d.sum(); c = np.r_[0, np.cumsum(w)]; k = np.linspace(0, 1, n + (1 if closed else 0)); k = k[:-1] if closed else k; i = [int(np.argmin(abs(c - x))) for x in k]
    for m in must: i[int(np.argmin([abs(x - m) for x in i]))] = m
    return sorted(set(i))
def collapse(name, n, dens=None, fac=.0004):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(np.array(v.co)), .06, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
SRC = {n: tree(n) for n in O}
E_ = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0); EZ = E_[2]
# ---- hidden surface
BC, BH, BB = tree('Collar'), tree('Hair'), tree('Band'); up = Vector((0, 0, 1))
def head_hidden(c, n):
    if c.z > EZ + .034: return True
    if c.z < 1.550 or c.z < 1.590 and math.hypot(c.x, c.y + .02) > .105: return True
    ang = abs(math.atan2(c.x, -(c.y + .053)))
    return ang > math.radians(106 if c.z > EZ - .06 else 116) and c.z > 1.705          # under the hair
cut(O['Skin'], head_hidden)
def unseen(name, rays=48):                                 # mouth cavity, nostrils, lid folds: no ray gets out
    o = O[name]; t = tree(name); g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; D_ = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); H = set()
    for f in bm.faces:
        c, n = f.calc_center_median(), f.normal
        if c.y < -.06 and sum(1 for d in D_ if d.dot(n) > .1 and t.ray_cast(c + n * 2e-4, d, .25)[0] is None) < 2: H.add(f.index)
    drop = []
    while H:
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for q in e.link_faces:
                    if q.index in H: H.discard(q.index); st.append(q.index)
        if len(comp) > 150: drop += comp
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
def islands(name, n):
    bm = bmesh.new(); bm.from_mesh(O[name].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); left=set(bm.faces); drop=[]; k=[]
    while left:
        st=[left.pop()]; comp=[]
        while st:
            f=st.pop(); comp.append(f)
            for e in f.edges:
                for q in e.link_faces:
                    if q in left: left.discard(q); st.append(q)
        k.append(len(comp))
        if len(comp)<n: drop+=comp
    nm=sum(1 for e in bm.edges if len(e.link_faces)>2); print('islands',sorted(k)[-6:],len(k),'nonmanifold',nm); bmesh.ops.delete(bm, geom=drop, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(O[name].data); bm.free()
islands('Skin', 1000)
cut(O['Tunic'], lambda c, n: (c.z < 1.000 and abs(c.x) < .26) or (abs(c.x) < .16 and c.z > 1.43 and BC.ray_cast(c + n * .001, n, .035)[0] is not None and BC.find_nearest(c)[3] < .03 and all(BC.ray_cast(c + n * .001 + Vector(o_), n, .04)[0] is not None for o_ in ((.03, 0, 0), (-.03, 0, 0), (0, .02, -.02), (0, -.02, -.02)))))
CZ = np.load(P / 'work/collar.npz')['rows']; CM, CA = CZ.shape[:2]; kc = KDTree(CM * CA); [kc.insert(q, i) for i, q in enumerate(CZ.reshape(-1, 3).tolist())]; kc.balance()
cut(O['Tunic'], lambda c, n: c.z > 1.38 and abs(c.x) < .2 and kc.find(c)[1] // CA < CM * .66 and kc.find(c)[2] < .05)          # nothing of the tunic is left under the inner two thirds of the collar
for e in 'LR': cut(O[f'Eye.{e}'], lambda c, n: n.y > -.05); collapse(f'Eye.{e}', 40)
def unfold(name):                                          # triangles that the thinning turned over in a fold: relax them
    me = O[name].data; n_ = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary}
        n_ = n_ or len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
# ---- thinning
MID, HEM, TOP = {}, {}, {}; HN, NSL = 28, 440; SC, SN, NTU = 112, 16, 1540; AD = {s: (J['lowerarm01.' + s][0] - J['upperarm01.' + s][0]) / np.linalg.norm(J['lowerarm01.' + s][0] - J['upperarm01.' + s][0]) for s in 'LR'}; SROWS = [0, 12, 24, 34, 43, 52, 61, 70, 79, 88, 96, 99]
def face_d(c):
    d = .22 + .55 * (c[1] < -.085) * (c[2] > 1.655) + .45 * sum(math.exp(-(np.linalg.norm(c - E_ * [k, 1, 1]) / .020) ** 2) for k in (1, -1)) + .35 * math.exp(-(np.linalg.norm((c - [0, -.155, EZ - .070]) / [.030, .03, .014]) ** 2)) + .25 * math.exp(-(np.linalg.norm((c - [0, -.17, EZ - .035]) / [.016, .03, .02]) ** 2)); return d
collapse('Skin', 1650, face_d)
for s in 'LR':
    collapse(f'Hand.{s}', 565, lambda c, s=s: .45 + .5 * (c[2] < J[f'finger3-1.{s}'][0][2] + .01)); [collapse(f'Nail{i}.{s}', 12) for i in range(1, 6)]; pick(f'Shoe.{s}', [0, 4, 12, 20, 28, 35, 39], range(0, 32, 4), True, True); pick(f'Shin.{s}', [0, 12, 23], range(0, 20, 4))
el = [J['lowerarm01.L'][0] * [k, 1, 1] for k in (1, -1)]
lp_ = {}
for s_, k_ in (('L', 1), ('R', -1)):                       # the arm rings of the tunic are thinned to the columns of the sleeve first, so that both meet edge on edge
    g_ = O['Sleeve.' + s_]; lp_[s_] = np.array([x.co[:] for x in g_.data.vertices])[:SC][list(range(0, SC, SC // SN))]
bm = bmesh.new(); bm.from_mesh(O['Tunic'].data); tgt = {}
for s_ in 'LR':
    c_ = lp_[s_].mean(0)
    for x in bm.verts:
        if x.is_boundary and np.linalg.norm(np.array(x.co) - c_) < .12: tgt[x] = lp_[s_][np.linalg.norm(lp_[s_] - np.array(x.co), axis=1).argmin()]
for x, q in tgt.items(): x.co = q
bmesh.ops.remove_doubles(bm, verts=list(tgt), dist=1e-6); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bm.to_mesh(O['Tunic'].data); bm.free()
ctr_ = {s_: lp_[s_].mean(0) for s_ in 'LR'}
collapse('Tunic', NTU, lambda c: 1.0 if min(np.linalg.norm(c - ctr_['L']), np.linalg.norm(c - ctr_['R'])) < .088 and min(abs((c - ctr_['L']) @ AD['L']), abs((c - ctr_['R']) @ AD['R'])) < .006 else .28 + .46 * (c[1] < -.02) * (c[2] > 1.03) * (abs(c[0]) < .26) + .15 * (c[2] < 1.13))
for s_ in 'LR':
    o_ = O['Sleeve.' + s_]; R_, S_ = list(o_['grid'])[:2]; v_ = np.array([x.co[:] for x in o_.data.vertices]).reshape(R_, S_, 3); MID[s_] = v_[72].mean(0); pick('Sleeve.' + s_, range(SROWS[1], R_), range(0, SC, 2)); HEM[s_] = v_[-1][list(range(0, SC, SC // HN))]; TOP[s_] = v_[SROWS[1]][list(range(0, SC, SC // SN))]      # hem and upper ring first become clean polygons, then the cloth between them is thinned along its folds
    bm = bmesh.new(); bm.from_mesh(o_.data); tg = {}
    for x in bm.verts:
        if x.is_boundary: q = np.array(x.co); d0, d1 = np.linalg.norm(HEM[s_] - q, axis=1), np.linalg.norm(TOP[s_] - q, axis=1); tg[x] = HEM[s_][d0.argmin()] if d0.min() < d1.min() else TOP[s_][d1.argmin()]
    for x, q in tg.items(): x.co = q
    bmesh.ops.remove_doubles(bm, verts=list(tg), dist=1e-6); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bm.to_mesh(o_.data); bm.free(); ends_ = np.vstack([HEM[s_], TOP[s_]]); collapse('Sleeve.' + s_, NSL, lambda c, e_=ends_: 1.0 if np.linalg.norm(e_ - c, axis=1).min() < .004 else .30); unfold('Sleeve.' + s_)
SR, SS_ = list(O['Skirt']['grid'])[:2]; tr = list(O['Skirt']['trims']); si = bends('Skirt', 44, 1, tr, True); print('skirt columns', len(si)); pick('Skirt', [round(x / 119 * (SR - 1)) for x in (0, 7, 20, 38, 57, 76, 94, 108, 119)], si)
for s in 'LR': pick(f'Banner.{s}', bends(f'Banner.{s}', 8, 0), bends(f'Banner.{s}', 19, 1))
U = 560; pick('Crescent', np.unique(np.linspace(0, U - 1, 30).round()), [0, 63, 64, 127], True, True); pick('Plate', [0, 149], [0, 149, 150, 299], True, True)
c = np.array([v.co[:] for v in O['Rod.L'].data.vertices])[:420 * 20].reshape(420, 20, 3).mean(1); t = np.diff(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.r_[0, np.linalg.norm(np.diff(t, axis=0), axis=1), 0]; w = .72 * b / b.sum() + .28 / 420; cw = np.cumsum(w); ri = sorted({int(np.argmin(abs(cw - x))) for x in np.linspace(cw[0], 1, 21)})
for s in 'LR':
    pick(f'Rod.{s}', ri, range(0, 20, 4), False, True)
    for i in range(7): pick(f'Tassel.{s}{i}', [0, 25], [0, 5, 10, 14, 19], False, True); pick(f'TasselCap.{s}{i}', [2, 25], [0, 6, 12, 18])
bi = sorted({int(round(x)) for x in np.linspace(0, 240, 29)[:-1]} | {0}); pick('Band', [3, 16, 60, 72, 80, 89], bi, cv=True)
NP = 8; ri = sorted({int(round(np.clip((i + q_) * 189 / NP, 1, 188))) for i in range(NP) for q_ in (0, .24, .76, 1)}); pick('Cap', ri, bends('Cap', 12, 1), cv=False)
LK, h = 13, 480; cs = sorted({0, 14, h - 15, h - 1} | {int(round(x)) for x in np.linspace(0, h - 1, 2 * LK + 1)}); pick('Hair', [0, 18, 40, 62, 84, 106, 128, 150, 169, 171, 172], cs, cv=False, cu=False)
pick('Collar', [0, 18, 40, 53, 55, 58, 84], range(0, 420, 12), cv=False); pick('Neck_ring', range(0, 420, 28), [0, 5, 10, 15])
collapse('Stem', 60); collapse('Moon', 104); collapse('Moon_knop', 18); pick('Pendant', np.linspace(0, 89, 13).round(), [0, 7, 14, 21], True, True); collapse('Pendant_ball', 44)
n = list(O['Belt']['grid'])[0]; pick('Belt', np.linspace(0, n, 27)[:-1].round(), range(0, 30, 6)); collapse('Knot', 150); bpy.data.objects.remove(O.pop('Knot_core'))
for s in 'LR': pick(f'Rope_end.{s}', [0, 24, 48, 72, 96, 118, 126, 134, 149], range(0, 30, 6), False, True)
for n in ('Tunic', 'Skin', 'Hand.L', 'Hand.R'): unfold(n)
zb = np.array([v.co[2] for v in O['Band'].data.vertices]); zb = np.percentile(zb, 45); bm = bmesh.new(); bm.from_mesh(O['Cap'].data)      # the rim of the cap stands inside the band all round
for v in bm.verts:
    if v.is_boundary: v.co.z = min(v.co.z, zb)
bm.to_mesh(O['Cap'].data); bm.free()
sk_ = O['Skirt'].data; zt = max(v.co.z for v in sk_.vertices); bz = np.mean([v.co.z for v in O['Belt'].data.vertices]); print('skirt top', round(zt, 3), 'belt', round(bz, 3))
for v in sk_.vertices:                                     # the top edge ends under the rope, inside the tunic
    if v.co.z > bz - .03: k = min(1, (v.co.z - bz + .03) / .03); v.co.x *= 1 - .07 * k; v.co.y *= 1 - .07 * k; v.co.z = min(v.co.z, bz + .002)
turned = []
for n, o in O.items():                                     # the game draws front faces only: every part has to face outward
    me = o.data; b = n if n in SRC else None; vote = 0.0
    for p in me.polygons:
        h = SRC[n].find_nearest(p.center)
        if h[0] is not None: vote += p.area * (1 if h[1].dot(p.normal) > 0 else -1)
    if vote < 0: me.flip_normals(); turned.append(n)
print('turned outward', sorted(turned))
def lining(name, src, sel, apex=None, off=.00018, rimsel=None):
    """The faces of `src` whose centre passes `sel`, turned over and set `off` inward; the inner rim is closed by a fan to `apex`."""
    me = O[src].data; v = np.array([x.co[:] for x in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]; nr = np.array([p.normal[:] for p in me.polygons]); ctr = np.array([p.center[:] for p in me.polygons]); k = [i for i in range(len(f)) if sel(ctr[i])]; vn = np.zeros_like(v)
    for i in k:
        for a in f[i]: vn[a] += nr[i] * me.polygons[i].area
    vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]; at_ = {}
    for i in k:
        for a in f[i]: at_.setdefault(a, []).append(nr[i])
    for a, q in at_.items():                               # inward of every face at the corner, also where a pleat is folded sharply
        q = np.array(q)
        for _ in range(200):
            j = (q @ vn[a]).argmin()
            if q[j] @ vn[a] > .12: break
            vn[a] = vn[a] + .15 * q[j]; vn[a] /= max(np.linalg.norm(vn[a]), 1e-9)
    tris = lambda q: [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]; edge = lambda F: {(q[i], q[(i + 1) % len(q)]) for q in F for i in range(len(q))}; allE = edge(f); mine = edge([f[i] for i in k]); rim = [(a, b) for a, b in mine if (b, a) not in mine and (b, a) in allE]; use = sorted({a for i in k for a in f[i]}); lut = {a: i for i, a in enumerate(use)}; V = (v - vn * off)[use].tolist(); F = [tuple(lut[a] for a in f[i])[::-1] for i in k]
    if apex is not None: V.append(list(apex)); F += [(lut[a], lut[b], len(V) - 1) for a, b in rim]      # same turn as the lining: it goes on from the rim
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); m.materials.append(me.materials[0]); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); O[name] = o; print('lining', name, len(k), 'faces, rim', len(rim))
for s, k in (('L', 1), ('R', -1)):
    e, w = J['lowerarm01.' + s][0], J['wrist.' + s][0]; L = np.linalg.norm(w - e); d = (w - e) / L; q_ = O['Sleeve.' + s].data; mid_ = MID[s]; lining('ZSleeve.' + s, 'Sleeve.' + s, lambda c: (np.array(c) - mid_) @ d > 0, e + d * L * .30); lining('ZBanner.' + s, 'Banner.' + s, lambda c: True)
bm = bmesh.new()
for n in ('Tunic', 'Sleeve.L', 'Sleeve.R'): bm.from_mesh(O[n].data)
bm.edges.ensure_lookup_table()
def rim_(co, near):                                        # the boundary loop whose vertices lie nearest to `co`, in order round the arm
    b = {x for x in bm.verts if x.is_boundary and near(np.array(x.co))}; st = min(b, key=lambda x: (x.co - Vector(co)).length); l = [st]; pv = None
    while True:
        q = [e.other_vert(l[-1]) for e in l[-1].link_edges if e.is_boundary]; q = [x for x in q if x is not pv and x not in l[1:]]; pv = l[-1]
        if not q or (q[0] is st and len(l) > 2) or (len(q) > 1 and st in q and len(l) > 2): break
        l.append(q[0])
    return l
for s in 'LR':                                             # tunic and sleeve are sewn edge to edge
    ax_ = AD[s]; A_ = rim_(ctr_[s], lambda c: abs((c - ctr_[s]) @ ax_) < .012 and np.linalg.norm(c - ctr_[s]) < .13); r1 = np.array([x.co[:] for x in A_]); B0 = TOP[s]; cb = B0.mean(0)
    B_ = rim_(B0[0], lambda c: (c - ctr_[s]) @ ax_ > .012 and np.linalg.norm(B0 - c, axis=1).min() < .03)
    e1 = np.cross(ax_, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax_, e1)
    def turn(L): c = np.array([x.co[:] for x in L]) - np.array([x.co[:] for x in L]).mean(0); t = np.unwrap(np.arctan2(c @ e2, c @ e1)); return (L[::-1], turn(L[::-1])[1]) if t[-1] < t[0] else (L, t)
    A_, ta = turn(A_); B_, tb = turn(B_); k = min(range(len(B_)), key=lambda i: abs((tb[i] - ta[0] + math.pi) % (2 * math.pi) - math.pi)); B_ = B_[k:] + B_[:k]; i = j = 0; na, nb_ = len(A_), len(B_); new = []
    while i < na or j < nb_:
        a0, b0, a1, b1 = A_[i % na], B_[j % nb_], A_[(i + 1) % na], B_[(j + 1) % nb_]
        if j >= nb_ or i < na and (a1.co - b0.co).length <= (b1.co - a0.co).length: new.append((a0, a1, b0)); i += 1
        else: new.append((a0, b1, b0)); j += 1
    fs = [bm.faces.new(t) for t in new]; bm.normal_update(); up_ = sum((f.normal.dot(f.calc_center_median() - Vector((ctr_[s] + cb) / 2)) for f in fs))
    if up_ < 0: [f.normal_flip() for f in fs]
    print('sewn', s, na, nb_, 'open edges at the seam', sum(1 for f in fs for e in f.edges if e.is_boundary), 'inconsistent', sum(1 for f in fs for e in f.edges if len(e.link_faces) == 2 and not e.is_contiguous))
bm.to_mesh(O['Tunic'].data); bm.free()
for s in 'LR': bpy.data.objects.remove(O.pop('Sleeve.' + s))
lining('ZHem', 'Skirt', lambda c: c[2] < .27, (0, 0, .36), off=.0003)      # up to one whole row, so that the closing cone has a level rim
bv = np.array([v.co[:] for v in O['Band'].data.vertices]); lo_ = bv[bv[:, 2] < np.percentile(bv[:, 2], 40)]; a_ = np.linspace(0, 2 * math.pi, 17)[:-1]; c_ = np.array([(lo_[:, 0].max() + lo_[:, 0].min()) / 2, (lo_[:, 1].max() + lo_[:, 1].min()) / 2]); rx_, ry_ = np.ptp(lo_[:, 0]) / 2 * .97, np.ptp(lo_[:, 1]) / 2 * .97; zc = np.percentile(bv[:, 2], 45)
m = bpy.data.meshes.new('ZCap'); m.from_pydata([(c_[0] + rx_ * math.cos(x), c_[1] + ry_ * math.sin(x), zc) for x in a_] + [(c_[0], c_[1], zc)] + [(c_[0] + rx_ * math.cos(x), c_[1] + ry_ * math.sin(x), zc + .0006) for x in a_] + [(c_[0], c_[1], zc + .0006)], [], [((i + 1) % 16, i, 16) for i in range(16)] + [(17 + i, 17 + (i + 1) % 16, 33) for i in range(16)]); m.materials.append(O['Band'].data.materials[0]); o = bpy.data.objects.new('ZCap', m); sc.collection.objects.link(o); O['ZCap'] = o; print('cap floor at', round(zc, 3), 'normal', m.polygons[0].normal[:])
tot = 0; cnt = {}
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    k = len(o.data.polygons); tot += k; b = ''.join(x for x in n.split('.')[0] if not x.isdigit()); cnt[b] = cnt.get(b, 0) + k
print('LOW', tot, cnt); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
