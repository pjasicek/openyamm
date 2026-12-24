"""Step 2a: all parts in one file, detailed (work/high.blend) and as the game mesh (work/low.blend). Options n=<count>: skin=, hand=, thigh=."""
import sys; exec(open(__file__.replace('low.py', 'kit.py')).read())
B = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}; q_ = lambda n, k: int(B.get(n, k))
start(); sc = bpy.context.scene; O = {}
for f in ('armour', 'limbs', 'head'): O |= load(f)
O.pop('Body', None)
def only(o):
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
def shell(o, n, keep, neck):
    """Gives cloth its thickness inwards; keep(i) says which inner vertices are needed, the rim round the neck goes."""
    only(o); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0038; m.offset = -1; m.use_even_offset = False; m.use_rim = True; bpy.ops.object.modifier_apply(modifier='t'); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.index >= n and not keep(np.array(v.co), v.index - n) for v in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); print(o.name, 'faces', len(o.data.polygons)); bm.free()
# ---- tunic
S = np.load(P / 'work/tunic_sim.npz'); T = np.load(P / 'work/tunic_cage.npz'); n0 = len(T['v']); mt = ['hem' if h else 'tunic' for h in T['hem']]; k = len(S['f']) // len(T['f']); G = T['gridz']
SV = S['v'].copy()                                      # the sleeves stay clear of the mail under them, also at the slack hem
for s in 'LR':
    b_ = O['Mail.' + s]; t_ = BVHTree.FromPolygons(arr(b_).tolist(), [p.vertices[:] for p in b_.data.polygons]); a, b = J['upperarm01.' + s][0], J['lowerarm01.' + s][0]; ax = unit(b - a); ii = np.nonzero((SV[:, 0] * (1 if s == 'L' else -1) > .17) & ((SV - a) @ ax > .045))[0]
    for i in ii:
        r = SV[i] - a; r = r - ax * (r @ ax); L_ = np.linalg.norm(r); r = r / L_; o_ = SV[i] - r * L_; h = t_.ray_cast(Vector(o_ + r * .12), Vector(-r), .12); need = (.12 - h[3] if h[0] else 0) + .0085; SV[i] += r * max(0, need - L_)
bl = np.load(P / 'work/belt.npz'); an_ = np.arctan2(SV[:, 0], -(SV[:, 1] - .002)) % (2 * math.pi); rb = np.interp(an_, np.r_[bl['th'], 2 * math.pi], np.r_[bl['rad'], bl['rad'][0]]); z0_ = np.abs(SV[:, 2] - .967 + .004 * np.cos(an_)); r_ = np.hypot(SV[:, 0], SV[:, 1] - .002); lim = rb - .001 + .030 * ss(.016, .050, z0_); m_ = (z0_ < .05) & (r_ > lim) & (r_ < .25); f_ = np.where(m_, lim / r_, 1.); SV[:, 0] *= f_; SV[:, 1] = .002 + (SV[:, 1] - .002) * f_; print('drawn in under the belt', m_.sum())
hi = mesh('Tunic', SV, S['f'].tolist(), np.repeat(mt, k).tolist()); lo = mesh('Tunic.low', SV[:n0], T['f'].tolist(), mt); inner = set(G[:4].ravel().tolist()) | set(T['slit'].ravel().tolist()) | {int(i) for s in ('SL', 'SR') for i in T[s][-3:].ravel()}
el = {s: (J['upperarm01.' + s][0], J['lowerarm01.' + s][0]) for s in 'LR'}
def deep(p, i=0): s = 'L' if p[0] > 0 else 'R'; a, b = el[s]; return p[2] < .897 or (abs(p[0]) > .19 and (p - a) @ unit(b - a) > .152 * .60)
shell(lo, n0, lambda p, i: i in inner, None); shell(hi, len(S['v']), deep, None); O['Tunic'], O['Tunic.low'] = hi, lo
def trim_box(o, f):                                         # a cut along a plane of heights
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[x for x in bm.faces if f(x.calc_center_median())], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
# ---- face
exec(open(P / 'scripts/face_low.py').read().replace("P = Path(__file__).resolve().parents[1]", ''))
hiS = O['Skin']; sk = hiS.copy(); sk.data = hiS.data.copy(); sk.name = 'Skin.low'; sc.collection.objects.link(sk); cage(sk); gs = lambda c, p, r, k=(1, 1, 1): math.exp(-(np.linalg.norm((c - np.array(p)) * k) / r) ** 2); EZ_ = float(np.load(P / 'work/skin_cage.npz')['EZ'])
def dens(c):
    c = np.array([abs(c[0]), c[1], c[2] - EZ_])
    if c[1] > -.040 or c[2] < -.150 or c[2] > .045: return .02
    d = .20 + max(.65 * gs(c, (.030, -.13, 0), .024), .75 * gs(c, (.0, -.135, -.060), .030, (.7, .5, 1)), .60 * gs(c, (0, -.145, -.030), .024, (.8, .5, 1)), .35 * gs(c, (0, -.13, -.100), .028, (.6, .5, 1)), .30 * gs(c, (.045, -.10, -.03), .025)); return min(d, .95)
