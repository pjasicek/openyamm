"""Step 2a: the game mesh. Each part of high.blend is thinned (sheets by their own rows, the rest by quadric collapse), what
other parts always hide is removed. Writes work/low.blend: one object per part, material names kept, triangulated."""
import bpy, bmesh, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
for o in list(bpy.data.objects):                           # relief that only the bake needs
    if o.name == 'Hair' or 'lace' in o.name or o.name.startswith('Button'): bpy.data.objects.remove(o)
bpy.data.objects['HairPlain'].name = 'Hair'
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def bvh(n):
    o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
B = {n: bvh(n) for n in ('Shirt', 'Vest', 'Trousers', 'Belt', 'Lapel', 'Collar', 'Hair', 'Skirt_front', 'Skirt_back')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def under(names, c, n, lim):
    """Covered from outside: a ray along the normal meets one of the covers within lim."""
    return any(B[x].ray_cast(c + n * .0005, n, lim)[0] is not None for x in names)
def rim_dist(name):
    bm = bmesh.new(); bm.from_mesh(O[name].data); e = [e for e in bm.edges if e.is_boundary]; p = np.array([((a.co + b.co) / 2)[:] for a, b in (x.verts for x in e)]); bm.free(); return p
# --- hidden surface
exec(open(P / 'scripts/face_low.py').read()); cage(O['Skin'])
bz = np.array([v.co.z for v in O['Belt'].data.vertices]); smid = (bz.min() + bz.max()) / 2; LAP = np.array([v.co[:] for v in O['Lapel'].data.vertices]); COLL = np.array([v.co[:] for v in O['Collar'].data.vertices])
def deep(names, lim, rim, keep):
    """Covered along its normal and more than `keep` away from the rim where the cover ends."""
    t = np.asarray(rim); return lambda c, n: under(names, c, n, lim) and np.linalg.norm(t - np.array(c), axis=1).min() > keep
rs = rim_dist('Vest'); arm = rs[np.abs(rs[:, 0]) > .13]; vneck = rs[np.abs(rs[:, 0]) <= .13]
cut(O['Vest'], lambda c, n: c.z < smid - .004); d_ = deep(['Vest'], .08, np.vstack([arm, LAP[::6]]), .042); cut(O['Shirt'], lambda c, n: c.z < smid - .004 and abs(c.x) < .22); d_ = deep(['Vest'], .08, np.vstack([arm, LAP[::6]]), .062); cut(O['Shirt'], lambda c, n: abs(c.x) < .180 and d_(c, n))
cut(O['Trousers'], lambda c, n: c.z > 1.105); neck = rim_dist('Shirt'); neck = neck[(neck[:, 2] > 1.33) & (np.abs(neck[:, 0]) < .11)]
cut(O['Skin'], lambda c, n: (c.z < 1.55 and under(['Shirt'], c, n, .06) and np.linalg.norm(COLL[::5] - np.array(c), axis=1).min() > .028) or c.z < 1.34)
hr = np.array([v.co[:] for v in O['Hair'].data.vertices]); fr_ = np.array([v.co[:] for v in O['Skin'].data.vertices])
def scalp(c, n):                                           # skin under the hair, away from the hairline
    if c.z < 1.660 or abs(c.x) > .064 or not under(['Hair'], c, n, .05): return False
    t = Vector((c.x * .3, -1, -.35)).normalized(); q = c + (t - n * t.dot(n)).normalized() * .020; h = B['Hair'].ray_cast(q + n * .05, -n, .06); return h[0] is not None
cut(O['Skin'], scalp)
for s_ in 'LR':
    w = np.array([v.co[:] for v in O[f'Cuff.{s_}'].data.vertices]).mean(0); hc = np.array([v.co[:] for v in O[f'Hand.{s_}'].data.vertices]).mean(0); ax = (hc - w) / np.linalg.norm(hc - w); cut(O[f'Hand.{s_}'], lambda c, n: (np.array(c) - w) @ ax < -.012)
    cut(O['Shirt'], lambda c, n, w=w, ax=ax: (np.array(c) - w) @ ax > -.004 and np.linalg.norm(np.array(c) - w) < .12); bm = bmesh.new(); bm.from_mesh(O[f'Eye.{s_}'].data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('eye volume', bm.calc_volume(signed=True)); bm.to_mesh(O[f'Eye.{s_}'].data); bm.free(); 0
for s in 'LR':
    z = np.array([v.co.z for v in O[f'Boot.{s}_cuff'].data.vertices]); cut(O[f'Boot.{s}'], lambda c, n, z=z: c.z > z.min() + .05)
k = 1
cut(O['Trousers'], lambda c, n: c.z < min(v.co.z for v in O['Boot.L_cuff'].data.vertices) + .035)
# --- what a garment covers steps back under it, growing from the rim, so that the thinned meshes do not cut through each other
from mathutils.kdtree import KDTree
def tuck(name, covers, depth, ramp, lim=.03, where=lambda p: True):
    T = [bvh(c) for c in covers]; me = O[name].data; me.update(); v = np.array([x.co[:] for x in me.vertices]); nn = np.array([x.normal[:] for x in me.vertices]); cov = np.array([where(q) and any(t.ray_cast(Vector(q + m * 2e-4), Vector(m), lim)[0] is not None for t in T) for q, m in zip(v, nn)])
    if not cov.any() or cov.all(): print('tuck', name, covers, int(cov.sum())); return
    u_ = v[~cov]; kd = KDTree(len(u_)); [kd.insert(q, i) for i, q in enumerate(u_)]; kd.balance(); dist = np.array([kd.find(q)[2] for q in v]); w = np.clip(dist / ramp, 0, 1) * cov; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); nb = [[e.other_vert(x).index for e in x.link_edges] for x in bm.verts]; bm.free(); mv = nn * (w * depth)[:, None]
    for _ in range(4): mv = np.array([mv[i] * .4 + mv[k].mean(0) * .6 if k else mv[i] for i, k in enumerate(nb)])
    me.vertices.foreach_set('co', (v - mv).ravel()); me.update(); print('tuck', name, covers, int(cov.sum()))
tuck('Vest', ['Lapel', 'Collar'], .007, .010)
for s in 'LR':
    caps = [f'Cap.{s}_{i}' for i in range(5)]; tuck('Vest', caps, .004, .010); tuck('Shirt', caps, .008, .010)
tuck('Shirt', ['Vest', 'Lapel', 'Collar'], .010, .012, where=lambda p: abs(p[0]) < .19)
tuck('Skin', ['Shirt', 'Collar'], .008, .012, where=lambda p: p[2] < 1.55); tuck('Skin', ['Hair'], .008, .012, .06, where=lambda p: 1.55 < p[2] < 1.67 and p[1] > .012 and abs(p[0]) < .062)
tuck('Trousers', ['Skirt_front', 'Skirt_back'], .006, .015, .05)
# --- thinning
def rows(name, R2, S2, power=None, outer=False, at=(), ri=None):
    """Thin a sheet by its own rows and columns. A sheet's ring is its outside, then its inside backwards: both sides take the same columns, so that
    the inside cannot come through. outer: only the outside, with a hem that runs in towards the body (the shoulder caps)."""
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3)
    H = S // 2; a_ = v[:, :H]; bend = np.linalg.norm(a_[:, :-2] - 2 * a_[:, 1:-1] + a_[:, 2:], axis=2).mean(0); den = np.r_[0, np.cumsum(np.r_[bend[0], bend] / bend.sum() * .5 + np.linalg.norm(np.diff(a_, axis=1), axis=2).mean(0) / np.linalg.norm(np.diff(a_, axis=1), axis=2).mean(0).sum() * .5)]; so = np.unique([np.argmin(abs(den - q)) for q in np.linspace(0, den[-1], S2 if outer else S2 // 2)]); ri = np.unique(np.linspace(0, R - 1, R2).round().astype(int)) if ri is None else np.array(ri)
    if at: so = np.unique(np.r_[so, [np.abs(a_[R // 2, :, 0] - x).argmin() for x in at]])      # the columns under the fleece band, so that both bend alike
    if outer:
        q = a_[ri][:, so]; inn = v[ri[-1], S - 1 - so]; end = int(name[-1]); side = {0: 0, 4: -1}.get(end); dn = q[-1] - q[-2]; hem = q[-1] + (inn - q[-1]) / np.linalg.norm(inn - q[-1], axis=1)[:, None] * .016 - dn / np.linalg.norm(dn, axis=1)[:, None] * .004; q = np.concatenate([q, hem[None]])
        if side is not None: w_ = v[ri][:, S - 1 - so[side]]; w_ = np.concatenate([w_, hem[None, side]]); e_ = q[:, side] + (w_ - q[:, side]) / np.maximum(np.linalg.norm(w_ - q[:, side], axis=1), 1e-6)[:, None] * .030; q = np.concatenate([e_[:, None], q], 1) if side == 0 else np.concatenate([q, e_[:, None]], 1)
        cu_ = False; caps_ = False; ref = v[:, S - 1 - so].mean((0, 1)) - (a_.mean((0, 1)) - v[:, H:].mean((0, 1))) * 10
    else: si = np.r_[so, S - 1 - so[::-1]]; q = v[ri][:, si]; cu_ = caps_ = True
    R, S = q.shape[:2]; f = [(r * S + s, r * S + (s + 1) % S, (r + 1) * S + (s + 1) % S, (r + 1) * S + s) for r in range(R - 1) for s in range(S if cu_ else S - 1)]
    if caps_: k_ = S // 2; f += [(a + i, a + i + 1, a + S - 2 - i, a + S - 1 - i) for a in (0, (R - 1) * S) for i in range(k_ - 1)]
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(q.reshape(-1, 3).tolist(), [], f); m = o.data.materials[0]; me.materials.append(m); o.data = me; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if outer and sum((x.calc_center_median() - Vector(ref)).dot(x.normal) for x in list(bm.faces)[:S]) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    print('rows', name, 'open edges', sum(e.is_boundary for e in bm.edges), 'volume', round(bm.calc_volume(signed=True) * 1e6)); bm.to_mesh(me); bm.free()
def rows_ring(name, R2, S2, power=None):
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3)
    ri = np.unique(np.linspace(0, R if cv else R - 1, R2 + (1 if cv else 0)).round().astype(int)); ri = ri[ri < R]
    # columns where the outline of the section bends most, so that pleats and hems keep their form
    if S2 >= S: si = np.arange(S)
    else:
        d = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).mean(0); t = np.roll(v, -1, 1) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0)
        w_ = b / b.sum() * .6 + d / d.sum() * .4; cw = np.cumsum(w_) - w_[0]; si = np.unique([np.argmin(abs(cw - q)) for q in np.arange(S2) / S2 * cw[-1] * (1 if cu else S2 / (S2 - 1))])
    if cu and S2 < S: top = np.argsort(b)[::-1][:8]; si = np.unique(np.r_[si, top])
    q = v[ri][:, si]; R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu else S - 1): a, b_, c, e = r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s; f.append((a, b_, c, e))
    if c0: f.append(tuple(range(S))[::-1])
    if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(vv, [], f); m = o.data.materials[0]; me.materials.append(m); o.data = me; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('rows', name, 'open edges', sum(e.is_boundary for e in bm.edges), 'volume', round(bm.calc_volume(signed=True) * 1e6)); bm.to_mesh(me); bm.free()
import json; J_ = json.loads((P / 'work/body_joints.json').read_text()); TIPS = {s: [J_[f'finger{f}-3.{s}'][1] for f in range(1, 6)] for s in 'LR'}
FAC = float(dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('fac', .0003))
def collapse(name, n, dens=None, sym=False):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True; m.use_symmetry = sym; m.symmetry_axis = 'X'
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), 0, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = FAC; m.invert_vertex_group = False
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.remove(o.vertex_groups['dens'])
def soften(n, tips):                                       # without the nail's edges the thinned fingertip stays round
    me = O[n].data; bm = bmesh.new(); bm.from_mesh(me); vs = [v for v in bm.verts if min(np.linalg.norm(np.array(v.co) - t) for t in tips) < .013]
    for _ in range(14):
        new = [v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6 for v in vs]
        for v, c in zip(vs, new): v.co = c
    bm.to_mesh(me); bm.free()
