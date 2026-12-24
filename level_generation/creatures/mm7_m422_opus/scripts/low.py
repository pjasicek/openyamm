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
import json; sys.path.insert(0, str(P / 'scripts')); import face_low as FL
_h = (P / 'scripts/helpers.py').read_text(); exec(_h[_h.index('def spline('):_h.index('def frames(')])      # the same curves as the detailed parts
B = {n: bvh(n) for n in ('Belt', 'Skirt', 'Top', 'Hair', 'Shoe.L', 'Shoe.R', 'Shirt')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median(), f.normal)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def inside(t, p, d=.0): h = t.find_nearest(p); return h[0] is not None and (p - h[0]).dot(h[1]) < -d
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
def turn_in(name, S, rows, k, axes=(1, 1, 1)):
    v = co(O[name]).reshape(-1, S, 3)
    for r in rows: c = v[r].mean(0); v[r] = c + (v[r] - c) * (1 - (1 - k) * np.array(axes))
    O[name].data.vertices.foreach_set('co', v.ravel()); O[name].data.update()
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
JB = {k: np.array(a) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}; JT = {k: np.array(b) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}; EZ = JB['eye.L'][2]; NZ = JB['neck01'][2]
def hand_d(c, s):                                          # fingertips and knuckles need the points, the palm and the wrist do not
    a = min(np.linalg.norm(c - JT[f'finger{f}-3' + s]) for f in range(1, 6)); b = min(np.linalg.norm(c - JB[f'finger{f}-{j}' + s]) for f in range(1, 6) for j in (2, 3)); return .12 + .60 * math.exp(-(a / .012) ** 2) + .60 * math.exp(-(b / .013) ** 2)
def raw(name, V, F, m, like=None):
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata([tuple(map(float, x)) for x in V], [], [tuple(int(i) for i in f) for f in F]); me.materials.append(bpy.data.materials[m]); me.update()
    if name in O: O[name].data = me
    else: x = bpy.data.objects.new(name, me); sc.collection.objects.link(x); O[name] = x
    return O[name]
# ---------------------------------------------------------------- hair: the same surface function on few rows and columns
exec(open(P / 'scripts/hair.py').read().split("if __name__ == '__main__':")[0].replace("exec(open(__file__.replace('hair.py', 'helpers.py')).read())", HL := """
from mathutils import Matrix
def take(f, names):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = list(names)
    return {n: o for n, o in zip(names, b.objects)}
J = {k: (JB[k], JT[k]) for k in JB}
def noise(x, y, seed, k=5, lo=1.0, hi=3.0):
    g = np.random.default_rng(seed); o = 0
    for _ in range(k): a, b, p, w = g.uniform(lo, hi), g.uniform(-hi, hi), g.uniform(0, 6.28), g.uniform(.5, 1); o = o + w * np.sin(a * x + b * y + p)
    return o / k
LAST = {}
""")); 
ha = np.radians([0, 12, 24, 36, 48, 60, 70, 78, 88, 102, 118, 136, 158]); A_ = np.r_[-ha[:0:-1], ha, np.pi]; T_ = np.array([0, .10, .24, .44, .70, .92]); hv, hf, nc_ = hair(A_, T_, 6, 3, 0.); HD = B['Hair']; raw('HairCap', hv, hf[:nc_], 'hair'); B['Hair'] = bvh('HairCap'); bpy.data.objects.remove(O.pop('HairCap')); o = raw('Hair', hv, hf, 'hair')
# ---------------------------------------------------------------- face
BB = BVHTree.FromPolygons(co(O['Top']).tolist(), [p.vertices[:] for p in O['Top'].data.polygons])
def hide(X):
    out = np.zeros(len(X), bool)
    for i, p in enumerate(X):
        q = Vector(p); h = B['Hair'].find_nearest(q)
        if p[2] > NZ + .02: out[i] = h[0] is not None and (q - h[0]).dot(h[1]) < -.0045 and h[3] < .035
        elif p[2] < NZ - .035: s_ = B['Shirt'].ray_cast(Vector((p[0], -.4, p[2])), Vector((0, 1, 0)), .6); out[i] = (s_[0] is not None and p[1] > s_[0].y + .004) or p[2] < NZ - .10
        if p[2] < NZ + .0 and not out[i]: s_ = BB.find_nearest(q); out[i] = s_[0] is not None and (q - s_[0]).dot(s_[1]) < -.008 and s_[2] is not None and p[1] > -.03
    return out
