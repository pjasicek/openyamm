"""Step 2a: the game mesh. Sheets are thinned by their own rows and columns, the rest by quadric collapse; what other parts always hide is
removed; linings are exact inner copies of the outer sheet. Writes work/low.blend: one object per part, triangulated."""
import bpy, bmesh, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def co(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def bvh(n): return BVHTree.FromPolygons(co(O[n]).tolist(), [p.vertices[:] for p in O[n].data.polygons])
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
O['Beard'].data = O['BeardSm'].data; bpy.data.objects.remove(O.pop('BeardSm')); [bpy.data.objects.remove(O.pop('Brow' + s)) for s in ('.L', '.R')]      # the game beard comes from the broad locks alone; brows are painted
B = {n: bvh(n) for n in ('Skin', 'Mantle', 'Roll', 'Belt', 'Skirt', 'Top', 'Beard', 'Hair', 'Shoe.L', 'Shoe.R')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median(), f.normal)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def inside(t, p, d=.0): h = t.find_nearest(p); return h[0] is not None and (p - h[0]).dot(h[1]) < -d
# ---------------------------------------------------------------- hidden surface
wz = co(O['Belt'])[:, 2]; WZ = (wz.min() + wz.max()) / 2
cut(O['Top'], lambda c, n: (c.z < WZ - .020 and abs(c.x) < .30) or (c.z > 1.47 and abs(c.x) < .135 and B['Mantle'].ray_cast(c + n * .001, Vector((0, 0, 1)), .12)[0] is not None and B['Mantle'].ray_cast(c + n * .001, n, .07)[0] is not None ))
MZ = co(O['Eye.L'])[:, 2].mean() - .072; bm = bmesh.new(); bm.from_mesh(O['Skin'].data); bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, 1.572), plane_no=(0, 0, 1), clear_inner=True); bm.to_mesh(O['Skin'].data); bm.free()
def behind(c, n):                                          # inside of the mouth: more than 3 mm behind the first skin seen from the front
    if not (abs(c.x) < .045 and abs(c.z - MZ) < .024 and c.y < -.09): return False
    h = B['Skin'].ray_cast(Vector((c.x, -.5, c.z)), Vector((0, 1, 0))); return h[0] is not None and c.y > h[0].y + .003
cut(O['Skin'], behind); bm = bmesh.new(); bm.from_mesh(O['Skin'].data); ed = [e for e in bm.edges if e.is_boundary and all(abs(v.co.x) < .040 and abs(v.co.z - MZ) < .016 and v.co.y < -.10 for v in e.verts)]; f0 = len(bm.faces); r_ = bmesh.ops.holes_fill(bm, edges=ed, sides=0); print('lips closed, faces added', len(bm.faces) - f0, 'edges', len(ed)); [f.normal_flip() for f in r_['faces'] if (f.normal_update() or f.normal.y) > 0]; bm.to_mesh(O['Skin'].data); bm.free()
for s in ('.L', '.R'):
    cut(O['Eye' + s], lambda c, n: n.y > -.35); cut(O['Shoe' + s], lambda c, n: c.z > .235 or c.z < .016)
# ---------------------------------------------------------------- thinning
def pick(v, S2, cu, hide=1.0):
    d = np.linalg.norm(np.diff(v, axis=1, append=v[:, :1]), axis=2).mean(0); t = np.roll(v, -1, 1) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0); S = v.shape[1]
    if not cu: d[-1] = 0; b[0] = b[-1] = 0
    w = b / b.sum() * .55 + d / d.sum() * .45; w = w * np.where(v[-1, :, 1] > .10, hide, 1); w /= w.sum();      # hide < 1: fewer columns behind, where the cape covers the robe
    c = np.cumsum(w) - w[0]; return np.unique([np.argmin(abs(c - q)) for q in (np.arange(S2) / S2 * (c[-1] + w[0]) if cu else np.linspace(0, c[-1], S2))])
