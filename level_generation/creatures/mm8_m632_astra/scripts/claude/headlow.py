"""The game mesh of the head: grids keep chosen rows and columns, the skin is thinned by quadric collapse with the lids rebuilt by hand; what beard, hair and helmet always hide is removed.
Method from the accepted mm6_dwa1_opus/scripts/low.py. Reads work/claude/head.blend, writes work/claude/head_parts.npz: every part detailed and low in the bind pose of the rig
(mm, x his left, y forward, z up)."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[2]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/claude/head.blend')); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
_h = (P / 'scripts/claude/helpers.py').read_text(); exec(_h[_h.index('def outward'):_h.index('def spline')]); exec(_h[_h.index('HT_S = '):]); exec((P / 'scripts/claude/eyelid.py').read_text())
def bind_(p): q = (np.asarray(p, float) - [0, -.109, 1.205]) * 1.31 + [0, -.172, 1.109]; return q * [1000, -1000, 1000]      # head frame -> bind pose of the rig
def tris(o): me = o.data; me.calc_loop_triangles(); return bind_([v.co[:] for v in me.vertices]), np.array([t.vertices[:] for t in me.loop_triangles])[:, ::-1], np.array([t.material_index for t in me.loop_triangles])
HI = {n: tris(o) for n, o in O.items()}
def bvh(n): o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
B = {n: bvh(n) for n in ('Beard', 'HairCap')}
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
gv = lambda n, U: np.array([v.co[:] for v in O[n].data.vertices])[:O[n]['grid'][0] * O[n]['grid'][1]].reshape(O[n]['grid'][0], -1, 3)[:, :U]; _b = gv('Beard', O['Beard']['front']); hb = np.concatenate([_b[0], _b[:120, 0], _b[:120, -1]]); _k = gv('HairCap', O['HairCap']['front']); hk = np.concatenate([_k[:, 0], _k[:, -1], _k[45:, ::6].reshape(-1, 3)[:0]])
cut('Skin', lambda c, n: c.z > 1.249 or c.z < 1.062 or (c.y < -.075 and under(['Beard'], c, n, .07) and np.linalg.norm(hb - np.array(c), axis=1).min() > .024) or (c.y > -.01 and c.z > 1.196 and under(['HairCap'], c, n, .07) and np.linalg.norm(hk - np.array(c), axis=1).min() > .020))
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
cut('Skin', lambda c, n: inside(c, 1, 1.002) or inside(c, -1, 1.002)); collapse('Skin', 1040, face_d); bm = bmesh.new(); bm.from_mesh(O['Skin'].data)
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
for s in 'LR': rows(f'Moustache.{s}', 10, 7, [0, 7, 17, 28, 38, 48, 58, 68, 79], [2, 7, 14, 28, 42, 49, 53]); rows(f'Brow.{s}', 0, 0, [0, 8, 21, 36, 50, 59], [0, 7, 16, 32, 41])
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
for s in 'LR':                                             # the skin between two kept rows stays under the brow
    me = O[f'Brow.{s}'].data; T = bvh('Skin')
    for it in range(8):
        up = {}
        for ids in [tuple(p.vertices) for p in me.polygons] + [tuple(e.vertices) for e in me.edges]:
            c = sum((me.vertices[i].co for i in ids), Vector()) / len(ids); h_ = T.ray_cast(Vector((c.x, -.5, c.z)), Vector((0, 1, 0)))[0]; n_ = np.mean([me.vertices[i].co.y for i in ids])
            if h_ and h_.y < c.y + .0012 and c.y < h_.y + .0045:
                for i in ids: up[i] = max(up.get(i, 0), c.y - h_.y + .0016)
        for i, a_ in up.items(): me.vertices[i].co.y -= min(a_, .004)
        if not up: break
UH = O['HairCap']['front']; hc = 2 * UH - 1; rows('HairCap', 0, 0, [0, 18, 36, 54, 71, 89], np.r_[np.linspace(0, UH - 1, 17), hc - np.array([.93, .75, .5, .25, .07]) * (UH - 1)])
out = {}
for n, o in O.items():
    v, f, m = tris(o); a, b, c = HI[n]; out.update({n + '|v': v, n + '|f': f, n + '|m': m, n + '|hv': a.astype('f4'), n + '|hf': b, n + '|hm': c})
np.savez_compressed(P / 'work/claude/head_parts.npz', **out); print('LOWHEAD', {n: len(out[n + '|f']) for n in O}, sum(len(out[n + '|f']) for n in O))
