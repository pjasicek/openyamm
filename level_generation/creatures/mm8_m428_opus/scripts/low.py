"""Step 2a: the game mesh. Regular sheets keep chosen rows and columns of their own grid, skin and hands are thinned by quadric
collapse, what other parts always hide is removed. Writes work/low.blend: one object per part, material names kept, triangulated."""
import bpy, bmesh, math, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
T = json.loads((P / 'scripts/tune.json').read_text())['low']; O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def bvh(ns):
    v, f = [], []
    for n in ns: o = O[n]; b = len(v); v += [x.co[:] for x in o.data.vertices]; f += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
def dirs(n): g = np.arange(n) + .5; ph = np.arccos(1 - 2 * g / n); th = math.pi * (1 + 5 ** .5) * g; return [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
D_ = dirs(60)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hidden(t, c, n, far, ok=1):
    k = 0
    for d in D_:
        if d.dot(n) > .12 and t.ray_cast(c + n * 4e-4, d, far)[0] is None:
            k += 1
            if k > ok: return False
    return True
def drop(name, covers, far=.4, erode=0, cond=lambda c: True, ok=1, only=None):
    """Removes faces that no ray leaves; the border of the hidden region is kept `erode` faces wide."""
    o = O[name]; t = bvh([name] + covers); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bm.normal_update(); H = set()
    for f in bm.faces:
        c = f.calc_center_median()
        if only and not all(v.index % only[0] >= only[1] for v in f.verts): continue
        if cond(c) and hidden(t, c, f.normal, far, ok) and (erode or all(hidden(t, c + (v.co - c) * .8, f.normal, far, ok) for v in f.verts)): H.add(f.index)
    for _ in range(erode):
        rim = {i for i in H if any(q.index not in H for v in bm.faces[i].verts for q in v.link_faces)}; H -= rim
    a = len(bm.faces); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in H], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); print('hidden', name, len(H), 'of', a)
