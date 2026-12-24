"""Step 2a: the game mesh. Cloak and hood are read from the settled sheets on a coarse pattern (cloakmesh.py) and get their own lining; parts with a coarse version are
taken as they are; vest, trousers, boots, hands and head are thinned. What other parts always hide is removed, openings are closed from inside.
Writes work/low.blend: one object per part, triangulated, and work/cloak_low.npz (pattern points of the cloak's vertices)."""
import bpy, bmesh, math, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
exec(open(P / 'scripts/helpers.py').read().replace("Path(__file__).resolve().parents[1]", "P")); bpy.data.objects.remove(body)
for f, pick in (('parts', lambda n, a: n.endswith('_low') or n in ('Vest', 'Under', 'Trousers', 'Boot.L', 'Boot.R')), ('head', lambda n, a: True), ('hair', lambda n, a: n.endswith('_low'))):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if pick(n, a)]
    for o in b.objects: sc.collection.objects.link(o); o.name = o.name.removesuffix('_low')
for o in bpy.data.objects:
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL: s.material = mat(s.material.name[:-4])
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; NZ = J['neck01'][0][2]; exec(open(P / 'scripts/lowlib.py').read()); mat('sole')
FAC = .0003; TIPS = {s: [J[f'finger{f}-3.{s}'][1] for f in range(1, 6)] for s in 'LR'}
# ------------------------------------------------------------ head: loops from the base mesh
exec(open(P / 'scripts/face_low.py').read()); cage(O['Skin']); EZ = float(np.load(P / 'work/skin_cage.npz')['EZ'])
cut(O['Skin'], lambda c, n: c.z < NZ - .055 or (c.z < NZ - .015 and math.hypot(c.x, c.y + .02) > .080) or (c.z < NZ + .01 and math.hypot(c.x, c.y + .02) > .110) or c.z > EZ + .105 - 1.15 * min(max(c.y + .115, 0), .15) - .35 * max(0, abs(c.x) - .02) + .012)
simplify(O['Skin'], 1520, lambda c: (lambda a_, e: min(.97, .20 + .5 * (c[2] > EZ - .13) * (c[1] < -.09) + .40 * math.exp(-(np.linalg.norm(a_ - e) / .020) ** 2) + .45 * math.exp(-(np.linalg.norm(np.array(c) - [0, -.15, EZ - .07]) / .028) ** 2) + .30 * math.exp(-(np.linalg.norm((a_ - [.010, -.155, EZ + .020]) / [1, 1.6, 1]) / .016) ** 2)) if c[2] > EZ - .15 else .08)(np.array(c) * [np.sign(c[0]) or 1, 1, 1], np.array([v.co[:] for v in O['Eye.L'].data.vertices]).mean(0)))
HL = np.load(P / 'work/skin_cage.npz'); BL_ = bvh('Skin'); bv, bf = [], []
def on(x, z, up):                                          # the point on the thinned face, lifted
    h = BL_.ray_cast(Vector((x, -.30, z)), Vector((0, 1, 0))); q = h[0] + h[1] * up; return q[:]
MO = HL['beard']; MW = [.0030, .0044, .0050, .0044, .0040, .0030]                # a hint of moustache and beard in the shape; the hairs come with the bake
for k in (1, -1):
    b0 = len(bv); c = spline(np.c_[MO, 0 * MO[:, 0]], 6)[:, :2]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.c_[-t[:, 1], t[:, 0]]
    for i in range(6): bv += [on(k * (c[i, 0] + e * MW[i] * nn[i, 0]), c[i, 1] + e * MW[i] * nn[i, 1], u) for e, u in ((-1, .0007), (0, .0030 if i < 5 else .0012), (1, .0007))]
    for i in range(5):
        for e in (0, 1): a, b = b0 + 3 * i + e, b0 + 3 * i + e + 1; bf.append((a, b, b + 3, a + 3)[::1 if k > 0 else -1])
b0 = len(bv); CZ_ = float(HL['chin']); rows_ = ((.0085, .0035, .0012), (.0010, .0098, .0036), (-.0080, .0110, .0036), (-.0150, .0070, .0008))
for dz, w_, u_ in rows_: bv += [on(e * w_, CZ_ + EZ + dz, u) for e, u in ((-1, .0008), (0, u_ + .0008), (1, .0008))]
for i in range(3):
    for e in (0, 1): a, b = b0 + 3 * i + e, b0 + 3 * i + e + 1; bf.append((a, b, b + 3, a + 3))