def cuff_low(n):                                           # a closed ring from the cuff's own rows: outside, mouth and a full inner wall
    o = O[n]; v = np.array([x.co[:] for x in o.data.vertices])[:40 * 72].reshape(40, 72, 3); c = v.mean(1); d = c[14] - c[2]; d /= np.linalg.norm(d); t = (c - c[0]) @ d; r = np.linalg.norm(v - c[:, None], axis=2).mean(1); ri = [int(np.argmin(np.hypot(t - a, r - b))) for a, b in ((0, .0305), (-.004, .0385), (.041, .0380), (.0465, .0352), (.040, .0322))]
    q = v[ri][:, ::6]; f = [(i * 12 + s, i * 12 + (s + 1) % 12, (i + 1) % 5 * 12 + (s + 1) % 12, (i + 1) % 5 * 12 + s) for i in range(5) for s in range(12)]; me = bpy.data.meshes.new(n + '_low'); me.from_pydata(q.reshape(-1, 3).tolist(), [], f); me.materials.append(o.data.materials[0]); o.data = me; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('cuff', n, 'rows', ri, 'volume', round(bm.calc_volume(signed=True) * 1e6)); bm.to_mesh(me); bm.free()
SKIN_N = 2260; eye = np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0); ez = eye[2]
def face_d(c):                                             # most triangles at eyes, nose, mouth and ears, few on neck and chest
    c = np.array(c); a_ = c * [np.sign(c[0]) or 1, 1, 1]; d = .22 + .5 * (c[2] > ez - .13) * (c[1] < -.09) + .40 * math.exp(-(np.linalg.norm(a_ - eye) / .020) ** 2) + .45 * math.exp(-(np.linalg.norm(c - [0, -.15, ez - .07]) / .028) ** 2) + .25 * float(np.clip((a_[0] - .062) / .02, 0, 1)) + .30 * math.exp(-(np.linalg.norm((a_ - [.010, -.155, ez + .020]) / [1, 1.6, 1]) / .016) ** 2); return min(d, .97) if c[2] > ez - .15 else .1