eyes_ = [np.array([k * .029, -.145, EZ]) for k in (1, -1)]; MZ = EZ - .0815
def face_d(c): e_ = min(np.linalg.norm(c - x) for x in eyes_); return min(1., .25 + .25 * (c[1] < -.07) * (c[2] > EZ - .125) + .55 * math.exp(-(e_ / .024) ** 2) + .45 * math.exp(-((abs(c[0]) / .032) ** 2 + ((c[2] - MZ) / .020) ** 2)) * (c[1] < -.10) + .35 * math.exp(-((abs(c[0]) / .020) ** 2 + ((c[2] - EZ + .042) / .018) ** 2)) * (c[1] < -.12) + .95 * math.exp(-((abs(c[0]) / .046) ** 4 + ((c[2] - EZ - .016) / .017) ** 2)) * (c[1] < -.11) + .28 * (abs(c[0]) > .072) * (abs(c[2] - EZ + .02) < .045) * (c[1] > -.075))
FL.cage(O['Skin'], hide); FL.simplify(O['Skin'], 2380, face_d); FL.eyes(O['Skin'], O); FL.EZ = EZ; FL.mouth(O['Skin'], O)
# ---------------------------------------------------------------- hands, nails, boots
def nail(s):                                               # each nail: four rows of a three-sided half pipe and a point
    v = co(O['Nails' + s]); V, F = [], []; per = 8 * 14 + 2
    for f in range(5):
        g = v[f * per:(f + 1) * per][:112].reshape(8, 14, 3); b = len(V)
        for r in (0, 4, 6): V += [g[r, 0], g[r, 3], g[r, 6], g[r, 10]]
        V.append(g[7].mean(0))
        for r in range(2):
            for i in range(4): F.append((b + 4 * r + i, b + 4 * r + (i + 1) % 4, b + 4 * r + 4 + (i + 1) % 4, b + 4 * r + 4 + i))
        F += [(b + 8 + i, b + 8 + (i + 1) % 4, b + 12) for i in range(4)]
    o = raw('Nails' + s, V, F, 'nail'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
for s in ('.L', '.R'):
    nail(s); cut(O['Shoe' + s], lambda c, n: c.z < .015); collapse('Hand' + s, 760, lambda c, s=s: hand_d(c, s), .0010); collapse('Shoe' + s, 330, lambda c: .3 + .5 * (c[2] < .20)); collapse('Shoe' + s + '_sole', 60); gridlow('Leg' + s, [0, .35, .8, 1], 7); gridlow('Cuff' + s, [0, .28, .58, .72, 1], 10); turn_in('Cuff' + s, 10, (4,), .38)      # its inner end closes on the wrist
    W0, E0 = JB['wrist' + s], JB['lowerarm01' + s]; ax = (W0 - E0) / np.linalg.norm(W0 - E0); cut(O['Hand' + s], lambda c, n: (np.array(c) - W0) @ ax < -.030)
# ---------------------------------------------------------------- coat top: collapse, then a lining inside the sleeve ends, closed behind by a ring
wz = co(O['Belt'])[:, 2]; WZ = (wz.min() + wz.max()) / 2; cut(O['Top'], lambda c, n: c.z < WZ - .015 and abs(c.x) < .26)
kt = co(O['Top']); sa = np.empty(len(kt), 'f4'); O['Top'].data.attributes['rimd'].data.foreach_get('value', sa); kd = KDTree(len(kt)); [kd.insert(v, i) for i, v in enumerate(kt)]; kd.balance(); el = [JB['lowerarm01.L'], JB['lowerarm01.R']]; SX = JB['upperarm01.L'][0]
collapse('Top', 1250, lambda c: .30 + .45 * math.exp(-(min(np.linalg.norm(c - e_) for e_ in el) / .06) ** 2) + .40 * math.exp(-((abs(c[0]) - SX) / .045) ** 2) * (c[2] > 1.14) + .30 * (abs(c[0]) < .10 and c[1] < 0 and c[2] > 1.25) + .15 * (abs(c[0]) > .36))
o = O['Top']; me = o.data; me.update(); v = co(o); n = np.empty(len(v) * 3, 'f4'); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); d = np.array([sa[kd.find(x)[1]] for x in v]); ec = {}
for p in me.polygons:
    for a, b in zip(p.vertices, list(p.vertices)[1:] + [p.vertices[0]]): ec.setdefault((min(a, b), max(a, b)), []).append((a, b))