O['Beard'] = obj('Beard', bv, bf, 'hair'); O['Beard'].data.update()
for p in [p for p in O['Beard'].data.polygons if p.normal.y > 0]: p.flip()
for _ in range(2): proud('Beard', 'Skin', .0007, .02)
collapse('Cap', 90); b_ = bmesh.new(); b_.from_mesh(O['Skin'].data); n_ = len(b_.faces); bmesh.ops.holes_fill(b_, edges=[e for e in b_.edges if e.is_boundary], sides=7); bmesh.ops.triangulate(b_, faces=b_.faces); print('small holes in the skin closed with', len(b_.faces) - n_, 'tris'); b_.to_mesh(O['Skin'].data); b_.free()
# ------------------------------------------------------------ hidden surface of the clothes
cut(O['Trousers'], lambda c, n: c.z > .885 or c.z < .205); cut(O['Boot.L'], lambda c, n: c.z > .238 or c.z < .012); cut(O['Boot.R'], lambda c, n: c.z > .238 or c.z < .012); cut(O['Vest'], lambda c, n: c.z < 1.088)
for s, k in (('L', 1), ('R', -1)): w = J['wrist.' + s][0]; e = J['lowerarm01.' + s][0]; ax = (w - e) / np.linalg.norm(w - e); cut(O[f'Hand.{s}'], lambda c, n, w=w, ax=ax: (np.array(c) - w) @ ax < -.034)
tuck('Vest', ['Belt'], .006, .012, .05); tuck('Vest', ['Strap'], .003, .009)
for s in 'LR': tuck('Trousers', [f'BootCuff.{s}'], .004, .010); tuck(f'Boot.{s}', [f'BootCuff.{s}'], .004, .010); soften(f'Hand.{s}', TIPS[s]); collapse(f'Hand.{s}', 600, lambda c, T=TIPS[s]: .28 + .6 * max(math.exp(-(np.linalg.norm(np.array(c) - t) / .013) ** 2) for t in T)); collapse(f'Boot.{s}', 380, lambda c: .3 + .5 * (c.z < .14))
collapse('Trousers', 780, lambda c: .30 + .5 * math.exp(-((c.z - .52) / .09) ** 2)); collapse('Vest', 480, lambda c: .3 + .3 * (c.y < 0)); collapse('Under', 150, lambda c: .5)
for n in ('Vest', 'Under', 'Trousers', 'Hand.L', 'Hand.R', 'Boot.L', 'Boot.R', 'Cap'): unfold(n)
for v in O['Trousers'].data.vertices:                      # the seat under the skirt keeps clear of it when the hips bend
    k = min(1, max(0, (v.co.z - .815) / .035)) * min(1, max(0, (v.co.y + .02) / .05)); v.co -= Vector((v.normal.x, v.normal.y, 0)) * .009 * k
for _ in range(3): proud('Tunic', 'Trousers', .009, .05)
for v in O['Skirt'].data.vertices:                         # few columns cut the corner of the curve: the coarse jerkin stands a little wider than the coarse skirt under it
    k = min(1, max(0, (1.02 - v.co.z) / .08)); r = Vector((v.co.x, v.co.y + .004, 0)); v.co += r.normalized() * .0065 * k
for _ in range(6):                                         # seen from the outside the jerkin always lies over the shirt
    t_ = bvh('Tunic'); me = O['Skirt'].data; mv = {}
    for f in list(me.polygons) + list(me.edges) + [None]:
        for vs, c in ([(f.vertices, sum((me.vertices[i].co for i in f.vertices), Vector()) / len(f.vertices))] if f else [([v.index], v.co) for v in me.vertices]):
            r = Vector((c.x, c.y + .004, 0)); l = r.length; r.normalize(); h = t_.ray_cast(Vector((0, -.004, c.z)) + r * .5, -r, .5)
            if h[0] is None: continue
            d = Vector((h[0].x, h[0].y + .004, 0)).length + .0035 - l
            if 0 < d < .03:
                for i in vs: mv[i] = max(mv.get(i, 0), d)
    for i, d in mv.items(): v = me.vertices[i]; v.co += Vector((v.co.x, v.co.y + .004, 0)).normalized() * d * .7