hz_ = np.array([v.co.z for v in O['Hair'].data.vertices]).min()
me_ = O['Skin'].data; bm = bmesh.new(); bm.from_mesh(me_)      # the frown's furrows are left to the bake: thinned out they become dents
fw = [(v_, float(math.exp(-(max(0, abs(v_.co.x) - .012) / .008) ** 2) * math.exp(-(max(0, abs(v_.co.z - ez - .026) - .012) / .006) ** 2))) for v_ in bm.verts if v_.co.y < -.09 and abs(v_.co.x) < .035 and ez < v_.co.z < ez + .065 and not v_.is_boundary]
for _ in range(3):
    q_ = [v_.co.lerp(sum((e.other_vert(v_).co for e in v_.link_edges), Vector()) / len(v_.link_edges), w_) for v_, w_ in fw]
    for (v_, _w), c_ in zip(fw, q_): v_.co = c_
bm.to_mesh(me_); bm.free(); simplify(O['Skin'], SKIN_N, face_d); print('Skin tris', len(O['Skin'].data.polygons)); collapse('Hair', 1500)
EL = np.array([v.co[:] for v in O['Cuff.L'].data.vertices]).mean(0); collapse('Shirt', 1240, lambda c: .25 + .5 * math.exp(-((Vector((abs(c.x), c.y, c.z)) - Vector(EL)).length / .16) ** 2) + .2 * math.exp(-((abs(c.x) - .20) / .06) ** 2))
collapse('Vest', 560); rows('Collar', 16, 7); rows('Lapel', 24, 7); me_ = O['Lapel'].data; me_.update(); tv = bvh('Vest')      # a little proud of the thinned vest, whose long edges came through at the shoulder
for v_ in me_.vertices:
    h_ = tv.find_nearest(v_.co, .05)
    if h_[0] is not None: v_.co += h_[1] * (.0030 + .0025 * min(1, max(0, (v_.co.z - 1.36) / .08))) * min(1, max(0, (.030 - v_.co.y) / .035))      # not at the nape, where the hair lies on it