def cut(name, f_):
    bm = bmesh.new(); bm.from_mesh(O[name].data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f_(f.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(O[name].data); bm.free()
def pick(name, ri, si, open_=False):
    """Keeps rows ri and columns si of the part's grid."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; V0 = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); R0 = R; v = V0[ri][:, si]; R, S = v.shape[:2]; f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu and not open_ else S - 1): f.append((r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s))
    S0 = o['grid'][1]; n0 = np.array([p.normal[:] for p in o.data.polygons[:(R0 - 1) * (S0 if cu else S0 - 1)]]); full = V0; a, b_, c = full[:-1, :-1], full[:-1, 1:], full[1:, 1:]; raw = np.cross(b_ - a, c - a); w_ = S0 if cu else S0 - 1; n1 = n0.reshape(R0 - 1, w_, 3)[:, :S0 - 1]
    if c0 and not open_: f.append(tuple(range(S))[::-1])
    if c1 and not open_: f.append(tuple((R - 1) * S + s for s in range(S)))
    if name in INNER:                                      # the end of a hair sheet: outer edge joined to the inner edge
        a_ = INNER[name][1]; b0 = (R - 1) * S; oi = list(range(a_)); ii = list(range(S - 1, a_ - 1, -1)); E_ = v[-1]; k = 0
        for x in range(a_ - 1):
            while k + 1 < len(ii) and np.linalg.norm(E_[ii[k + 1]] - E_[oi[x]]) < np.linalg.norm(E_[ii[k]] - E_[oi[x]]): f.append((b0 + oi[x], b0 + ii[k + 1], b0 + ii[k])); k += 1
            f.append((b0 + oi[x], b0 + oi[x + 1], b0 + ii[k]))
        while k + 1 < len(ii): f.append((b0 + oi[-1], b0 + ii[k + 1], b0 + ii[k])); k += 1
    if (raw * n1).sum() < 0: f = [q[::-1] for q in f]      # the detailed part's outside stays outside
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(v.reshape(-1, 3).tolist(), [], f); me.materials.append(o.data.materials[0]); o.data = me; o['low'] = [R, S]
def even(name, nr, ns, bend=.6, row_w=None):
    """nr rows and ns columns, denser where the section or the profile bends."""
    R, S, cu, cv, *_ = O[name]['grid']; v = np.array([x.co[:] for x in O[name].data.vertices])[:R * S].reshape(R, S, 3)
    def choose(v, n, ring, ends):
        d = np.linalg.norm(np.diff(v, axis=0, append=v[:1]), axis=2).mean(1); t = np.roll(v, -1, 0) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 0), axis=2).mean(1)
        if not ring: d[-1] = 0; b[0] = b[-1] = 0; b[-2] = min(b[-2], 1)
        w = b / b.sum() * bend + d / d.sum() * (1 - bend); c = np.r_[0, np.cumsum(w)][:-1]; q = np.arange(n) / (n if ring else n - 1) * (1 if ring else c[-1]); i = np.unique([np.argmin(abs(c - x)) for x in q]); return np.unique(np.r_[0, i, len(v) - 1]) if not ring else i
    pick(name, choose(v, nr, bool(cv), True) if nr < R else np.arange(R), choose(v.transpose(1, 0, 2), ns, bool(cu), True) if ns < S else np.arange(S))
def collapse(name, n, dens=None, fac=.0004, covers=None):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True; m.use_symmetry = bool(covers)
    if dens:
        g = o.vertex_groups.new(name='dens')
        t = bvh([name] + covers) if covers else None; o.data.update()      # what other parts hide gets the fewest triangles
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(np.array(v.co)), 0, 1)) if not t or (not hidden(t, v.co, v.normal, .5, 1) or v.co.y < -.09 and v.co.z > MZ + .068) else 1, 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = fac
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.clear()
    if covers:                                             # her left half, mirrored: both sides exactly alike
        bm = bmesh.new(); bm.from_mesh(o.data)
        for v in bm.verts:
            if abs(v.co.x) < 1.2e-3: v.co.x = 0
        bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True); old = list(bm.verts)
        for v in old:
            if abs(v.co.x) < 1e-4: v.co.x = 0
        ax_ = [v for v in bm.verts if v.co.x == 0]; tm = {}      # no slivers along the middle of the face
        for v in bm.verts:
            if 0 < v.co.x < .0030:
                b_ = min(ax_, key=lambda q: (q.co - v.co).length)
                if (b_.co - v.co).length < .0032: tm[v] = b_
        if tm: bmesh.ops.weld_verts(bm, targetmap=tm)
        ax_ = sorted([v for v in bm.verts if v.is_valid and v.co.x == 0], key=lambda q: q.co.z); tm = {}
        for v in ax_:
            for q in v.link_edges:
                o_ = q.other_vert(v)
                if o_.co.x == 0 and q.calc_length() < .0016 and v not in tm and o_ not in tm and o_ not in tm.values() and v not in tm.values(): tm[v] = o_
        if tm: bmesh.ops.weld_verts(bm, targetmap=tm)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
        d = bmesh.ops.duplicate(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces))['geom']; nf = [x for x in d if isinstance(x, bmesh.types.BMFace)]
        for x in d:
            if isinstance(x, bmesh.types.BMVert): x.co.x *= -1
        bmesh.ops.reverse_faces(bm, faces=nf); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); print('mirrored', len(bm.faces)); bm.free()
HI = {}; HI_ = {n: (BVHTree.FromPolygons([v.co[:] for v in O[n].data.vertices], [p.vertices[:] for p in O[n].data.polygons]), np.array([v.normal[:] for v in O[n].data.vertices]), [tuple(p.vertices) for p in O[n].data.polygons], np.array([v.co[:] for v in O[n].data.vertices])) for n in O if n.split('.')[0] in ('Skin', 'Hand', 'Sleeve', 'Flounce')}
def region(name, inside, n):
    """Thins only the vertices inside a region, to about n triangles there."""
    o = O[name]; bpy.context.view_layer.objects.active = o; me = o.data
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); have = len(bm.faces); bm.free(); I = {v.index for v in me.vertices if inside(v.co)}; k = sum(all(i in I for i in p.vertices) for p in me.polygons)
    if k <= n: return
    g = o.vertex_groups.new(name='reg'); g.add(sorted(I), 1.0, 'REPLACE'); m = o.modifiers.new('r', 'DECIMATE'); m.ratio = (have - k + n) / have; m.use_collapse_triangulate = True; m.use_symmetry = True; m.vertex_group = 'reg'; m.vertex_group_factor = 1.0; bpy.ops.object.modifier_apply(modifier='r'); o.vertex_groups.clear(); print('region', k, '->', n, 'whole', len(me.polygons))
INNER = {}; HAIR = [n for n in O if n.startswith('Hair')]; TOP = [n for n in O if n.startswith(('Sleeve', 'Strap', 'Armband'))] + ['Chemise', 'Bodice']
# ---- hair: per lock 4 columns outside, 2 inside
for n in HAIR:
    M, L = O[n]['cols']; S = M * L; k = n.split('_')[1].split('.')[0]; oc = T['hair_cols'][k]; out = []
    tp = [int(x) for x in O[n]['tips']]
    for l in range(L): out += [l * M + x for x in sorted({0, tp[l]} | ({11 if tp[l] < 7 else 2} if O[n]['cpl'][l] > 2 else set()))] if 'cpl' in O[n] else [l * M + x for x in (0, tp[l])] if k == 'back' else [l * M + round(x * (M - 1)) for x in oc]
    out = [i for x, i in enumerate(out) if x == 0 or i != out[x - 1]]; deep = T['back_deep'] if k == 'back' else range(1, L); inn = [S + (S - 1 - i) for i in sorted({0, S - 1} | {l * M + tp[l] for l in range(L)} | ({l * M for l in deep}), reverse=True)]; INNER[n] = (len(out) + len(inn), len(out)); pick(n, (np.array(T['hair_rows'][k]) * 119).round().astype(int), np.array(out + inn))
# ---- skin and hands
cut('Skin', lambda c: c.z < (1.345 if c.y < -.02 and abs(c.x) < .10 or c.y < -.105 else 1.262))      # nothing of the bust under the bodice; the armpit stays whole, a raised arm shows it
MZ = (np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0)[2]) - .068; ec_ = [np.array([v.co[:] for v in O[f'Eye.{s}'].data.vertices]).mean(0) for s in 'LR']; cut('Skin', lambda c: min(np.linalg.norm(np.array(c) - e) for e in ec_) < .01705); drop('Skin', HAIR + TOP + ['Eye.L', 'Eye.R'], .5, 3, lambda c: not (c.z < 1.47 and (abs(c.x) > .075 or c.y > .0)) and not (c.z < 1.60 and c.y > -.05) and not (c.y < -.035 and c.z < MZ + .068 + .085 and (c.z > MZ + .022 or abs(c.x) > .032)))      # the closed mouth keeps its inside
# hairline above the ear: the scalp there wears hair (coloured as hair), a finger under the locks
sk_ = O['Skin'].data; sk_.materials.append(O['Hair_back'].data.materials[0]); EZ_ = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0)[2]
eL, eR = (np.array([v.co[:] for v in O[f'Eye.{s}'].data.vertices]).mean(0) for s in 'LR')
FL, FR = eL - [0, .0155, 0], eR - [0, .0155, 0]
def face_d(c):
    e = min(np.linalg.norm(c - FL), np.linalg.norm(c - FR)); m = np.linalg.norm((c - [0, eL[1] - .012, eL[2] - .068]) / [1.3, 1, 1]); ear = abs(c[0]) > .070 and c[2] > eL[2] - .06
    ns = np.linalg.norm((c - [0, FL[1] - .004, eL[2] - .040]) / [1, 1.6, 1]); return .04 + .26 * float(ss(1.53, 1.58, c[2]) * ss(-.03, -.08, c[1])) + .22 * math.exp(-(np.linalg.norm(c - [0, FL[1] - .004, eL[2] + .012]) / .024) ** 2) + .42 * math.exp(-(ns / .019) ** 2) + .16 * float(ss(1.53, 1.57, c[2]) * ss(-.03, -.07, c[1])) + .22 * math.exp(-(e / .021) ** 2) + .40 * math.exp(-(m / .032) ** 2) + .32 * math.exp(-(m / .017) ** 2) + (.25 if ear else 0)
EN = eL[2] - .115; is_ear = lambda c: abs(c.x) > .066 + .10 * max(0, -.03 - c.y) and EN < c.z and c.y > -.075; region('Skin', lambda c: c.z < EN + .012 * (1 if c.y > -.06 else -1), T['skin_neck']); region('Skin', is_ear, T['skin_ear']); region('Skin', lambda c: c.z >= EN and not is_ear(c) and (c.y > -.075 or c.z > eL[2] + .034), T['skin_side'])
collapse('Skin', T['skin'], face_d, T['skin_fac'], HAIR + TOP + ['Eye.L', 'Eye.R'])
bn = bmesh.new(); bn.from_mesh(O['Skin'].data); bmesh.ops.remove_doubles(bn, verts=[v for v in bn.verts if v.co.z < 1.56 and v.co.y > -.02], dist=.0085); bn.to_mesh(O['Skin'].data); bn.free()      # a sliver in the nape turns over when she moves, and the hair is then pushed into the body
exec((P / 'scripts/loops.py').read_text())
for f in sk_.polygons:                                     # painted as hair later; clay shows it white
    c = f.center
    if .056 < abs(c.x) < .081 and c.z > EZ_ + .012 and c.y > -.086: f.material_index = 1
for s in 'LR':
    drop('Hand.' + s, ['Flounce.' + s, 'Sleeve.' + s], .25, 3); collapse('Hand.' + s, T['hand'], lambda c: .3)
    cut('Eye.' + s, lambda c, e=eL if s == 'L' else eR: c[1] > e[1] - .0085)
    collapse('Eye.' + s, 48)
# ---- cloth
for s in 'LR': pick('Armband.' + s, np.array([0, 2, 5, 25, 44, 47, 50]), np.arange(0, 120, 120 / 16).round().astype(int))      # both ends turned in, down onto the sleeve
for n, (a, b) in T['grid'].items():
    for x in ([n] if n in O else [n + '.L', n + '.R']):
        if n == 'Sleeve': pick(x, (np.array(T['sleeve_rows']) * (O[x]['grid'][0] - 1)).round().astype(int), np.array(O[x]['lo'][:]))       # a column on every ridge and in every valley
        elif n == 'Flounce': pick(x, np.array(O[x]['rows'][:]), np.arange(0, 112, 4))
        else: even(x, a, b, T['bend'].get(n, .5))
def flutes(name, nr, ns): R, S = O[name]['grid'][:2]; pick(name, np.unique((np.linspace(0, 1, nr) * (R - 1)).round().astype(int)), np.unique(np.linspace(0, S if O[name]['grid'][2] else S - 1, ns + (1 if O[name]['grid'][2] else 0)).round().astype(int))[:ns])
even('Overskirt', *T['over'], .55); UZ = np.array(T['under_z']); LO = [int(x) for x in O['Overskirt']['low']]; zo = np.array([v.co.z for v in O['Overskirt'].data.vertices])[:LO[0] * LO[1]].reshape(LO).mean(1); UZ = np.r_[[z for z in zo if z > UZ[-3] + .06], UZ[-3:]]; UZ[0] = 1.080; print('underskirt rows', UZ.round(2)); pick('Underskirt', ((1.095 - UZ) / 1.040 * 99).round().astype(int), np.array(O['Underskirt']['lo'][:])); cut('Underskirt', lambda c: c.z > 1.08 or (c.z > UZ[-3] and abs(math.atan2(c.x, -(c.y + .022))) > math.radians(48)))      # only where the overskirt does not cover it
for n in [x for x in O if x.startswith('Eyelet')]: bpy.data.objects.remove(O.pop(n))      # flush rings: they come from the bake onto the bodice
for n in list(O):
    if n.startswith('Lace') and n != 'Lace_base': R, S = O[n]['grid'][:2]; pick(n, np.linspace(0, R - 1, 4).round().astype(int), np.array([6, 0, 2]), True)      # cords and rings: the outer side only
for v in O['Underskirt'].data.vertices:                    # the covered part keeps clear of the sheet over it
    a_ = abs(math.degrees(math.atan2(v.co.x, -(v.co.y + .022)))); k_ = float(ss(T['clear'][0], T['clear'][1], a_) * ss(.20, .36, v.co.z)) * T['clear'][2]; r_ = math.hypot(v.co.x, v.co.y + .022); v.co.x *= 1 - k_ / r_; v.co.y = -.022 + (v.co.y + .022) * (1 - k_ / r_)
def lining(name, new, keep, off=.002):
    """The inside of a sheet as its own faces (the game draws front faces only)."""
    me = O[name].data.copy(); o = bpy.data.objects.new(new, me); sc.collection.objects.link(o); O[new] = o; bm = bmesh.new(); bm.from_mesh(me); rim = {v for e in bm.edges if e.is_boundary for v in e.verts}; rim = {v.index for v in rim}; ly_ = bm.verts.layers.int.new('i')
    for v in bm.verts: v[ly_] = v.index
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.normal_update()
    N = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co += N[v] * (0 if v[ly_] in rim else off)      # hem and edges are shared, no slit
    bm.verts.layers.int.remove(ly_)
    bm.to_mesh(me); bm.free(); return o
R_, S_ = O['Overskirt']['low']
def edge_or_hem(f): c = [v.index % S_ for v in f.verts]; r = min(v.index // S_ for v in f.verts); return r >= R_ - 1 - T['hem_rows'] or (max(c) <= T['edge_cols'] or min(c) >= S_ - 1 - T['edge_cols']) and r >= 1
lining('Overskirt', 'Overskirt_in', edge_or_hem); lining('Underskirt', 'Underskirt_in', lambda f: f.calc_center_median().z < UZ[-3])
# a floor of cloth inside the skirt, round the legs: nobody looks up into an empty dress
n_ = T['under_n']; ring = np.array(sorted([v.co[:] for v in O['Underskirt_in'].data.vertices if v.co.z > UZ[-3] - .02], key=lambda q: math.atan2(q[1] + .022, q[0]))); m_ = len(ring); c_ = np.array([0, -.01, 0]); mid = c_ + (ring - c_) * [.5, .5, 1] + [0, 0, .035]; v = np.concatenate([ring, [[*c_[:2], ring[:, 2].mean() + .05]]]); f = [(i, m_, (i + 1) % m_) for i in range(m_)]
me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], f); me.update(); f = f if sum(q.normal[2] for q in me.polygons) < 0 else [q[::-1] for q in f]; me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], f); me.materials.append(O['Underskirt'].data.materials[0]); o = bpy.data.objects.new('Underskirt_disc', me); sc.collection.objects.link(o); O['Underskirt_disc'] = o
# a shelf from that floor out to the overskirt, for the look up between the two skirts
ov = np.array([v.co[:] for v in O['Overskirt'].data.vertices])[:R_ * S_].reshape(R_, S_, 3); rw = int(np.argmin(abs(ov[..., 2].mean(1) - UZ[-3]))); e_ = ov[rw] - [0, 0, 0]; an = np.arctan2(e_[:, 1] + .022, e_[:, 0]); d_ = np.c_[np.cos(an), np.sin(an)]; ra = np.arctan2(ring[:, 1] + .022, ring[:, 0]); rr = np.hypot(ring[:, 0], ring[:, 1] + .022); o_ = np.argsort(ra); ri = np.interp(an, ra[o_], rr[o_], period=2 * math.pi) - .012; inn_ = np.c_[d_ * ri[:, None] + [0, -.022], np.full(S_, ring[:, 2].mean() + .03)]; e_ = e_.copy(); e_[:, :2] = [0, -.022] + (e_[:, :2] - [0, -.022]) * .995
v = np.concatenate([e_, inn_]); f = [(i, S_ + i, S_ + i + 1, i + 1) for i in range(2, S_ - 3)]; me = bpy.data.meshes.new('s'); me.from_pydata(v.tolist(), [], f); me.update(); f = f if sum(q.normal[2] for q in me.polygons) < 0 else [q[::-1] for q in f]; me = bpy.data.meshes.new('s'); me.from_pydata(v.tolist(), [], f); me.materials.append(O['Overskirt'].data.materials[0]); o = bpy.data.objects.new('Overskirt_shelf', me); sc.collection.objects.link(o); O['Overskirt_shelf'] = o
# a wall of cloth beside each edge of the split, from the overskirt in to the underskirt: no look sideways between the two
for tag, j_ in (('L', S_ - 1 - T['edge_cols']), ('R', T['edge_cols'])):
    o_ = ov[1:rw + 1, j_]; d_ = o_[:, :2] - [0, -.022]; d_ /= np.linalg.norm(d_, axis=1)[:, None]; i_ = o_.copy(); i_[:, :2] -= d_ * np.linspace(.03, .085, len(o_))[:, None]; n_ = len(o_); v = np.concatenate([o_, i_]); f = [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)]
    me = bpy.data.meshes.new('w'); me.from_pydata(v.tolist(), [], f); me.update(); f = f if sum(q.normal[0] * q.area for q in me.polygons) * (-1 if o_[:, 0].mean() > 0 else 1) > 0 else [q[::-1] for q in f]; me = bpy.data.meshes.new('w'); me.from_pydata(v.tolist(), [], f); me.materials.append(O['Overskirt'].data.materials[0]); o = bpy.data.objects.new('Overskirt_wall.' + tag, me); sc.collection.objects.link(o); O['Overskirt_wall.' + tag] = o
for s in 'LR':                                             # stockings end just over that floor, where nobody sees them
    for v in O['Leg.' + s].data.vertices: v.co.z = min(v.co.z, ring[:, 2].mean() + .065)
def tuck(name, covers, by, far=.03, spread=0):
    """Moves what lies just under another sheet further in, so that the coarse sheets do not cross."""
    t = bvh(covers); me = O[name].data; me.update(); hit = np.array([t.ray_cast(v.co + v.normal * -.006, v.normal, far)[0] is not None for v in me.vertices], float); d = hit.copy()
    ed = np.array([e.vertices[:] for e in me.edges]); dg = np.maximum(np.bincount(ed.ravel(), minlength=len(d)), 1)
    for _ in range(spread): a = np.zeros(len(d)); np.add.at(a, ed[:, 0], d[ed[:, 1]]); np.add.at(a, ed[:, 1], d[ed[:, 0]]); d = np.maximum(hit, a / dg)      # the step runs out over some rings
    for v, k in zip(me.vertices, d.tolist()): v.co -= v.normal * by * k
    print('tucked', name, int(hit.sum()))
def under_band(s, clear=.010, far=.05):
    """The sleeve under the arm band: every point drawn in towards the arm until it is `clear` below the band; the step runs out over the next points."""
    o = O['Sleeve.' + s]; R, S = o['low']; me = o.data; X = np.array([v.co[:] for v in me.vertices])[:R * S].reshape(R, S, 3); b = O['Armband.' + s].data; Rb, Sb = O['Armband.' + s]['low']; B = np.array([v.co[:] for v in b.vertices])[:Rb * Sb].reshape(Rb, Sb, 3)
    t = BVHTree.FromPolygons(B.reshape(-1, 3).tolist(), [(r * Sb + j, r * Sb + (j + 1) % Sb, (r + 1) * Sb + (j + 1) % Sb, (r + 1) * Sb + j) for r in range(1, Rb - 2) for j in range(Sb)]); c0, c1 = B[1].mean(0), B[Rb - 2].mean(0); ax = (c1 - c0) / np.linalg.norm(c1 - c0); C = c0 + ((X - c0) @ ax)[..., None] * ax; d = np.zeros((R, S))
    for i in range(R):
        for j in range(S):
            q = X[i, j] - C[i, j]; l = np.linalg.norm(q); h = t.ray_cast(Vector(C[i, j]), Vector(q / l), l + far)
            if h[0] is not None: d[i, j] = max(0, l - (h[3] - clear)) / l
    m = d.copy()
    for _ in range(2): p = np.pad(m, ((1, 1), (0, 0)), mode='edge'); m = np.maximum(d, (p[:-2] + 2 * m + p[2:] + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 6)
    X = X + (C - X) * m[..., None]
    for v, x in zip(me.vertices, X.reshape(-1, 3).tolist()): v.co = x
    me.update(); print('tucked under the band', s, int((d > 0).sum()), 'most', d.max().round(3))
tuck('Chemise', ['Bodice'], .007); tuck('Skin', ['Chemise', 'Bodice', 'Strap.L', 'Strap.R'], .008, .022)
tuck('Skin', ['Sleeve.L', 'Sleeve.R'], .007, .03)      # a raised arm must not press the shoulder through the sleeve
for s in 'LR': under_band(s, .016)
for v in O['Chemise'].data.vertices: k_ = min(max((1.20 - v.co.z) / .07, 0), 1); v.co.y += .013 * k_ * (v.co.y < -.03)      # its lower end bent out over the bodice when she fell back
for v in O['Bodice'].data.vertices: v.co.z -= .012 * float(ss(1.104, 1.090, v.co.z))      # it goes down behind the belt
for v in O['Hair_back'].data.vertices: k_ = min(max((1.47 - v.co.z) / .07, 0), 1); v.co.y += .009 * k_ * k_ * (3 - 2 * k_)      # the hair lies on the bodice, not in it
for n in ('Bodice', 'Chemise'):                             # a turned-in top edge
    r_, s_ = O[n]['low']; zz = np.array([v.co.z for v in O[n].data.vertices])[:r_ * s_].reshape(r_, s_).mean(1); up_ = zz[-1] > zz[0]; lining(n, n + '_in', lambda f: ((min(v.index for v in f.verts) // s_ >= r_ - 2 if up_ else max(v.index for v in f.verts) // s_ <= 1) or n == 'Bodice' and (max(v.index % s_ for v in f.verts) <= 3 or min(v.index % s_ for v in f.verts) >= s_ - 4) or n == 'Bodice' and all(abs(v.co.x) > .095 and v.co.z > 1.235 for v in f.verts)) and max(v.index for v in f.verts) < r_ * s_, .004)
drop('Bodice', ['Chemise', 'Belt', 'Overskirt'], .4, 0, lambda c: c.y > -.05 and c.z < 1.10); drop('Chemise', ['Bodice', 'Belt', 'Overskirt', 'Lace_base'] + [n for n in O if n.startswith('Strap')], .4, 0, lambda c: c.z < 1.27, 0)
cut('Chemise', lambda c: c.z < (1.30 if c.y < .003 else 1.262) and abs(c.x) > .088 or c.z < 1.245 and (abs(c.x) > .046 or c.y > -.03) or abs(c.x) > .104 and c.z < 1.345 and -.115 < c.y < .003)      # scraps of the blouse behind the bodice came out at the armhole and above the belt
for s in 'LR': collapse('Sole.' + s, 70); collapse('Heel.' + s, 24)
for n in HAIR: drop(n, [x for x in HAIR if x != n] + ['Skin'], .3, 0, lambda c: c.z > 1.63, 1, INNER[n])
for n in [x for x in O if x.split('.')[0] in ('Skin', 'Hand', 'Sleeve', 'Flounce')]: HI[n] = HI_[n]
tot = {}
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if n in HI:                                            # the detailed surface's own normals: even shading over few triangles
        t, no, fs, cv = HI[n]; at = o.data.attributes.new('nh', 'FLOAT_VECTOR', 'POINT'); o.data.update()
        for v in o.data.vertices: _, _, i, _ = t.find_nearest(v.co); w = np.array([1 / (1e-5 + np.linalg.norm(cv[k] - np.array(v.co))) for k in fs[i]]); x = (no[list(fs[i])] * w[:, None]).sum(0); x /= np.linalg.norm(x); at.data[v.index].vector = x if Vector(x).dot(v.normal) > .2 and not (n == 'Skin' and SEAM_ is not None and np.linalg.norm(SEAM_ - np.array(v.co), axis=1).min() < .0009) else v.normal
    k = n.split('.')[0].split('_')[0]; tot[k] = tot.get(k, 0) + len(o.data.polygons)
print('LOW', sum(tot.values()), tot); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