strip = [x[0] for x in ec.values() if len(x) == 1 and min(d[list(x[0])]) < .012 and abs(v[x[0][0], 0]) > .30]; nx = {a: b for a, b in strip}; V, F = [*v], [tuple(p.vertices) for p in me.polygons]; SV, SF = [], []; left = set(nx)
while left:                                                # each sleeve: a turned-in hem (cloth) and two rows of dark lining that end on the arm
    L = [left.pop()]
    while nx.get(L[-1]) in left: L.append(nx[L[-1]]); left.discard(L[-1])
    s = '.L' if v[L[0]][0] > 0 else '.R'; e_, w_ = JB['lowerarm01' + s], JB['wrist' + s]; ax = (w_ - e_) / np.linalg.norm(w_ - e_); c = v[L].mean(0); m = len(L); b = len(V); V += [v[i] + (c - v[i]) * .07 - ax * .003 for i in L]; F += [(L[(i + 1) % m], L[i], b + i, b + (i + 1) % m) for i in range(m)]; b0 = len(SV); rr = v[L] - e_; rr = rr - np.outer(rr @ ax, ax); rr /= np.linalg.norm(rr, axis=1)[:, None]; SV += [np.array(V[b + i]) for i in range(m)] + [v[i] + (c - v[i]) * .26 - ax * .055 for i in L] + [e_ + ax * ((c - e_) @ ax - .080) + r_ * .024 for r_ in rr]
    SF += [(b0 + k * m + (i + 1) % m, b0 + k * m + i, b0 + (k + 1) * m + i, b0 + (k + 1) * m + (i + 1) % m) for k in (0, 1) for i in range(m)]; print('sleeve end', s, 'edges', m)
raw('Top', V, F, 'coat'); raw('SleeveIn', SV, SF, 'coatin')
G = np.load(P / 'work/front_strip.npy'); ri = np.linspace(0, len(G) - 1, 10).round().astype(int); g = G[ri][:, [0, 1, 20, 39, 40]]; TL = BVHTree.FromPolygons([Vector(x) for x in V], [tuple(x) for x in F]); zg = g[:, 2, 2]; nd = np.zeros(len(g))
for z_ in np.linspace(zg.min(), zg.max(), 90):              # the strip stays above the reduced coat between its own rows too
    for x_ in (-.021, -.014, -.007, 0, .007, .014, .021): h = TL.ray_cast(Vector((x_, -.5, z_)), Vector((0, 1, 0)), .6); q_ = np.abs(zg - z_); r_ = np.argsort(q_)[:2]; y_ = [np.interp(x_, g[r, 1:4, 0], g[r, 1:4, 1]) for r in r_]; w_ = q_[r_[1]] / max(q_[r_].sum(), 1e-9); nd[r_] = np.maximum(nd[r_], y_[0] * w_ + y_[1] * (1 - w_) - (h[0].y - .0055)) if h[0] is not None else nd[r_]
g[:, 1:4, 1] -= nd[:, None]; g[:, [0, -1], 1] += .0065; print('front strip raised mm', (nd * 1000).round(1).tolist()); k = g.shape[1]; o = raw('Front', g.reshape(-1, 3), [(r * k + s, r * k + s + 1, (r + 1) * k + s + 1, (r + 1) * k + s) for r in range(len(ri) - 1) for s in range(k - 1)], 'gold')
if np.mean([q.normal.y for q in o.data.polygons]) > 0: o.data.flip_normals()
def lift(name, off, its=8, over=()):
    """What lies on the coat keeps its distance to the reduced coat, between its own points too."""
    me = O[name].data; v = co(O[name]); want = np.array([off(i, x) for i, x in enumerate(v)]); T = [t.vertices[:] for t in (me.calc_loop_triangles() or me.loop_triangles)]; BA = [(a / 5, b / 5, 1 - (a + b) / 5) for a in range(6) for b in range(6 - a)]
    for _ in range(its):
        mv = np.zeros_like(v); big = np.zeros(len(v))
        for t in T:
            if min(want[list(t)]) < -1: continue
            for b in BA:
                p = np.dot(b, v[list(t)]); h = TL.find_nearest(Vector(p), .05)
                if h[0] is None: continue
                q_ = Vector(p) - h[0]; hg = q_.dot(h[1]); need = np.dot(b, want[list(t)]) - hg if (q_ - h[1] * hg).length <= .003 else 0
                if min(want[list(t)]) > 0:
                    for B_ in over:                        # and it covers what else lies there
                        g_ = B_.ray_cast(Vector(p) - h[1] * .001, h[1], .014)
                        if g_[0] is not None: need = max(need, g_[3] + .0008)
                if (q_ - h[1] * hg).length > .003 and need < .0008: continue      # beside the coat's edge, not on it
                if need > .0001:
                    for k, i in enumerate(t):
                        if b[k] > .15 and need > big[i]: big[i] = need; mv[i] = np.array(h[1]) * need
        v += mv
        if big.max() < .0003: break
    me.vertices.foreach_set('co', v.ravel()); me.update(); print('lifted', name, 'left mm', round(float(big.max()) * 1000, 2))