for s in 'LR': proud(f'Bracer.{s}', f'Sleeve.{s}', .0025, .015); proud(f'Bracer.{s}', f'Sleeve.{s}', .0025, .015)
proud('Strap', 'Vest', .0020); proud('Strap', 'Belt', .0020, .02); sink('Strap', ['Vest'])
for s in 'LR': hem_floor('BootCuff.' + s, 'Trousers', lambda p: p[2] > .22, up=True)      # the turned top stands off the bent leg
lining('Vest', .05, where=lambda p: p[2] > 1.2)            # the armholes
plug('Trousers', ['Tunic'], .09, -.002, lambda p: p[2] > .80, fill=6)      # nobody looks up between the legs into the trunk
for s, k in (('L', 1), ('R', -1)): plug('Trousers', [f'Boot.{s}', f'BootCuff.{s}'], .06, -.002, lambda p, k=k: p[2] < .30 and p[0] * k > 0, fill=6)      # nor down into the boot
# ------------------------------------------------------------ cloak and hood
import cloakmesh as cm
D = np.load(P / 'work/drape.npz'); G = cm.smooth_sheet(D['x'].astype(float), D['ix']); FL = np.where(D['ix'].ravel() >= 0)[0]; SX = np.zeros((D['ix'].max() + 1, 3)); SX[D['ix'].ravel()[FL]] = G.reshape(-1, 3)[FL]
UV, FC, T = cm.pattern(11, np.array([0, .085, .18, .29, .41, .55, .70, .85, 1.]), np.linspace(0, 1, 11) ** .94); I, WT = cm.weights(D['ix'], UV[:, 0], UV[:, 1]); X = (SX[I] * WT[..., None]).sum(1); FC = FC[:, ::-1] if True else FC
def quad_tris(X, F, mid=None):                             # the diagonal that lies closer to the cloth between its ends
    out = []
    for k, (a, b, c, d) in enumerate(F):
        if (np.linalg.norm((X[a] + X[c]) / 2 - mid[k]) <= np.linalg.norm((X[b] + X[d]) / 2 - mid[k])) if mid is not None else np.linalg.norm(X[a] - X[c]) <= np.linalg.norm(X[b] - X[d]): out += [(a, b, c), (a, c, d)]
        else: out += [(a, b, d), (b, c, d)]
    return [t for t in out if len(set(t)) == 3]
def sheet(name, X, F, m, mid, m2, off, keep):
    """The outside plus a lining: a second skin off metres inside, sharing the free edges. keep: faces that get one."""
    T_ = quad_tris(X, F, mid); me = bpy.data.meshes.new(name); me.from_pydata(X.tolist(), [], T_); me.update(); n = np.array([v.normal[:] for v in me.vertices]); e = {}
    for t in T_:
        for a, b in zip(t, t[1:] + t[:1]): e[min(a, b), max(a, b)] = e.get((min(a, b), max(a, b)), 0) + 1
    rim = {i for k, c in e.items() if c == 1 for i in k}; K = [t for t in T_ if keep(t)]; us = sorted({i for t in K for i in t}); ix = {i: len(X) + k for k, i in enumerate(us)}; V = np.r_[X, X[us] - n[us] * np.array([.0004 if i in rim else off for i in us])[:, None]]; o = obj(name, V, T_ + [tuple(ix[i] for i in t[::-1]) for t in K], m); o.data.materials.append(mat(m2))
    for i, p in enumerate(o.data.polygons): p.material_index = int(i >= len(T_))
    src = np.r_[np.arange(len(X)), us].astype(int); a = o.data.attributes.new('src', 'INT', 'POINT'); a.data.foreach_set('value', src); O[name] = o; print(name, len(T_), 'outside', len(K), 'lining'); return src