# what the helmet, coif and gorget hide goes first, on both sides alike
cov = [BVHTree.FromPolygons(arr(O[n]).tolist(), [p.vertices[:] for p in O[n].data.polygons]) for n in ('Helmet.low', 'Coif.low', 'Gorget.low')]; g = np.arange(400) + .5; ph = np.arccos(1 - 2 * g / 400); t5 = math.pi * (1 + 5 ** .5) * g; DD = [Vector(x) for x in np.c_[np.cos(t5) * np.sin(ph), np.sin(t5) * np.sin(ph), np.cos(ph)]]
def seen(c, n): return any(d.dot(n) > .02 and d.z > -.55 and all(t.ray_cast(c + n * 4e-4, d, 2)[0] is None for t in cov) for d in DD)
def spots(f): c = f.calc_center_median(); q = [v.co.copy() for v in f.verts]; return [c] + [c.lerp(x, .94) for x in q] + [c.lerp((a + b) / 2, .94) for a, b in zip(q, q[1:] + q[:1])]      # a large triangle can be seen at one corner only
def hide(o, margin):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); fs = list(bm.faces); vis = [any(seen(x, f.normal) for x in spots(f)) for f in fs]; from mathutils.kdtree import KDTree; kd = KDTree(len(fs))
    for f, s_ in zip(fs, vis):
        if s_: c = f.calc_center_median(); kd.insert(c, f.index); kd.insert(Vector((-c.x, c.y, c.z)), f.index) if False else 0
    kd.balance(); dead = []
    for f, s_ in zip(fs, vis): c = f.calc_center_median(); d = min(kd.find(c)[2], kd.find(Vector((-c.x, c.y, c.z)))[2]); dead += [f] if d > margin else []
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free(); print('hidden', o.name, len(dead), 'of', len(fs))
def smooth_flags(o):
    for p in o.data.polygons: p.use_smooth = True
hide(sk, .010); sk['seam'] = list(sk.get('seam')) if sk.get('seam') is not None else []; simplify(sk, q_('skin', 1560), dens); hide(sk, .012)
for s in 'LR': e = O['Eye.' + s].copy(); e.data = O['Eye.' + s].data.copy(); e.name = 'Eye.' + s + '.low'; sc.collection.objects.link(e); O['EyeL.' + s] = e
class EO(dict):
    def __missing__(s, k): return O['EyeL.' + k[-1]]
eyes(sk, EO()); O['Skin.low'] = sk
# ---- hands, thighs: collapse
def collapse(src, n, w=None):
    h = O[src]; cg = bpy.data.objects.new(src + '.low', h.data.copy()); sc.collection.objects.link(cg); only(cg); bm = bmesh.new(); bm.from_mesh(cg.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(cg.data); have = len(bm.faces); bm.free()
    m = cg.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if w:
        g = cg.vertex_groups.new(name='w'); [g.add([v.index], float(np.clip(1 - w(np.array(v.co)), 0, 1)), 'REPLACE') for v in cg.data.vertices]; m.vertex_group = 'w'; m.vertex_group_factor = .6
    bpy.ops.object.modifier_apply(modifier='d'); cg.vertex_groups.clear(); O[cg.name] = cg; print(cg.name, len(cg.data.polygons)); return cg
for s in 'LR':
    jn = [J[f'finger{f}-{j}.{s}'][0] for f in range(1, 6) for j in (1, 2, 3)]; collapse('Hand.' + s, q_('hand', 590), lambda c: .35 + .5 * max(math.exp(-(np.linalg.norm(c - p) / .011) ** 2) for p in jn))
collapse('Thighs', q_('thigh', 250))
for n_ in ('Thighs', 'Thighs.low'):                      # under the skirt the thigh gives way, so that the light mesh of the skirt never cuts it
    v_ = arr(O[n_]); sd = np.where(v_[:, 0] > 0, 1, -1); ax_ = np.array([J['upperleg01.' + ('L' if q > 0 else 'R')][0] for q in sd]); kx = np.array([J['lowerleg01.' + ('L' if q > 0 else 'R')][0] for q in sd]); t_ = ((ax_[:, 2] - v_[:, 2]) / (ax_[:, 2] - kx[:, 2]))[:, None]; r_ = (v_ - (ax_ + (kx - ax_) * t_)) * [1, 1, 0]; v_ -= r_ / np.maximum(np.linalg.norm(r_, axis=1), .03)[:, None] * (.0075 * ss(.768, .800, v_[:, 2]))[:, None]; put(O[n_], v_)
trim_box(O['Thighs.low'], lambda c: c.z > .915); lows = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.low')]; tot = 0
for o in lows:
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE'); bm.to_mesh(o.data); tot += len(bm.faces); o['tris'] = len(bm.faces); bm.free(); smooth_flags(o)
print('LOW', tot, {o.name[:-4]: o['tris'] for o in sorted(lows, key=lambda o: -o['tris'])}); save('low')
for o in lows: bpy.data.objects.remove(o)
save('high')
