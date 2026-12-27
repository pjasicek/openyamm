"""Step 2a: the game mesh. Lofts keep chosen rows and columns, the tunic is its own coarse grid (cage.npz), skin is thinned by quadric collapse; what other parts always hide is removed.
Writes work/low.blend: one object per part, triangulated."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; JB = {k: (np.array(a), np.array(b)) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
HP = json.loads((P / 'work/head_pts.json').read_text())
for n in [o.name for o in bpy.data.objects if any(k in o.name for k in ('rivets', 'studs', 'Lacing', 'Laces'))]: bpy.data.objects.remove(bpy.data.objects[n])      # only in the bake
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
_h = (P / 'scripts/helpers.py').read_text(); exec(_h[_h.index('def outward'):_h.index('def spline')]); exec(_h[_h.index('YC = '):_h.index('def bump')]); exec(_h[_h.index('HT_S = '):]); exec((P / 'scripts/eyelid.py').read_text())
def bvh(n): o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
B = {n: bvh(n) for n in ('Helm', 'Beard', 'Collar', 'Hair', 'Band')}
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
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
# ---- the tunic: its coarse grid and the turned-in sleeve hems
cg = np.load(P / 'work/cage.npz'); tv, tq = cg['v'].tolist(), cg['q'].tolist()
exec((P / 'scripts/shape.py').read_text().split('def smin')[0]); TB = {s: cg['tabs' + s] for s in 'LR'}      # rows: how far a tab hangs, height of the notch
for s in 'LR':                                             # sleeve hem: notches, eight square tabs with thickness, turned-in lining
    sh, e = JB['upperarm01.' + s][0], JB['lowerarm01.' + s][0]; d = (e - sh) / np.linalg.norm(e - sh); H0 = cg['hem' + s].tolist(); M_ = len(H0); f0 = next(f for f in tq if H0[0] in f and H0[1] in f); rev = f0[(f0.index(H0[0]) + 1) % 4] == H0[1]
    P0 = np.array([tv[i] for i in H0]); u_ = (P0 - sh) @ d; ax = sh + np.outer(u_, d); rad_ = P0 - ax; TL, TN = TB[s]; lv = lambda u, k: [sh + d * u + rad_[i] * k for i in range(M_)]
    def put_(p): tv.append(np.asarray(p).tolist()); return len(tv) - 1
    def quad(q): tq.append(q[::-1] if rev else q)
    nt = float(np.mean(TN)); [tv.__setitem__(i, p.tolist()) for i, p in zip(H0, lv(nt, 1.))]; IN = [put_(p) for p in lv(nt - .003, .93)]; ta_ = bvh('Arm.' + s); u0_ = min((np.array(q.co) - sh) @ d for q in O['Arm.' + s].data.vertices); ud_ = max(nt - .030, u0_ + .007); DP = []
    for i, p in enumerate(lv(ud_, .62)):                   # the inner end of the lining lies in the arm itself, all round: no slit between them
        c_ = sh + d * ud_; r_ = rad_[i] / np.linalg.norm(rad_[i]); h_ = ta_.ray_cast(Vector(c_ + r_ * .12), Vector(-r_), .12); DP.append(put_(np.array(h_[0]) - r_ * .006 if h_[0] else p))
    print('LOW lining', s, 'arm starts', round(u0_, 4), 'inner ring at', round(ud_, 4), 'notch', round(nt, 4))
    for i in range(M_):
        j = (i + 1) % M_; quad([IN[i], IN[j], DP[j], DP[i]])
        if i % 2: quad([H0[i], H0[j], IN[j], IN[i]]); continue
        o1, o2, i1, i2 = (put_(sh + d * float(TL[i // 2]) + rad_[k] * f) for k, f in ((i, 1.02), (j, 1.02), (i, .95), (j, .95))); quad([H0[i], H0[j], o2, o1]); quad([o1, o2, i2, i1]); quad([i1, i2, IN[j], IN[i]]); quad([H0[i], o1, i1, IN[i]]); quad([o2, H0[j], IN[j], i2])
me = bpy.data.meshes.new('Tunic_low'); me.from_pydata(tv, [], tq); me.materials.append(bpy.data.materials['cloth']); O['Tunic'].data = me
rim = lambda y: 1.2045 - .212 * y; gv = lambda n, U: np.array([v.co[:] for v in O[n].data.vertices])[:O[n]['grid'][0] * O[n]['grid'][1]].reshape(O[n]['grid'][0], -1, 3)[:, :U]; _b = gv('Beard', O['Beard']['front']); hb = np.concatenate([_b[0], _b[:120, 0], _b[:120, -1]])
cut('Skin', lambda c, n: c.z > rim(c.y) + .013 or c.z < 1.042 or (c.y < -.075 and under(['Beard'], c, n, .07) and np.linalg.norm(hb - np.array(c), axis=1).min() > .024))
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
        if len(comp) > 150 and c[1] < -.05 and c[2] < 1.20: drop += comp      # mouth and the sheet behind the nose
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
for v in O['Skin'].data.vertices: v.co = Vector(fi(np.array(v.co)))      # the face is thinned in the frame it was sculpted in
HS = bvh('Skin'); _m = O['Skin'].data.copy(); O_HS = _m.vertices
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
def rows(name, R2, S2, wantr=None, wants=None, sharp=.6, edit=None):
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); q = v[idx(v, R2, cv, 0, wantr, sharp)][:, idx(v, S2, cu, 1, wants, sharp)]; q = q if edit is None else edit(q.copy()); R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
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
def lay_on(name, on, high, edges=False):
    """Rows of a strand (7 columns, the fourth is its back) laid on the low meshes under it: high[row] = how far its two crests stand out, negative = sunk in."""
    o = O[name]; T = [bvh(x) for x in on]; v = np.array([x.co[:] for x in o.data.vertices]); pr = (.80, 1., 0, None, 0, 1., .94)
    for r, m in enumerate(high):
        if m is None: continue
        q_ = v[r * 7:r * 7 + 7]; q_[:, [0, 2]] = q_[:, [0, 2]].mean(0) + (q_[:, [0, 2]] - q_[:, [0, 2]].mean(0)) * (1, 1, 1, 1, 1, .95, .82, .55, .15)[r]
        for c in ((2, 3, 4) if edges else range(7)):
            x = v[r * 7 + c]; g_ = ((0, 0), (.006, 0), (-.006, 0), (0, .007), (0, -.007)) if m > 0 and pr[c] else ((0, 0),); h = [t.ray_cast(Vector((x[0] + a_, -.5, x[2] + b_)), Vector((0, 1, 0)))[0] for t in T for a_, b_ in g_]; y = min(q.y for q in h if q); x[1] = y + (.008 if pr[c] is None else .0036) if not pr[c] else y - (m * pr[c] if m > 0 else m - .001 * (pr[c] < 0))
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
def face_d(c):
    d = .12 + .55 * (c.y < -.085) * (abs(c.x) < .062); a = abs(c.x); d += .75 * math.exp(-(math.hypot(a - .032, (c.z - 1.160) * 1.5) / .019) ** 2) + .30 * math.exp(-((c.z - 1.1668 - .40 * (a - .010)) / .007) ** 2) * (a < .052) + .60 * math.exp(-(math.hypot(a - .040, c.z - 1.128) / .024) ** 2) + .55 * math.exp(-(math.hypot(a, c.z - 1.120) / .021) ** 2) + .40 * math.exp(-(math.hypot(a / 2, c.z - 1.092) / .012) ** 2) + .16 * (a > .078) * (c.z > 1.09); return .05 + .85 * min(d, 1.02)
cut('Skin', lambda c, n: inside(c, 1, 1.002) or inside(c, -1, 1.002)); collapse('Skin', 1400, face_d); bm = bmesh.new(); bm.from_mesh(O['Skin'].data)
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
    vv, f, m_ = eyeball(k, [PUPIL, IRIS, .0143], 10); old = O[f'Eye.{s}'].data; e_ = bpy.data.meshes.new(f'Eye.{s}'); e_.from_pydata([tuple(map(float, q)) for q in fw(vv)], [], f); [e_.materials.append(x) for x in old.materials]; e_.polygons.foreach_set('material_index', m_); O[f'Eye.{s}'].data = e_
bm.to_mesh(O['Skin'].data); bm.free()
for s in 'LR':
    # the round fingertips keep their points
    tips_ = [JB[f'finger{i}-3.{s}'][1] for i in range(1, 6)]; collapse(f'Hand.{s}', 860 if s == 'R' else 760, lambda c: .25 + .75 * max(math.exp(-(np.linalg.norm(np.array(c) - t) / .013) ** 2) for t in tips_)); collapse(f'Arm.{s}', 300); rows(f'Moustache.{s}', 10, 7, [0, 7, 17, 28, 38, 48, 58, 68, 79], [2, 7, 14, 28, 42, 49, 53]); rows(f'Brow.{s}', 0, 0, [0, 8, 21, 36, 50, 59], [0, 7, 16, 32, 41])
    for i in range(1, 6):                                  # a flat cut end becomes a round tip
        p0, p1 = JB[f'finger{i}-3.{s}']; ax_ = (p1 - p0) / np.linalg.norm(p1 - p0); hv = O[f'Hand.{s}'].data.vertices; q_ = np.array([v.co[:] for v in hv]) - p0; t_ = q_ @ ax_; r_ = q_ - np.outer(t_, ax_); near = (np.linalg.norm(r_, axis=1) < .016) & (t_ > -.002); tm_ = t_[near].max()
        for k in np.nonzero(near & (t_ > tm_ - .0045))[0]: hv[int(k)].co = Vector(p0 + ax_ * (t_[k] + .0008) + r_[near & (t_ > tm_ - .0045)].mean(0) * .34 + r_[k] * .66)
    rows(f'Bracer.{s}', 2, 12, [0, 1, 2, 22, 41, 42, 43], np.arange(12) * 6); rows(f'Bracer_top.{s}', 5, 12, [0, 6, 17, 29], np.arange(12) * 6); rows(f'Bracer_low.{s}', 5, 12, [0, 6, 17, 29], np.arange(12) * 6)
    rows(f'Boot.{s}', 0, 0, [30, 46, 56, 64, 71, 77, 83, 89, 95, 101, 108, 116, 126, 136, 145, 149, 151, 153], np.arange(18) * 96 / 18); rows(f'BootCuff.{s}', 0, 0, [0, 1, 3, 11, 21, 30, 32, 34, 35], np.arange(14) * 120 / 14); rows(f'BootSole.{s}', 0, 0, [0, 2, 3, 6], [0, 4, 11, 20, 30, 40, 48, 54, 59, 60, 65, 71, 79, 89, 99, 108, 115, 119])
    rows(f'Leg.{s}', 0, 0, [0, 20, 38, 50, 59, 68, 78, 89], np.arange(10) * 7.2)
rows('Collar', 0, 0, [0, 2, 7, 13, 24, 37, 50, 62, 66, 70], np.arange(24) * 8); rows('Helm', 0, 0, [0, 1, 2, 15, 25, 35, 45, 54, 62], np.arange(24) * 6); rows('Band', 8, 0, wants=np.arange(24) * 6); rows('Knob', 0, 0, [3, 10, 17, 26, 33], np.arange(10) * 4); rows('Spike', 3, 8)
U_, K_, NM_ = O['Beard']['front'], O['Beard']['lock'], O['Beard']['masses']; c = [x for l_, q_ in enumerate(((0, .5), (0, .32, .66), (0, .5), (0, .34, .68), (0, .5), (0, .34, .70), (0, .5), (0, .5))) for x in (l_ + np.array(q_)) * K_] + [U_ - 1]; bk = [x * K_ for x in (7.4, 6.4, 5.2, 4., 2.8, 1.6, .6)]
rows('Beard', 0, 0, [0, 8, 18, 30, 44, 60, 78, 97, 116, 134, 150, 161, 169], np.r_[c, 2 * U_ - 1 - np.array(bk)])
def beard_under():                                       # no ridge of the beard comes through the upper two thirds of the moustache
    me = O['Beard'].data; T = [bvh(f'Moustache.{t}') for t in 'LR']; n_ = 0
    for it in range(6):
        up = {}
        for ids in [(v.index,) for v in me.vertices] + [tuple(e.vertices) for e in me.edges]:
            for q in ((.5,) if len(ids) < 2 else (.25, .5, .75)):
                c = me.vertices[ids[0]].co.lerp(me.vertices[ids[-1]].co, q)
                if not 1.080 < c.z < 1.140 or c.y > -.12: continue
                for t in T:
                    h = t.ray_cast(Vector((c.x, -.5, c.z)), Vector((0, 1, 0)))[0]
                    if h and c.y < h.y + .0015 and h.y < c.y + .012:
                        for i in ids: up[i] = max(up.get(i, 0), h.y + .0025 - c.y)
        for i, a_ in up.items(): me.vertices[i].co.y += min(a_, .006)
        n_ += len(up)
        if not up: break
    print('LOW beard points under the moustache', n_, 'rounds', it + 1)
for v in O['Skin'].data.vertices: v.co = Vector(fw(np.array(v.co)))
[lay_on(f'Moustache.{t_}', ('Beard', 'Skin'), [None, None, .0100, .0095, .0080, .0055, .0020, -.0040, -.0120]) for t_ in 'LR']; beard_under(); [lay_on(f'Moustache.{t_}', ('Beard', 'Skin'), [None, .01, .01, .01, .01, .01, .01, .01, None], True) for t_ in 'LR']      # its edges back into the beard
t_ = O['Hair']['tie']; rows('Hair', 0, 0, [0, t_ - 12, t_, t_ + 14, t_ + 32, 98, 122, 146, 169], np.arange(12) * 128 / 12); UH = O['HairCap']['front']; hc = 2 * UH - 1
rows('HairCap', 0, 0, [0, 18, 36, 54, 71, 89], np.r_[np.linspace(0, UH - 1, 19), hc - np.array([.93, .75, .5, .25, .07]) * (UH - 1)]); rows('HairRings', 0, 0, [0, 3, 6, 9, 12, 15, 18], np.arange(10) * 3.2); outward(O['HairRings'], np.mean([v.co[:] for v in O['HairRings'].data.vertices], 0))      # too coarse for the vote of rows()
rows('Belt', 0, 0, [0, 2, 14, 16], np.arange(20) * 10); rows('Buckle', 0, 0, np.arange(8), [0, 2, 4, 6]); rows('Buckle_pin', 0, 0, [0, 1, 2], [0, 3, 6, 8]); TE = np.array(O['Skirt']['tabs']).reshape(-1, 2); cs, pr_ = [], []; M_ = O['Skirt']['grid'][1]
for i, (a_, b_) in enumerate(TE):                          # columns: both sides of every tab edge, the middle of the tab, one more in a wide gap
    n_ = TE[(i + 1) % len(TE), 0] + (M_ if i == len(TE) - 1 else 0); cs += [a_ - 1, a_, (a_ + b_) // 2, b_ - 1, b_] + ([(b_ + n_) // 2] if n_ - b_ > 28 else [])
cs = np.array(cs) % M_; o_ = np.argsort(cs); cs = cs[o_]; want_r = [12, 50, 92, 124, 149, 151, 152, 154]
def hem_(q):                                               # above the tabs the two columns of an edge are one
    for k in range(len(cs)):
        j = (k + 1) % len(cs)
        if (cs[j] - cs[k]) % M_ == 1: q[[0, 1, 2, 3, 6, 7], j] = q[[0, 1, 2, 3, 6, 7], k]
    return q
rows('Skirt', 0, 0, want_r, cs, edit=hem_)
def settle():                                              # leather lies on the cloth with its edges and faces too
    q0 = Vector((0, -.005, .900)); me = O['Collar'].data; T = [bvh('Tunic')]; n_ = 0
    for i in range(24, 24 * 7):                            # and it does not stand off: rim close to the cloth, the rows above a little less
        d = me.vertices[i].co - q0; l = d.length; d.normalize(); h = T[0].ray_cast(q0 + d * .5, -d, .5); g_ = l - (.5 - h[3]) if h[0] else 0; m_ = .0065 + .0035 * (i // 24 - 1)
        if g_ > m_: me.vertices[i].co -= d * (g_ - m_)
    for it in range(10):
        up = {}
        for ids in [tuple(p.vertices) for p in me.polygons] + [tuple(e.vertices) for e in me.edges] + [(i,) for i in range(len(me.vertices))]:
            if min(ids) < 24: continue
            c = sum((me.vertices[i].co for i in ids), Vector()) / len(ids); d = c - q0; l = d.length; d.normalize()
            for t in T:
                h = t.ray_cast(q0 + d * .5, -d, .5)
                if h[0] and .5 - h[3] + .0035 > l + 1e-4:
                    for i in ids: up[i] = max(up.get(i, 0), .5 - h[3] + .0035 - l)
        for i, a_ in up.items(): d = me.vertices[i].co - q0; me.vertices[i].co += d.normalized() * min(a_, .02)
        n_ += len(up)
        if not up: break
    print('LOW collar points lifted', n_, 'rounds', it + 1); q0 = np.array([0, YC, 0]); me = O['Belt'].data; T = [bvh('Tunic'), bvh('Skirt')]; n_ = 0
    for it in range(8):
        up = {}
        for ids in [tuple(p.vertices) for p in me.polygons] + [tuple(e.vertices) for e in me.edges]:
            c = np.mean([me.vertices[i].co[:] for i in ids], 0); d = c - q0; d[2] = 0; l = np.linalg.norm(d); d /= l; o_ = np.array([0, YC, c[2]])
            for t in T:
                h = t.ray_cast(Vector(o_ + d * .4), Vector(-d), .4)
                if h[0] and .4 - h[3] + (.0030 if abs(c[2] - .674) < .043 else -.001) > l + 1e-4:
                    for i in ids: up[i] = max(up.get(i, 0), .4 - h[3] + .0030 - l)
        for i, a_ in up.items(): v = me.vertices[i].co; d = Vector((v.x, v.y - YC, 0)).normalized(); v += d * min(a_, .01)
        n_ += len(up)
        if not up: break
    print('LOW belt points moved out', n_, 'rounds', it + 1)
settle()
def neck():
    me = O['Collar'].data; q0 = Vector((0, -.005, .900))
    for i in range(24): d = me.vertices[i + 24].co - q0; me.vertices[i].co = me.vertices[i + 24].co - d.normalized() * .020      # the lip under the rim goes down into the cloth: no look through between leather and shoulder
    me = O['Skin'].data; n_ = 0
    for v in me.vertices:                                  # the nape stays inside collar and hair
        if v.co.y > -.03 and 1.03 < v.co.z < 1.112:
            r = math.hypot(v.co.x, v.co.y + .005); k = (1 - max(0., (v.co.z - 1.098) / .014)); lim = .079
            if r > lim: f = 1 + (lim / r - 1) * k; v.co.x *= f; v.co.y = (v.co.y + .005) * f - .005; n_ += 1
    bm = bmesh.new(); bm.from_mesh(me); vs = [bm.verts.new((x * .038, -.070 + y * .022, 1.096 + z * .020)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]      # the throat behind the beard is open in the game mesh: a plug
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): f_ = bm.faces.new([vs[j] for j in q]); f_.material_index = next(f.material_index for f in bm.faces)
    bm.to_mesh(me); bm.free(); print('LOW nape points drawn in', n_)
neck()
def duck():
    me = O['Tunic'].data; T = bvh('Collar'); q0 = Vector((0, -.005, .900)); n_ = 0; cv_ = [v.co for v in O['Collar'].data.vertices]; edge_ = np.array([v[:] for v in cv_])[np.arange(24, 48)]
    for v in me.vertices:
        if v.co.z < .93 or abs(v.co.x) > .225: continue
        d = (v.co - q0).normalized(); h = T.ray_cast(q0 + d * .5, -d, .5)
        if h[0] is not None and np.linalg.norm(edge_ - np.array(v.co), axis=1).min() > .034: v.co = v.co - d * .012; n_ += 1
    print('LOW cloth points set back under the leather', n_)
duck()
def studs(name, pts, on, r, m, h=.8):
    t = bvh(on); vv, f = [], []
    for p in pts:
        q, n_, _, _ = t.find_nearest(Vector(p)); n_ = np.array(n_); n_ = n_ if n_ @ (np.array(p) - [0, -.03, p[2] - .03]) > 0 else -n_; q = np.array(q); x = np.cross(n_, (0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(n_, x); b = len(vv); vv += [q - n_ * .001 + r * (math.cos(a_) * x + math.sin(a_) * y) for a_ in np.arange(6) * math.pi / 3] + [q + n_ * r * h]; f += [(b + i, b + (i + 1) % 6, b + 6) for i in range(6)]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in vv], [], f); me.materials.append(bpy.data.materials[m]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); O[name] = o; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    if sum(np.array(x.normal) @ (np.array(x.calc_center_median()) - [0, -.03, x.calc_center_median().z - .03]) for x in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
studs('CollarStud', HP['studs'], 'Collar', .0088, 'gold'); studs('BandStud', HP['rivets'], 'Band', .0072, 'steel')
def unfold(name):
    me = O[name].data; n_ = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary and not (name == 'Skin' and any(inside(Vector(fi(np.array(v.co))), k, 1.1) for k in (1, -1)))}      # armpit and lids are folds on purpose
        if it == 0: n_ = len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
for n in ('Skin', 'Hand.L', 'Hand.R'): unfold(n)
for v in O['Skin'].data.vertices: v.co = Vector(fi(np.array(v.co)))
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
flip_cheeks()
def face_normals():                                      # the face takes the soft normals of the detailed one: no shading streaks across its few triangles
    me = O['Skin'].data; q = np.array([v.co[:] for v in O_HS]); fn = np.array([v.normal[:] for v in O_HS]); out = []
    for v in me.vertices:
        c = np.array(v.co)
        if not (c[1] < -.02 and 1.085 < c[2] < 1.215) or any(inside(v.co, k, 1.25) for k in (1, -1)): out.append((0, 0, 0)); continue
        w = np.exp(-(((q - c) ** 2).sum(1)) / .0070 ** 2); m = (w[:, None] * fn).sum(0); out.append(tuple(m / (np.linalg.norm(m) + 1e-12)))
    for v in me.vertices: v.co = Vector(fw(np.array(v.co)))
    out = np.array(out) / HT_S; out /= np.linalg.norm(out, axis=1)[:, None] + 1e-12
    a = me.attributes.new('face_n', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array(out, 'f4').ravel())
face_normals()
for s in 'LR':                                             # the arm stays inside its bracer: what lies under the leather gives way by up to 6 mm
    e, w_ = JB['lowerarm01.' + s][0], JB['wrist.' + s][0]; d = (w_ - e) / np.linalg.norm(w_ - e); t_ = lambda n: (np.array([v.co[:] for v in O[n].data.vertices]) - e) @ d; t0, t1 = float(t_(f'Bracer_top.{s}').mean()), float(t_(f'Bracer_low.{s}').mean()); print('LOW bracer from', round(t0, 3), 'to', round(t1, 3), 'of', round(float(np.linalg.norm(w_ - e)), 3))
    for n in (f'Arm.{s}', f'Hand.{s}'):
        for v in O[n].data.vertices:
            q = np.array(v.co) - e; u = q @ d; r = q - d * u; l = np.linalg.norm(r); k = ss(t0 + .004, t0 + .018, u) * ss(t1 - .004, t1 - .018, u); v.co = Vector(e + d * u + r * (1 - .006 * k / max(l, 1e-6)))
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
def close(name, test):                                    # a face over every open border whose loop passes test(points), wound like its neighbours
    me = O[name].data; bm = bmesh.new(); bm.from_mesh(me); name == 'Beard' and bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); n0 = len(bm.faces); left = {e for e in bm.edges if e.is_boundary}
    while left:
        e = left.pop(); L = [e]; v0, v = e.verts
        while v is not v0:
            q = next((x for x in v.link_edges if x in left), None)
            if q is None: break
            left.discard(q); L.append(q); v = q.other_vert(v)
        C = np.array([v_.co[:] for x in L for v_ in x.verts])
        if v is not v0 or len(L) < 3: print('LOW open chain', name, len(L)); continue
        if not test(C): continue
        ring = [L[0].verts[0]]
        for x in L[:-1]: ring.append(x.other_vert(ring[-1]))
        l = L[0].link_loops[0]; ring = ring if l.vert is not ring[0] else ring[::-1]
        parts, st = [], []
        for x in ring:                                     # a border that touches itself is cut into simple rings
            if x in st: k_ = st.index(x); parts.append(st[k_:]); st = st[:k_]
            st.append(x)
        for r_ in parts + [st]:
            if len(r_) < 3: continue
            f = bm.faces.new(r_); f.material_index = l.face.material_index; f.smooth = True; bmesh.ops.triangulate(bm, faces=[f], ngon_method='BEAUTY')
    print('LOW closed', name, len(bm.faces) - n0, 'triangles'); bm.to_mesh(me); bm.free()
close('Skin', lambda C: len(C) < 130 and C[:, 1].max() < -.105 and C[:, 2].min() > 1.10 and C[:, 2].max() < 1.166 and np.ptp(C[:, 2]) < .013)      # under the nose and between the lips: seen from below past the moustache
close('Beard', lambda C: True)                             # the lower edge, front against back
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data)
    if n == 'Tunic':                                       # the shorter diagonal of every quad, the same on both sides
        for f in [f for f in bm.faces if len(f.verts) == 4]: a, b, c, d = f.verts; l1, l2 = (a.co - c.co).length, (b.co - d.co).length; bmesh.utils.face_split(f, *((a, c) if l1 <= l2 else (b, d)))
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); k = n.split('.')[0]
    for p in o.data.polygons: p.use_smooth = True; p.material_index = p.material_index if k == 'Eye' else 0
    if k not in ('Skin', 'Hand', 'Arm', 'Leg', 'Tunic', 'Beard', 'Hair', 'Moustache', 'Brow', 'Boot'): o.data.set_sharp_from_angle(angle=math.radians({'Skirt': 80, 'Buckle': 40, 'Collar': 60}.get(k, 62)))
    if k in ('Beard', 'Moustache'):                        # furrows between locks stay furrows in the shading
        bm = bmesh.new(); bm.from_mesh(o.data)
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle_signed(0) < -math.radians(26) and max(q.co.z for q in e.verts) < 1.10: e.smooth = False
        bm.to_mesh(o.data); bm.free()
    if n == 'Skin': a = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.attributes['face_n'].data.foreach_get('vector', a); o.data.normals_split_custom_set_from_vertices(a.reshape(-1, 3).tolist())
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