def facing(X, F, c): a, b, d = (X[F[:, i]] for i in (0, 1, 2)); n = np.cross(b - a, d - a); m = X[F].mean(1) - c; m[:, 2] = 0; return F if (n * m).sum() > 0 else F[:, ::-1]
FC = facing(X, FC, np.array([0, 0, 1.])); nA = T['nA']; uv_ = UV[FC].copy(); uv_[..., 0] += np.where(uv_[..., 0] - uv_[:, :1, 0] > .5, -1, np.where(uv_[..., 0] - uv_[:, :1, 0] < -.5, 1, 0)); um = uv_.mean(1); I_, W_ = cm.weights(D['ix'], um[:, 0], um[:, 1]); src = sheet('Cloak', X, FC, 'cloak', (SX[I_] * W_[..., None]).sum(1), 'lining', .0055, lambda t: min(t) >= nA); np.savez(P / 'work/cloak_low.npz', I=I[src], W=WT[src], UV=UV[src], x=np.array([v.co[:] for v in O['Cloak'].data.vertices]))
H = np.load(P / 'work/hood.npz'); p_ = np.array([-.14, -.04, 0, .04, .12, .21, .30, .39, .48, .57, .66, .75, .84, .92, 1.]); h_ = np.array([0, .03, .07, .12, .18, .245, .305, .355, .405, .5]); q_ = np.r_[h_, 1 - h_[:-1][::-1]]; HX = sum(w_ * cm.hood_at(H, np.clip(p_ + a_, -.14, 1), np.clip(q_ + b_, 0, 1)) for a_, b_, w_ in ((0, 0, .28), (0, .034, .18), (0, -.034, .18), (.030, 0, .18), (-.030, 0, .18))); E_ = cm.hood_at(H, p_, q_); HX[:, [0, -1]] = E_[:, [0, -1]]; HX[-1] = E_[-1]; HX[0] = E_[0]; R, S = HX.shape[:2]; ix = np.arange(R * S).reshape(R, S); ix[-1, S // 2 + 1:] = ix[-1, :S // 2][::-1]; ix[:3, -1] = ix[:3, 0]
Q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); used = np.unique(Q); re = -np.ones(R * S, int); re[used] = np.arange(len(used)); Q = re[Q]; XH = HX.reshape(-1, 3)[used]; F0 = facing(XH, Q[:(R - 2) * (S - 1)], np.array([0, -.03, 1.6])); Q = Q if (F0[0] == Q[0]).all() else Q[:, ::-1]; PQ = np.stack(np.meshgrid(p_, q_, indexing='ij'), -1).reshape(-1, 2)[used]
s_ = sheet('Hood', XH, Q, 'cloak', None, 'lining', .0050, lambda t: min(PQ[i][0] for i in t) >= -.0401)
a_ = O['Hood'].data.attributes.new('hp', 'FLOAT', 'POINT'); a_.data.foreach_set('value', PQ[s_][:, 0].astype('f4'))
# the crown seen from the side: each edge of the ridge gets a middle point on the true curve
bm = bmesh.new(); bm.from_mesh(O['Hood'].data); hl = bm.verts.layers.float['hp']; bm.verts.ensure_lookup_table(); rg = [e for e in bm.edges if min(v[hl] for v in e.verts) > .999]; qr = np.linspace(0, .5, 400); RC = cm.hood_at(H, np.array([1.]), qr)[0]
for e in rg:
    m = (e.verts[0].co + e.verts[1].co) / 2; c = np.array(m); in_ = e.link_faces[0].material_index; i = np.linalg.norm(RC - c, axis=1).argmin(); up = Vector(RC[i]) - m; _, v = bmesh.utils.edge_split(e, e.verts[0], .5); v[hl] = 1.; v.co = m + (up if up.length < .02 else up * 0) - Vector((0, 0, .005 if in_ else 0))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(O['Hood'].data); bm.free(); print('ridge edges split', len(rg), 'hood', len(O['Hood'].data.polygons))
n_ = len(O['Skin'].data.polygons); plug('Skin', ['Cloak', 'Hood'], .12, .003, lambda p: p[2] < NZ + .02, fill=8); O['Skin'].data.materials.append(mat('lining'))
for p in list(O['Skin'].data.polygons)[n_:]: p.material_index = len(O['Skin'].data.materials) - 1
#      # the neck hole of the cloak
# ------------------------------------------------------------ the daggers in the fists' grips are added with the rig
eyes(O['Skin'], O); tot = 0; SH_ = ('Belt', 'Bracer', 'Buckle', 'Tongue', 'Pouch', 'Sheath', 'Guard', 'Hilt', 'Strap', 'BootCuff', 'Skirt', 'Tunic', 'Fringe', 'Strand')
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges) if n not in ('Cloak', 'Hood') else None; bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    if n.startswith(SH_): o.data.set_sharp_from_angle(angle=math.radians(62))
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in sorted(O.items())}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/low.blend'))