# ---------------------------------------------------------------- coat skirt and cape
o = O['Skirt']; R, S = o['grid'][:2]; v = co(o)[:R * S].reshape(R, S, 3); HB = .024; hem = v[-1]; fr = [int(np.argmin(np.abs(hem[:, 0] - x) + 9 * (hem[:, 1] > 0))) for x in (-HB, 0, HB)]; rows = [.02, .13, .28, .44, .60, .77, .92, .955, 1]; ri = (np.array(rows) * (R - 1)).round().astype(int); si = set(pick(v[ri], 43, 1, .62).tolist()); si = sorted({x for x in si if min(abs(x - y) for y in fr) > 3} | set(fr)); q, sg = gridlow('Skirt', rows, 0, si=np.array(si)); print('skirt columns', len(si)); me = O['Skirt'].data; q2 = np.concatenate([q, q[:, :1]], 1); r_, s_ = q2.shape[:2]
SKH = (q.copy(),)
def ring_shell(q2, sg, off):
    k = r_ * (s_ - 1); F = [tuple(p.vertices) for p in O['Skirt'].data.polygons]; n = np.cross(np.gradient(q2, axis=1), np.gradient(q2, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign((n[..., :2] * q2[..., :2]).sum()); p = q2 - n * off; m = s_ - 1; b = (r_ - 1) * m; V = np.vstack([q2[:, :-1].reshape(-1, 3), p[-1, :-1]]); f0 = O['Skirt'].data.polygons[b - m]; a, c = [(x, y) for x, y in zip(f0.vertices, [*f0.vertices[1:], f0.vertices[0]]) if x >= b and y >= b][0]; fw = (c - a) % m == 1
    for i in range(m): j = (i + 1) % m; f = (b + j, b + i, k + i, k + j); F.append(f if fw else f[::-1])
    raw('Skirt', V, F, 'coat')
ring_shell(q2, sg, .005); O.pop('SkirtIn', None); O['SkirtIn'] = O.pop('Lining'); coarse_in('Skirt', 'SkirtIn', q2, sg, [1, 3, 5, 7, 8], [None] * 3 + [1, 1], .019, .005, step=2, cap=True)
bm = bmesh.new(); bm.from_mesh(O['SkirtIn'].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bm.to_mesh(O['SkirtIn'].data); bm.free()
q, sg = gridlow('Cape', [.0, .035, .09, .17, .28, .41, .55, .69, .83, .96, 1], 28); lift('Cape', lambda i, x: .0060 if x[2] > 1.24 else -9); q = co(O['Cape']).reshape(q.shape); q[0, :, 0] *= .88; q[0, :, 1] = .008 + (q[0, :, 1] - .008) * .88; O['Cape'].data.vertices.foreach_set('co', q.ravel()); CPH = (q.copy(),); shell('Cape', 'CapeIn', .0050, q, sg); coarse_in('Cape', 'CapeIn', q, sg, [0, 2, 4, 6, 8, 9, 10], [None] * 5 + [1, 1], .0065, .0050, step=3)
# ---------------------------------------------------------------- collar, bands, belt, buckle, brooch, clasps, shirt
R = O['Collar']['grid'][0]; h = R // 2; gridlow('Collar', [x / R for x in (0, 7, 14, 20, h - 2, h + 1, h + 7, h + 14, R - 1)], 19); s_i = np.array(O['Collar']['si']); gridlow('Collar_rim', s_i / (O['Collar_rim']['grid'][0] - 1), 5)
R = O['Belt']['grid'][0]; gridlow('Belt', [0, .10, .24, .76, .90, 1], 24); turn_in('Belt', 24, (0, 5), .93, (1, 1, 0)); gridlow('Shirt', [0, .12, .4, .7, 1], 9); gridlow('Shirt_rim', 11, 5); gridlow('Neck_rim', 22, 4); collapse('Buckle', 420, lambda c: .5 + .3 * (c[2] > WZ + .02)); BC = co(O['Brooch']).mean(0); bn = np.array([0, -math.cos(math.radians(14)), -math.sin(math.radians(14))]); bn[2] *= -1; ux = np.array([1., 0, 0]); uz = np.cross(ux, bn); uz *= np.sign(uz[2])
XB = [BVHTree.FromPolygons([Vector(x) for x in co(O[n_])], [p.vertices[:] for p in O[n_].data.polygons]) for n_ in ('Cape', 'Neck_rim')]
for s in ('.L', '.R'): gridlow('Band' + s, [0, .16, .32, .5, .68, .84, 1], 0, si=np.array([0, 4, 10, 14, 22])); lift('Band' + s, lambda i, x: -.001 if i % 5 in (0, 3) else -9 if i % 5 == 4 else (-.0020, .0050, .0050, .0035, .0035, .0035, .0035)[i // 5], over=XB)
V, F = [], []
for rr, yy in ((.0360, -.0040), (.0368, .0020), (.0315, .0050), (.0265, .0010), (.0110, .0020), (.0050, .0080)): V += [BC + ux * math.cos(b_) * rr + uz * math.sin(b_) * rr + bn * yy for b_ in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
F = [(k * 14 + i, k * 14 + (i + 1) % 14, (k + 1) * 14 + (i + 1) % 14, (k + 1) * 14 + i) for k in range(5) for i in range(14)] + [tuple(70 + i for i in range(14))]; o = raw('Brooch', V, F, 'gold'); bpy.data.objects.remove(O.pop('Brooch_back'))
if sum(q.normal.dot(Vector(bn)) for q in o.data.polygons) < 0: o.data.flip_normals()
CB = [BVHTree.FromPolygons([Vector(x) for x in co(O[n_])], [p.vertices[:] for p in O[n_].data.polygons]) for n_ in ('Top', 'Skirt')]; dv = co(O['Clasps']); per = 36 * 10; V, F = [], []
for c_i in range(len(dv) // per):                          # a ring clasp: eight by three
    g = dv[c_i * per:(c_i + 1) * per].reshape(36, 10, 3); idx = [0, 4, 9, 13, 18, 22, 27, 31]; ce = g.mean((0, 1)); g = g[idx]; m_ = g.mean(1, keepdims=True); g = m_ + (g - m_) * 1.12; hs = [CB[int(ce[2] < WZ)].ray_cast(Vector((q_[0], -.6, q_[2])), Vector((0, 1, 0)), .8)[0] for q_ in g.mean(1)]; g[..., 1] += np.mean([h_.y for h_ in hs if h_ is not None]) - .0032 - ce[1]; b = len(V);      # lies on the reduced cloth
    V += g[:, [0, 3, 7]].reshape(-1, 3).tolist(); F += [(b + i * 3 + j, b + ((i + 1) % 8) * 3 + j, b + ((i + 1) % 8) * 3 + (j + 1) % 3, b + i * 3 + (j + 1) % 3) for i in range(8) for j in range(3)]
o = raw('Clasps', V, F, 'gold'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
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
for n in ('Hand.L', 'Hand.R'): unfold(n)
tot = 0; cnt = {}
for n in ('Hooks.top', 'Hooks.skirt'): bpy.data.objects.remove(O.pop(n))
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if 'grid' in o: del o['grid']
    if 'si' in o: del o['si']
    for p in o.data.polygons: p.use_smooth = True
    o.vertex_groups.clear(); cnt[n] = len(o.data.polygons); tot += cnt[n]
print('LOW', tot, dict(sorted(cnt.items(), key=lambda x: -x[1]))); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend')); D = {}
for n, o in O.items(): D[n + '|v'] = co(o); D[n + '|f'] = np.array([p.vertices[:] for p in o.data.polygons]); mi = np.array([p.material_index for p in o.data.polygons]); D[n + '|c'] = np.array([m.diffuse_color[:3] for m in o.data.materials])[mi]; D[n + '|m'] = np.array([m.name for m in o.data.materials])[mi]
for n, k_ in (('Skirt', .955), ('Cape', .96)):      # preview colours: gold hem and front band as the paint will have them
    v = co(O[n]); f = D[n + '|f']; c = v[f].mean(1); hz = SKH if n == 'Skirt' else CPH; q = hz[0].reshape(-1, 3); r = np.array([int(((q - x) ** 2).sum(1).argmin()) for x in v]) // hz[0].shape[1]; g = (r[f] >= hz[0].shape[0] - 2).all(1)
    if n == 'Skirt': g |= (np.abs(v[f][:, :, 0]) < .0245).all(1) & (c[:, 1] < 0)
    D[n + '|c'][g] = np.array(bpy.data.materials['gold'].diffuse_color[:3])
np.savez(P / 'work/low.npz', **D)