def gridlow(name, R2, S2, si=None, hide=1.0):
    """Keep chosen rows (a count or a list of fractions) and the columns where the sheet bends most; faces keep the orientation of the detailed sheet."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = co(o)[:R * S].reshape(R, S, 3); fr = np.linspace(0, 1, R2) if np.isscalar(R2) else np.asarray(R2); ri = np.unique((fr * (R if cv else R - 1)).round().astype(int)); ri = ri[ri < R]; si = pick(v[ri], S2, cu, hide) if si is None else si; o['si'] = [int(x) for x in si]; q = v[ri][:, si]; r_, s_ = q.shape[:2]; f = []
    for r in range(r_ if cv else r_ - 1):
        for s in range(s_ if cu else s_ - 1): f.append((r * s_ + s, r * s_ + (s + 1) % s_, (r + 1) % r_ * s_ + (s + 1) % s_, (r + 1) % r_ * s_ + s))
    if c0: f.append(tuple(range(s_))[::-1])
    if c1: f.append(tuple((r_ - 1) * s_ + s for s in range(s_)))
    p0 = o.data.polygons[(R // 2) * (S if cu else S - 1) + 3]; a = [i for i in p0.vertices]; flip = a.index(p0.vertices[0]) and False; h = v[(R // 2)]; ns = np.array(p0.normal); i_ = tuple(p0.vertices); r0, s0 = i_[0] // S, i_[0] % S
    ref = np.cross(v[(R // 2), (s0 + 1) % S] - v[(R // 2), s0], v[min(R // 2 + 1, R - 1), s0] - v[(R // 2), s0]); pr = min(o.data.polygons, key=lambda p: (Vector(v[(R // 2), s0]) - p.center).length); sgn = np.sign(ref @ np.array(pr.normal))
    if sgn < 0: f = [x[::-1] for x in f]
    ms = list(o.data.materials); me = bpy.data.meshes.new(name + '_low'); me.from_pydata(q.reshape(-1, 3).tolist(), [], f); me.materials.append(ms[0]); o.data = me; return q, sgn
def shell(name, inner, off, q, sgn, rows=None, cols=None, sides=(1, 1, 1)):
    """Inner copy of a low sheet and the narrow strip that joins both along left, right and bottom edge. rows/cols: only this part of the copy."""
    o = O[name]; me = o.data; me.update(); r_, s_ = q.shape[:2]; n = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('normal', n); n = n.reshape(r_, s_, 3); p = q - n * off; V = np.vstack([q.reshape(-1, 3), p.reshape(-1, 3)]); k = r_ * s_; f = [tuple(x.vertices) for x in me.polygons]; inn = []
    for r in range(r_ - 1):
        for s in range(s_ - 1):
            if (rows is None and cols is None) or (rows is not None and r >= r_ - 1 - rows) or (cols is not None and (s < cols or s >= s_ - 1 - cols)): x = (r * s_ + s, r * s_ + s + 1, (r + 1) * s_ + s + 1, (r + 1) * s_ + s); inn.append(tuple(k + i for i in (x[::-1] if sgn > 0 else x)))
    st = [((r + 1) * s_, r * s_) for r in range(r_ - 1)] * sides[0] + [(r * s_ + s_ - 1, (r + 1) * s_ + s_ - 1) for r in range(r_ - 1)] * sides[1] + [((r_ - 1) * s_ + s + 1, (r_ - 1) * s_ + s) for s in range(s_ - 1)] * sides[2]; strip = [((b, a, k + a, k + b) if sgn > 0 else (a, b, k + b, k + a)) for a, b in st]
    def build(nm, faces, m): u, i = np.unique([y for x in faces for y in x], return_inverse=True); me = bpy.data.meshes.new(nm); me.from_pydata(V[u].tolist(), [], np.array(i).reshape(-1, 4).tolist()); me.materials.append(m); return me
    ms = me.materials[0]; O[name].data = build(name + '_low', f + strip, ms)
    if inner in O: m2 = O[inner].data.materials[0]; O[inner].data = build(inner + '_low', inn, m2)
    else: x = bpy.data.objects.new(inner, build(inner + '_low', inn, bpy.data.materials['lining'])); sc.collection.objects.link(x); O[inner] = x
def coarse_in(name, inner, q, sgn, rows, full, base, edge, step=2, cap=False):
    """Lining with fewer rows and columns than the sheet: it lies far enough inside to clear every fold it skips; its rim (offset `edge`) keeps all
    points of the sheet's rim, so nothing gapes. cap: closed at the top with a fan (nobody sees up into the robe)."""
    r_, s_ = q.shape[:2]; du = np.gradient(q, axis=1); dv = np.gradient(q, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; n *= 1 if np.sum(n[r_ // 2] * (q[r_ // 2] - q[r_ // 2].mean(0)) * [1, 1, 0]) > 0 else -1
    if name == 'Inner': n *= np.sign(-n[r_ // 2, s_ // 2, 1])
    ck = sorted({*range(0, s_ - 1, step), s_ - 1}); off = np.full((r_, s_), base)
    for a, b in zip(ck[:-1], ck[1:]):
        for s in range(a + 1, b): t = (s - a) / (b - a); d = (((1 - t) * q[:, a] + t * q[:, b] - q[:, s]) * n[:, s]).sum(1); d = np.maximum(d, 0) + base; off[:, a] = np.maximum(off[:, a], d); off[:, b] = np.maximum(off[:, b], d)
    off = np.minimum(off, .04); off[:, 0] = off[:, -1] = off[-1] = edge
    if full[-2]: off[-2] = np.where(np.isin(np.arange(s_), (0, s_ - 1)), edge, .009)
    if not cap: off[0] = edge
    p = q - n * off[..., None]; V = p.reshape(-1, 3); F = []
    for i in range(len(rows) - 1):
        A, B_ = rows[i], rows[i + 1]; cols = list(range(s_)) if full[i] and full[i + 1] else ck
        for a, b in zip(cols[:-1], cols[1:]):
            up = [(A, x) for x in (range(a, b + 1) if full[i] or (A == 0 and not cap) else (a, b))]; dn = [(B_, x) for x in (range(a, b + 1) if full[i + 1] or B_ == r_ - 1 else (a, b))][::-1]; rt = [(x, b) for x in range(A + 1, B_)] if b == s_ - 1 else []; lf = [(x, a) for x in range(A + 1, B_)][::-1] if a == 0 else []
            F.append([r * s_ + s for r, s in up + rt + dn + lf])
    if cap: V = np.vstack([V, p[rows[0]].mean(0) + [0, 0, .01]]); F += [[rows[0] * s_ + b, rows[0] * s_ + a, len(V) - 1] for a, b in zip(ck[:-1], ck[1:])] + [[rows[0] * s_ + ck[0], rows[0] * s_ + ck[-1], len(V) - 1]]
    c = len(F) // 3; m = V[F[c][:3]]; fn = np.cross(m[1] - m[0], m[2] - m[0]); r0, s0 = F[c][0] // s_, F[c][0] % s_
    if fn @ n[r0, s0] > 0: F = [f[::-1] for f in F]
    u, i = np.unique([y for f in F for y in f], return_inverse=True); L_ = np.cumsum([0] + [len(f) for f in F]); me = bpy.data.meshes.new(inner + '_low'); me.from_pydata(V[u].tolist(), [], [tuple(int(y) for y in i[a:b]) for a, b in zip(L_[:-1], L_[1:])]); mt = O[inner].data.materials[0] if inner in O else bpy.data.materials['lining']; me.materials.append(mt)
    if inner in O: O[inner].data = me
    else: x = bpy.data.objects.new(inner, me); sc.collection.objects.link(x); O[inner] = x
def collapse(name, n, dens=None, fac=.0003):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    for step in (24000, 7000):                             # weighted collapse of a very dense mesh stalls on folded faces: plain steps first
        if have > step * 1.2 and step > n * 1.5: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = step / have; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); have = len(o.data.polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens'); [g.add([i], float(np.clip(1 - dens(v), 0, 1)), 'REPLACE') for i, v in enumerate(co(o))]; m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear()
import json
JB = {k: np.array(a) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}; JT = {k: np.array(b) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
def hand_d(c, s):                                          # fingertips and knuckles need the points, the palm and the wrist do not
    a = min(np.linalg.norm(c - JT[f'finger{f}-3' + s]) for f in range(1, 6)); b = min(np.linalg.norm(c - JB[f'finger{f}-{j}' + s]) for f in range(1, 6) for j in (2, 3)); return .12 + .75 * math.exp(-(a / .012) ** 2) + .55 * math.exp(-(b / .013) ** 2)
def braid(s):
    """Game braid: four sides, one row per half plait; the sides swell in turn, so the outline reads as a plait of even thickness."""
    c = np.load(P / f'work/braid{s}.npy'); sg = 1 if s == '.L' else -1; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; x = np.r_[0, np.arange(.0065, L[-1] - .004, .013), L[-1]]; N = len(x) - 1; q = np.array([np.interp(x, L, c[:, i]) for i in range(3)]).T; t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.array([0, -1., 0]) - t * -t[:, 1:2]; n /= np.linalg.norm(n, axis=1)[:, None]; b = np.cross(t, n); V, F = [], []
    ph = 2 * np.pi * x / .078
    for i in range(N + 1):
        o_ = [max(math.sin(ph[i] + 2 * np.pi * k / 3) * sd for k in range(3)) for sd in (1, -1)]; w = [.0092 * a + (.0094 if a > .85 else .0074) for a in o_]; V += [q[i] + b[i] * w[0], q[i] + n[i] * .0128, q[i] - b[i] * w[1], q[i] - n[i] * .0115]
    for i in range(N):
        for k in range(4): F.append((i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k))
    F += [(3, 2, 1, 0), (N * 4, N * 4 + 1, N * 4 + 2, N * 4 + 3)]; me = bpy.data.meshes.new('Braid_low'); me.from_pydata([tuple(map(float, v)) for v in V], [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(O['Braid' + s].data.materials[0]); O['Braid' + s].data = me; print('braid rows', N + 1)
eyes = [co(O['Eye' + s]).mean(0) for s in ('.L', '.R')]
def face_d(c): e = min(np.linalg.norm(c - x) for x in eyes); return .22 + .45 * (c[1] < -.07) * (c[2] > eyes[0][2] - .10) + .55 * math.exp(-(e / .022) ** 2) + .40 * math.exp(-((abs(c[0]) / .03) ** 2 + ((c[2] - MZ) / .014) ** 2)) * (c[1] < -.10) + .25 * (abs(c[0]) > .075) * (c[2] > eyes[0][2] - .06)
def deep(t, c, d): h = t.find_nearest(Vector(c)); return h[0] is not None and (Vector(c) - h[0]).dot(h[1]) < -d
DET = {}                                                   # the closed detailed covers: a point is hidden only if both the detailed and the game's own hair cover it
def bury(name, cover, d):                                  # after the collapse: faces whose three corners all lie inside a cover
    v = co(O[name]); w = [any(deep(B[t], p, d(p) if callable(d) else d) and (t not in DET or deep(DET[t], p, .002)) for t in cover) for p in v]; bm = bmesh.new(); bm.from_mesh(O[name].data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(w[x.index] for x in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bm.to_mesh(O[name].data); print('bury', name, len(v), '->', len(bm.verts), 'tris', len(bm.faces)); bm.free()
def ear(c): return (abs(c[0]) > .076) * (-.06 < c[1] < .012) * (eyes[0][2] - .07 < c[2] < eyes[0][2] + .035)
def skin_d(c): return 0. if deep(B['Hair'], c, .003) or deep(B['Beard'], c, .003) else min(1., face_d(c) + .35 * math.exp(-((abs(c[0]) / .020) ** 2 + ((c[2] - eyes[0][2] + .042) / .016) ** 2)) * (c[1] < -.12) + .30 * ear(c))
collapse('Skin', 1770, skin_d, .0012); collapse('Hair', 840, lambda c: 0. if deep(B['Skin'], c, .001) else .5, .0006); collapse('Beard', 1260, lambda c: 0. if deep(B['Skin'], c, .001) else .45 + .30 * (c[2] > eyes[0][2] - .11) * (c[1] < -.09) - .30 * (c[1] > -.135) * (c[2] < eyes[0][2] - .14), .0005)
bm = bmesh.new(); bm.from_mesh(O['Beard'].data); jaw = [v for v in bm.verts if v.co.y > -.115 and 1.55 < v.co.z < 1.632]      # the corners of the mass behind the jaw stood out as spikes
for _ in range(10): new = {v: v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .5 for v in jaw}; [setattr(v, 'co', c) for v, c in new.items()]
bm.to_mesh(O['Beard'].data); bm.free(); print('jaw smoothed', len(jaw)); DET.update({k: B[k] for k in ('Hair', 'Beard')}); B.update(Hair=bvh('Hair'), Beard=bvh('Beard'))
near_mouth = lambda p: .009 if abs(p[0]) < .062 and abs(p[2] - MZ) < .050 and p[1] < -.085 else .0035      # the skin goes only where the game's own hair covers it, with a wide margin round lips and nostrils
bury('Skin', ('Hair', 'Beard'), near_mouth); bury('Hair', ('Skin',), .0025); bury('Beard', ('Skin',), .0025); B.update(DET)
for s in ('.L', '.R'):
    collapse('Eye' + s, 44); braid(s); collapse('Ring' + s, 44); collapse('Tassel' + s, 46); collapse('Hand' + s, 900 if s == '.L' else 670, lambda c, s=s: hand_d(c, s), .0010); collapse('Shoe' + s, 162); collapse('Shoe' + s + '_sole', 70); gridlow('Leg' + s, [.3, .6, 1], 7)
kt = co(O['Top']); sa = np.empty(len(kt), 'f4'); O['Top'].data.attributes['rimd'].data.foreach_get('value', sa); kd = KDTree(len(kt)); [kd.insert(v, i) for i, v in enumerate(kt)]; kd.balance()
el = [np.array(x) for x in ((.384, -.012, 1.268), (-.384, -.012, 1.268))]
collapse('Top', 1390, lambda c: .30 + .45 * math.exp(-(min(np.linalg.norm(c - e) for e in el) / .06) ** 2) + .35 * math.exp(-((abs(c[0]) - .19) / .05) ** 2) * (c[2] > 1.25) + .15 * (abs(c[0]) > .4))
o = O['Top']; me = o.data; me.update(); v = co(o); k_ = ss(wz.max() + .004, wz.max() - .016, v[:, 2]) * (np.abs(v[:, 0]) < .30); v[:, :2] = [0, .005] + (v[:, :2] - [0, .005]) * (1 - .06 * k_)[:, None]; me.vertices.foreach_set('co', v.astype('f4').ravel()); me.update();      # clear of the belt, whose few sides cut across the round
n = np.empty(len(v) * 3, 'f4'); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); d = np.array([sa[kd.find(x)[1]] for x in v]); ec = {}
for p in me.polygons:
    for a, b in zip(p.vertices, list(p.vertices)[1:] + [p.vertices[0]]): ec.setdefault((min(a, b), max(a, b)), []).append((a, b))
EW = {1: (np.array((.3838, -.0122, 1.2682)), np.array((.5295, -.0382, 1.0522))), -1: (np.array((-.3838, -.0122, 1.2682)), np.array((-.5295, -.0382, 1.0522)))}
def past(f): c = v[list(f)]; e, w = EW[1 if c[0, 0] > 0 else -1]; return ((c - e) @ ((w - e) / np.linalg.norm(w - e))).min() > .098      # the lining starts beyond the crease of the elbow, or it breaks through when the arm folds
bell = [tuple(p.vertices) for p in me.polygons if past(p.vertices) and np.mean(d[list(p.vertices)]) < .185 and abs(v[list(p.vertices)][:, 0]).min() > .34]; k = len(v); strip = [x[0] for x in ec.values() if len(x) == 1 and min(d[list(x[0])]) < .012 and abs(v[x[0][0], 0]) > .33]; V = np.vstack([v, v - n * .0055])
def build(nm, faces, m): u, i = np.unique([y for x in faces for y in x], return_inverse=True); me = bpy.data.meshes.new(nm); L = np.cumsum([0] + [len(x) for x in faces]); me.from_pydata(V[u].tolist(), [], [tuple(int(y) for y in i[a:b]) for a, b in zip(L[:-1], L[1:])]); me.materials.append(m); return me
m0 = me.materials[0]; m1 = O['SleeveIn'].data.materials[0]; f0 = [tuple(p.vertices) for p in me.polygons]; o.data = build('Top_low', f0 + [(b, a, k + a, k + b) for a, b in strip], m0); O['SleeveIn'].data = build('SleeveIn_low', [tuple(k + i for i in x[::-1]) for x in bell], m1)
# a ring of gathered cloth closes each bell behind its lining: from the lining's inner edge into the forearm
JW = {'L': ((.3838, -.0122, 1.2682), (.5295, -.0382, 1.0522)), 'R': ((-.3838, -.0122, 1.2682), (-.5295, -.0382, 1.0522))}; me = O['SleeveIn'].data; v = co(O['SleeveIn']); PV, PF = [*v], [tuple(p.vertices) for p in me.polygons]; rim = v[[]]; E = {(a, b) for f in PF for a, b in zip(f, f[1:] + f[:1])}; nx = {}; [nx.setdefault(b, a) for a, b in E if (b, a) not in E]; left = set(nx); loops = []
while left:
    L = [left.pop()]
    while nx.get(L[-1]) in left: L.append(nx[L[-1]]); left.discard(L[-1])
    loops.append(L)
top_rim = KDTree(len(strip)); [top_rim.insert(v_, i) for i, v_ in enumerate((V[k:])[[a for a, b in strip]])]; top_rim.balance()
for L in sorted(loops, key=len):
    if len(L) < 6 or np.mean([top_rim.find(v[i])[2] for i in L]) < .004: print('bell loop', len(L), 'is the rim or a slit'); continue
    e, w = map(np.array, JW['L' if v[L[0]][0] > 0 else 'R']); ax = w - e; ln = np.linalg.norm(ax); ax /= ln; r = v[L] - e; t = r @ ax; r = r - np.outer(t, ax); r /= np.linalg.norm(r, axis=1)[:, None] + 1e-9; c = np.median(t) / ln; ts = float(np.clip(c + .10, .42, .72)); b0 = len(PV); PV += [*(e + ax * ts * ln + r * .020)]; n_ = len(L); PF += [(L[(i + 1) % n_], b0 + (i + 1) % n_, b0 + i, L[i]) for i in range(n_)]; print('bell closed: loop', n_, 'at', round(float(c), 2), 'ring at', round(ts, 2))
mn = bpy.data.meshes.new('SleeveIn_plug'); mn.from_pydata([tuple(map(float, x)) for x in PV], [], [tuple(int(y) for y in f) for f in PF]); mn.materials.append(m1); O['SleeveIn'].data = mn; print('sleeve rim edges', len(strip), 'bell faces', len(bell))
q, sg = gridlow('Skirt', [.03, .13, .30, .48, .66, .83, .965, 1], 44, hide=.62); shell('Skirt', 'SkirtIn', .005, q, sg, rows=1, cols=2); coarse_in('Skirt', 'SkirtIn', q, sg, [1, 2, 3, 4, 5, 6, 7], [None] * 5 + [1, 1], .017, .005, step=2, cap=True)
q, sg = gridlow('Cape', [.0, .10, .22, .34, .46, .58, .70, .82, .93, 1], 32); shell('Cape', 'CapeIn', .0055, q, sg); coarse_in('Cape', 'CapeIn', q, sg, [0, 1, 3, 5, 7, 8, 9], [None] * 5 + [1, 1], .008, .0055, step=3)
q, sg = gridlow('Inner', [0, .15, .35, .55, .75, .92, 1], 15); coarse_in('Inner', 'InnerBack', q, sg, [0, 2, 4, 6], [None] * 4, .006, 0, step=3); bpy.data.objects.remove(O.pop('Lining'))
R = O['Mantle']['grid'][0]; h = R // 2; gridlow('Mantle', [x / (R - 1) for x in (0, 9, 18, 27, h - 2, h, R - 28, R - 19, R - 10)], 28); print('mantle rows', R, h); s_ = np.array(O['Mantle']['si']); n_ = O['Mantle_rim']['grid'][0]; gridlow('Mantle_rim', (s_ + .001) / n_, 5)      # the rim bends where the plate bends
gridlow('Roll', 18, 6); R = O['Collar']['grid'][0]; h = R // 2; gridlow('Collar', [x / R for x in (0, 6, 13, 19, h - 2, h + 1, h + 6, h + 12, h + 19, R - 1)], 19); s_ = np.array(O['Collar']['si']); gridlow('Collar_rim', s_ / (O['Collar_rim']['grid'][0] - 1), 5)
R = O['Belt']['grid'][0]; gridlow('Belt', [0, .12, .30, .70, .88, 1], 22); gridlow('Medal', [.05, .3, .55, .78, 1], 18)
def unfold(name):
    me = O[name].data; n_ = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .1: bad |= {v for v in f.verts if not v.is_boundary}
        n_ = n_ or len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
for n in ('Skin', 'Hand.L', 'Hand.R', 'Beard', 'Hair'): unfold(n)
tot = 0; cnt = {}
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if 'grid' in o: del o['grid']
    if 'si' in o: del o['si']
    for p in o.data.polygons: p.use_smooth = True
    o.vertex_groups.clear(); cnt[n] = len(o.data.polygons); tot += cnt[n]
print('LOW', tot, dict(sorted(cnt.items(), key=lambda x: -x[1]))); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend')); D = {}
for n, o in O.items(): D[n + '|v'] = co(o); D[n + '|f'] = np.array([p.vertices[:] for p in o.data.polygons]); D[n + '|c'] = np.tile(o.data.materials[0].diffuse_color[:3], (len(o.data.polygons), 1)); D[n + '|m'] = o.data.materials[0].name
np.savez(P / 'work/low.npz', **D)