me_.update(); collapse('Belt', 150)
collapse('Trousers', 700, lambda c: .3 + .55 * math.exp(-((c.z - .53) / .07) ** 2) + .2 * math.exp(-((c.z - .90) / .08) ** 2))
bx_ = np.array([x.co.x for x in O['Skirt_band'].data.vertices]); BX = [bx_.min(), bx_.mean(), bx_.max()]
for n in ('Skirt_front', 'Skirt_back'): rows(n, 5, 40, at=BX if n == 'Skirt_front' else ())
rows('Skirt_band', 5, 6, ri=[0, 5, 15, 24, 34]); collapse('Pocket', 60); collapse('Pocket_flap', 28)
for s in 'LR':
    tips = [np.array(x) for x in TIPS[s]]; soften(f'Hand.{s}', tips); collapse(f'Hand.{s}', 570, lambda c, T=tips: .28 + .6 * max(math.exp(-(np.linalg.norm(np.array(c) - t) / .011) ** 2) for t in T)); collapse(f'Boot.{s}', 320, lambda c: .3 + .5 * (c.z < .16)); collapse(f'Boot.{s}_cuff', 120); collapse(f'Boot.{s}_ball', 16); collapse(f'Boot.{s}_heel', 16); collapse(f'Boot.{s}_sole', 60); cuff_low(f'Cuff.{s}')
    for i in range(5): rows(f'Cap.{s}_{i}', 4, 5, outer=True, ri=[0, 4, 12, 21])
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
for n in ('Shirt', 'Vest', 'Trousers', 'Hand.L', 'Hand.R', 'Boot.L', 'Boot.R'): unfold(n)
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
for s in 'LR':
    plug(f'Hand.{s}', [f'Cuff.{s}'], back=.0025, fill=8); plug('Shirt', [f'Cuff.{s}'], back=.0025, where=lambda p, k=1 if s == 'L' else -1: p[0] * k > .40)
    plug('Trousers', [f'Boot.{s}', f'Boot.{s}_cuff'], back=-.001, where=lambda p, k=1 if s == 'L' else -1: p[2] < .7 and p[0] * k > 0)
def floor_disc(name, z, cover, r_in=0.0, n=16):            # a round floor inside the belt, facing down: whatever the hips do, nothing looks up into the vest
    me = O[name].data; t = bvh(cover); c = Vector((0, -.022, z)); bm = bmesh.new(); bm.from_mesh(me); q = [bm.verts.new(c + Vector((math.cos(a), math.sin(a), 0)) * ((t.ray_cast(c, Vector((math.cos(a), math.sin(a), 0)), .4)[3] or .15) - .001)) for a in np.arange(n) * 2 * math.pi / n]; f = bm.faces.new(q[::-1]); f.smooth = False; bm.normal_update(); print('disc', name, 'normal', f.normal[:]); bm.to_mesh(me); bm.free()
bv_ = np.array([x.co[:] for x in O['Belt'].data.vertices]); az_ = np.floor((np.arctan2(bv_[:, 1] + .022, bv_[:, 0]) + math.pi) / (2 * math.pi) * 12).astype(int) % 12; lo_ = max(bv_[az_ == i, 2].min() for i in range(12) if (az_ == i).any()); floor_disc('Belt', lo_ + .008, 'Belt'); print('belt floor at', round(lo_ + .008, 3), 'belt', bz.min().round(3), bz.max().round(3))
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
for s in 'LR':                                             # raised arms open the caps: they need an inside
    for i in range(5): lining(f'Cap.{s}_{i}', 1.0, off=.0012)
plug('Skin', ['Shirt', 'Collar'], .05, back=.001, where=lambda p: p[2] < 1.56)
plug('Skin', ['Hair'], .05, back=.007, where=lambda p: p[2] > 1.57 and p[1] > -.05)
eyes(O['Skin'], O)
lining('Vest', 1.0, where=lambda p: p[2] > 1.2, cull=deep('Vest', .0015))
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if n.startswith(('Skirt', 'Belt', 'Cuff', 'Pocket', 'Lapel', 'Collar', 'Boot', 'Cap')) : o.data.set_sharp_from_angle(angle=math.radians(62))
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in O.items()})
out = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('out', 'low'); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{out}.blend'))
