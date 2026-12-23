"""Step 2a: the game mesh. Each part of high.blend is thinned (sheets by their own rows, the rest by quadric collapse), what
other parts always hide is removed. Writes work/low.blend: one object per part, material names kept, triangulated."""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene
for n in ('Vest', 'Vest_trim', 'Blouse_hem', 'Sickle', 'Sickle_low'): bpy.data.objects.remove(bpy.data.objects[n])
bpy.data.objects['VestPlain'].name = 'Vest'
import re
BAKED = re.compile(r'Tape_|Lace\d|Eyelet|Placket|Button|.*_(flap|stud|lace)')      # shown by the maps only
for o in list(bpy.data.objects):
    if o.type == 'MESH' and BAKED.match(o.name): bpy.data.objects.remove(o)
def join(name, pick):
    q = [o for o in bpy.data.objects if o.type == 'MESH' and re.match(pick, o.name)]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in q]; bpy.context.view_layer.objects.active = q[0]; bpy.ops.object.join(); bpy.context.view_layer.objects.active.name = name
O = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
def bvh(n):
    o = O[n]; return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
for p in O['Skin'].data.polygons: p.material_index = 0
B = {n: bvh(n) for n in ('Vest', 'Blouse', 'Sash', 'Hair', 'Trousers', 'Hem.L', 'Hem.R', 'Collar', 'Sleeve.L', 'Sleeve.R')}
def cut(o, drop):
    bm = bmesh.new(); bm.from_mesh(o.data); f = [f for f in bm.faces if drop(f.calc_center_median(), f.normal)]; bmesh.ops.delete(bm, geom=f, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def under(names, c, n, lim):
    """Covered from outside: a ray along the normal meets one of the covers within lim."""
    return any(B[x].ray_cast(c + n * .0005, n, lim)[0] is not None for x in names)
def over(name, c, n, lim):
    """As under(), but the cover must face the same way: the armpit above the vest's inside does not count."""
    h = B[name].ray_cast(c + n * .0005, n, lim); return h[0] is not None and h[1].dot(n) > .3
def rim_dist(name):
    bm = bmesh.new(); bm.from_mesh(O[name].data); e = [e for e in bm.edges if e.is_boundary]; p = np.array([((a.co + b.co) / 2)[:] for a, b in (x.verts for x in e)]); bm.free(); return p
# --- hidden surface
Z_ = lambda n: np.array([v.co.z for v in O[n].data.vertices]); V_ = lambda n: np.array([v.co[:] for v in O[n].data.vertices])
sz = Z_('Sash'); hz = {s: Z_('Hem' + s) for s in ('.L', '.R')}
rb = rim_dist('Blouse'); vee = rb[(rb[:, 1] < .0) & (rb[:, 2] > 1.06) & (np.abs(rb[:, 0]) < .085)]; rh = rim_dist('Hair') if len(rim_dist('Hair')) else np.zeros((1, 3))
hr = O['Hair']['grid']; hl = V_('Hair')[(hr[0] - 2) * hr[1]:hr[0] * hr[1]]      # hairline
far = lambda c, q, r: np.linalg.norm(q - np.array(c), axis=1).min() > r
bm_ = bmesh.new(); bm_.from_mesh(O['Vest'].data); edge_v = np.array([((e.verts[0].co + e.verts[1].co) / 2)[:] for e in bm_.edges if e.is_boundary]); bm_.free(); vee = np.vstack([vee, edge_v[(edge_v[:, 1] < -.03) & (np.abs(edge_v[:, 0]) < .075)]])
cut(O['Skin'], lambda c, n: (abs(c.x) > .108 and c.z < 1.365) or (c.z < (1.315 if abs(c.x) < .085 else 1.335) and c.z > 1.05 and n.z > -.35 and (under(['Blouse', 'Vest', 'Collar'], c, n, .08)) and far(c, vee, .030)) or (c.z > 1.42 and over('Hair', c, n, .05) and far(c, hl, .016)) or (c.z < 1.325 and c.y > .0 and under(['Vest', 'Collar'], c, n, .08) and far(c, vee, .02)))
bm_ = bmesh.new(); bm_.from_mesh(O['Vest'].data); edge_v = np.array([((e.verts[0].co + e.verts[1].co) / 2)[:] for e in bm_.edges if e.is_boundary]); bm_.free()
q_ = (np.abs(edge_v[:, 0]) < .085) & (edge_v[:, 1] < 0); edge_o, edge_a = edge_v[q_], edge_v[~q_]      # rims of the opening, rims of the armholes and the lower edge
cut(O['Blouse'], lambda c, n: abs(c.x) > .172 or c.z < sz.max() - .028 or (over('Vest', c, n, .06) and far(c, edge_a, .027) and far(c, edge_o, .015)) or (abs(c.x) < .100 and c.z > 1.275) or (abs(c.x) < .085 and c.y < 0 and c.z > 1.205) or (abs(c.x) < .112 and c.z > 1.23 and c.y < 0 and over('Vest', c, n, .06) and far(c, edge_v, .012)))
cut(O['Trousers'], lambda c, n: c.z > sz.min() + .060 or c.z < hz['.L' if c.x > 0 else '.R'].max() - .022)
for s in ('.L', '.R'):
    cut(O['Boot' + s], lambda c, n, s=s: c.z > hz[s].min() + .022)
    e_ = V_('Sleeve' + s); cut(O['Hand' + s], lambda c, n, s=s: c.z > 1.0)
def unseen(name, rays=48):                                 # mouth cavity, nostrils, lid folds: no ray gets out
    o = O[name]; t = bvh(name); g = np.arange(rays) + .5; ph = np.arccos(1 - 2 * g / rays); th = math.pi * (1 + 5 ** .5) * g; D_ = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]
    def hid(c, n):
        k = 0
        for d in D_:
            if d.dot(n) > .1 and t.ray_cast(c + n * 2e-4, d, .25)[0] is None:
                k += 1
                if k > 1: return False
        return True
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); mz_, my_ = o['mouth']; H = {f.index for f in bm.faces if not (abs((q_ := f.calc_center_median()).x) < .036 and abs(q_.z - mz_) < .025 and q_.y < my_ + .030) and hid(f.calc_center_median(), f.normal)}; drop = []
    while H:                                               # whole cavities only, single faces in a fold stay
        st = [H.pop()]; comp = []
        while st:
            i = st.pop(); comp.append(i)
            for e in bm.faces[i].edges:
                for q in e.link_faces:
                    if q.index in H: H.discard(q.index); st.append(q.index)
        if len(comp) > 150 and np.mean([abs(bm.faces[i].calc_center_median().x) for i in comp]) < .05: drop += comp      # not the hollows of the ears
    print('cavity faces', len(drop)); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
unseen('Skin')
def even_rim(name, pick=lambda c: True, it=40):            # the cuts above leave saw teeth: slide the open edges into even lines
    bm = bmesh.new(); bm.from_mesh(O[name].data); vs = [v for v in bm.verts if v.is_boundary and pick(v.co)]; nb = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in vs}
    for _ in range(it):
        new = {v: v.co * .5 + (nb[v][0].co + nb[v][1].co) * .25 for v in vs if len(nb[v]) == 2}
        for v, c in new.items(): v.co = c
    bm.to_mesh(O[name].data); bm.free()
def biggest(name):                                         # loose islands left by the cuts
    bm = bmesh.new(); bm.from_mesh(O[name].data); bm.faces.ensure_lookup_table(); left = set(range(len(bm.faces))); comps = []
    while left:
        st = [left.pop()]; c = []
        while st:
            i = st.pop(); c.append(i)
            for e in bm.faces[i].edges:
                for q in e.link_faces:
                    if q.index in left: left.discard(q.index); st.append(q.index)
        comps.append(c)
    comps.sort(key=len); drop = [bm.faces[i] for c in comps[:-1] for i in c]; print('islands', name, len(comps) - 1, len(drop)); bmesh.ops.delete(bm, geom=drop, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(O[name].data); bm.free()
biggest('Skin'); eye = np.array([V_('Eye.L').mean(0), V_('Eye.R').mean(0)]); even_rim('Skin', lambda c: np.linalg.norm(eye - np.array(c), axis=1).min() > .035 and (c.z < 1.39 or c.z > 1.42)); even_rim('Blouse', lambda c: not (c.y < 0 and abs(c.x) < .07 and c.z > 1.08)); even_rim('Trousers')
# --- thinning
RIM = np.load(P / 'work/rims.npz'); edge_f = RIM['vest']; rbv = RIM['blouse']; rbv = rbv[(rbv[:, 1] < 0) & (np.abs(rbv[:, 0]) < .07) & (rbv[:, 2] > 1.07)]; tip = rbv[rbv[:, 2].argmin()]
def rows(name, R2, S2, edges=False, soft=0, ri=None, si=None):
    o = O[name]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3)
    ri = np.array(ri) if ri is not None else np.unique(np.linspace(0, R if cv else R - 1, R2 + (1 if cv else 0)).round().astype(int)); ri = ri[ri < R]
    if edges: ri = np.array(list(o['rows']))      # crests, valleys and edges of the wraps
    if soft: k_ = np.exp(-(np.fft.rfftfreq(S) * 2 * math.pi * soft) ** 2 / 2); v = np.fft.irfft(np.fft.rfft(v, axis=1) * k_[None, :, None], S, axis=1)      # the fine strands go, the broad grooves stay
    # columns where the outline of the section bends most, so that pleats and hems keep their form
    if si is not None: si = np.array(si)
    elif S2 >= S: si = np.arange(S)
    else:
        d = np.linalg.norm(np.roll(v, -1, 1) - v, axis=2).mean(0); t = np.roll(v, -1, 1) - v; t /= np.linalg.norm(t, axis=2)[..., None] + 1e-12; b = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).mean(0)
        w_ = b / b.sum() * .6 + d / d.sum() * .4; cw = np.cumsum(w_) - w_[0]; si = np.unique([np.argmin(abs(cw - q)) for q in np.arange(S2) / S2 * cw[-1] * (1 if cu else S2 / (S2 - 1))])
    q = v[ri][:, si]; R, S = q.shape[:2]; vv = q.reshape(-1, 3).tolist(); f = []
    for r in range(R if cv else R - 1):
        for s in range(S if cu else S - 1): a, b_, c, e = r * S + s, r * S + (s + 1) % S, (r + 1) % R * S + (s + 1) % S, (r + 1) % R * S + s; f.append((a, b_, c, e))
    if c0: f.append(tuple(range(S))[::-1])
    if c1: f.append(tuple((R - 1) * S + s for s in range(S)))
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(vv, [], f); m = o.data.materials[0]; me.materials.append(m); o.data = me
def sleeve(name, el, wr):
    """Fourteen columns on the upper arm, two for every one from the elbow on: crest, flank, valley, flank of each fold. Then the hem's lip, the lining and a ring that closes it into the arm."""
    o = O[name]; R, S = o['grid'][:2]; ou = int(o['outer']); v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); c = v[:ou].mean(1); e = int(np.linalg.norm(c - el, axis=1).argmin()); C = np.load(P / f'work/sleeve_cols_{name[-1]}.npy'); st = int(np.argmin(C)); C = np.roll(C, -(st - st % 2)); N2 = len(C)
    ra = [int(x) for x in (0, .045 * e, .24 * e, .52 * e, .80 * e)]; LN = R - ou - 1; rb = [int(x) for x in np.r_[e + (ou - 1 - e) * np.array([-.02, .13, .30, .50, .70, .87]), ou - 1]]; rb[3] = max(rb[3], ou - LN); rb += [ou] + [ou + 1 + (ou - 1 - r) for r in (rb[5], rb[4], rb[3])]      # the lining has the rows of the cloth above it
    V, F = [], []; ring = lambda q: (V.extend(q.tolist()), list(range(len(V) - len(q), len(V))))[1]
    
    ups = [ring(v[r][C[::2]]) for r in ra]; m = N2 // 2
    for a, b_ in zip(ups, ups[1:]): F += [(a[s], a[(s + 1) % m], b_[(s + 1) % m], b_[s]) for s in range(m)]
    dn = [ring(v[r][C] + (v[r][C] - v[2 * ou - r + (0 if i < 8 else 0)][C] if i >= 8 else 0) * {9: .35, 10: 1.0}.get(i, 0)) for i, r in enumerate(rb)]; a, b_ = ups[-1], dn[0]      # the upper end of the lining keeps more distance from the cloth above it
    for s in range(m): F += [(a[s], b_[2 * s + 1], b_[2 * s]), (a[s], a[(s + 1) % m], b_[2 * s + 1]), (a[(s + 1) % m], b_[(2 * s + 2) % N2], b_[2 * s + 1])]
    vv_ = np.array(V); nt_ = lambda *t: (lambda q: q / (np.linalg.norm(q) + 1e-12))(np.cross(vv_[t[1]] - vv_[t[0]], vv_[t[2]] - vv_[t[0]])); DG = {}
    for i, (a, b_) in enumerate(zip(dn, dn[1:])):          # cloth and lining split every quad along the same diagonal, the flatter one, so the lining never comes through
        for s in range(N2):
            A_, B_, C_, D_ = a[s], a[(s + 1) % N2], b_[(s + 1) % N2], b_[s]
            if i >= 7 and 12 - i in range(3, 6): k_ = DG[12 - i, s]      # the quad of the cloth that lies over this one of the lining, seen from its other end
            else: k_ = nt_(A_, B_, C_) @ nt_(A_, C_, D_) >= nt_(A_, B_, D_) @ nt_(B_, C_, D_)
            DG[i, s] = k_ if i < 7 else None; t_ = k_ if i < 7 else not k_
            F += [(A_, B_, C_), (A_, C_, D_)] if t_ else [(A_, B_, D_), (B_, C_, D_)]
    d_ = (wr - el) / np.linalg.norm(wr - el); q = v[rb[-1]][C[::2]] - el; t_ = q @ d_; o_ = q - np.outer(t_, d_); o_ /= np.linalg.norm(o_, axis=1)[:, None]; z = ring(el + np.outer(t_ * 0 + t_.mean() - .012, d_) + o_ * .016); a = dn[-1]
    for s in range(m): F += [(a[2 * s], a[2 * s + 1], z[s]), (a[2 * s + 1], z[(s + 1) % m], z[s]), (a[2 * s + 1], a[(2 * s + 2) % N2], z[(s + 1) % m])]
    me = bpy.data.meshes.new(name + '_low'); me.from_pydata(V, [], F); me.materials.append(o.data.materials[0]); o.data = me
def trim(name='Trim', file='bands', mat='white', under='Vest', mc=20, mo=50, PC=(0, 3, 5, 13, 17), top=9.):
    """The light border as a raised band: under the edge, its outer face, the flat top, down into the vest; taken from the detailed band."""
    q = np.load(P / f'work/{file}.npz'); V, F = [], []; w_ = len(PC)
    for i in range(sum(k.startswith('r') for k in q.files)):
        r, cl = q[f'r{i}'], bool(q[f'c{i}']); r = r[r[:, 5, 2] < top]; p = r[:, 5]; b0 = 0; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; tg = np.gradient(p, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-12; k = np.linalg.norm(np.gradient(tg, axis=0), axis=1); k = np.convolve(np.r_[[k[0]] * 10, k, [k[-1]] * 10], np.ones(21) / 21, 'valid'); m = mc if cl else mo
        s = np.r_[0, np.cumsum(np.diff(d) / d[-1] * .55 + .45 * k[1:] / k[1:].sum())]; ix = [int(np.argmin(abs(s - x))) for x in np.arange(m) / (m if cl else m - 1)]; b0 = len(V); V += r[ix][:, list(PC)].reshape(-1, 3).tolist()
        if name == 'Trim' and not cl:                      # both ends: cut square and turned in, so no teeth stand at the collar
            for a, b in ((0, 1), (m - 1, m - 2)):
                q_ = np.array(V[b0 + a * w_:b0 + (a + 1) * w_]); c_ = q_.mean(0); t_ = c_ - np.array(V[b0 + b * w_:b0 + (b + 1) * w_]).mean(0); t_ /= np.linalg.norm(t_); u_ = q_[1:-1].mean(0) - (q_[0] + q_[-1]) / 2; u_ /= np.linalg.norm(u_); q_ -= np.outer((q_ - c_) @ t_, t_); V[b0 + a * w_:b0 + (a + 1) * w_] = q_.tolist(); b1 = len(V); V += (q_ * .75 + c_ * .25 + t_ * .003 - u_ * .0065).tolist()
                F += [(b0 + a * w_ + e, b0 + a * w_ + e + 1, b1 + e + 1, b1 + e) for e in range(w_ - 1)]
        F += [(b0 + a * w_ + e, b0 + (a + 1) % m * w_ + e, b0 + (a + 1) % m * w_ + e + 1, b0 + a * w_ + e + 1) for a in range(m if cl else m - 1) for e in range(w_ - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(bpy.data.materials[mat]); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); O[name] = o; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    f = me.polygons[w_ - 3]; h, n, _, _ = B[under].find_nearest(f.center); print('TRIM', name, len(me.polygons), 'top faces out', round(n.dot(f.normal), 2))
    if n.dot(f.normal) < 0: me.flip_normals()
FAC = float(dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('fac', .0003))
def collapse(name, n, dens=None):
    o = O[name]; bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x is o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); have = len(bm.faces); bm.free()
    if have <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / have; m.use_collapse_triangulate = True
    if dens:
        g = o.vertex_groups.new(name='dens')
        for v in o.data.vertices: g.add([v.index], float(np.clip(1 - dens(v.co), .08, 1)), 'REPLACE')
        m.vertex_group = 'dens'; m.vertex_group_factor = FAC; m.invert_vertex_group = False
    bpy.ops.object.modifier_apply(modifier='d')
    if dens: o.vertex_groups.clear()
eye = np.array([V_('Eye.L').mean(0), V_('Eye.R').mean(0)])
with bpy.data.libraries.load(str(P / 'work/body.blend')) as (src, dst): dst.objects = [n for n in src.objects if n == 'Body']
b_ = dst.objects[0]; EM_ = np.load(P / 'work/ear_mask.npy'); eq_ = np.array([v.co[:] for v in b_.data.vertices])[EM_ > .5]; bpy.data.objects.remove(b_); TIPS = np.array([(lambda q: q[q[:, 2].argmax()])(eq_[eq_[:, 0] * k > 0]) for k in (1, -1)]); print('ear tips', TIPS.round(3).tolist())
def face_d(c):                                             # triangles for the open eyes, nose, mouth and the ears' outline; few on the neck and chest
    c = np.array(c); z_ = c[2] - eye[0, 2]
    if c[2] < 1.36: return .12
    if np.linalg.norm(TIPS - c, axis=1).min() < .012: return 1.      # both ears keep their point
    if c[1] < -.075 and .008 < z_ < .034 and abs(c[0]) < .055: return .62      # brows and frown
    return min(1, .22 + .38 * (c[1] < -.085) * (c[2] < eye[0, 2] + .035) + .75 * math.exp(-((np.linalg.norm((eye - c)[:, [0, 2]], axis=1).min()) / .017) ** 4) * (c[1] < -.06) + .55 * math.exp(-((c[2] - eye[0, 2] + .062) / .017) ** 4) * (abs(c[0]) < .034) * 1.25 * (c[1] < -.08) + .16 * (abs(c[0]) > .080))
collapse('Skin', 2350, face_d)
for s in ('.L', '.R'):
    w = np.array(json.loads((P / 'work/body_joints.json').read_text())['wrist' + s][0]); collapse('Hand' + s, 530, lambda c, w=w, tp=np.array([json.loads((P / 'work/body_joints.json').read_text())[f'finger{i}-3' + s][1] for i in range(1, 6)]): min(1, .25 + .35 * (c.z < w[2] - .03) + .5 * math.exp(-(np.linalg.norm(tp - np.array(c), axis=1).min() / .012) ** 2))); bpy.data.objects.remove(O.pop('Eye' + s)); bpy.data.objects['EyeLow' + s].name = 'Eye' + s; O['Eye' + s] = O.pop('EyeLow' + s)
nd_ = [int(x) for x in O['Hair']['nodes']]; n_f = 12; T_h = O['Hair']['grid'][0]; si_ = sorted(set(nd_ + [(a + b) // 2 for a, b in zip(nd_[:n_f], nd_[1:n_f + 1])]))      # every point and valley of the hairline and the edges of the side locks are columns of the game mesh
rows('Hair', 0, 0, soft=.6, ri=[0, 6, 15, 26, 37, 48, 58, 66, T_h - 2], si=si_); rows('Tail', 0, 0, soft=.8, ri=[0, 6, 13, 18, 24, 30, 40, 51, 58, 66, 74, 80, 88], si=[18 * k + q for k in range(6) for q in (0, 4, 14)])
rows('Ribbon_wrap', 4, 11); collapse('Ribbon_knot', 44); [collapse(n, 74) for n in ('Ribbon_up', 'Ribbon_side', 'Ribbon_end')]
collapse('Vest', 480, lambda c: .3 + .45 * math.exp(-(min(np.linalg.norm(edge_f - np.array(c), axis=1).min(), .1) / .014) ** 2)); trim(); trim('BlouseHem', 'band_v', 'linen', 'Blouse', 0, 17, (0, 5, 13, 17), 1.168); collapse('Blouse', 350, lambda c: .3 + .35 * math.exp(-(np.linalg.norm(rbv - np.array(c), axis=1).min() / .014) ** 2) * 1.8); collapse('Collar', 150); rows('Sash', 0, 20, True)
for n in list(O):
    if n.startswith('Toggle_ball'): collapse(n, 14)
    if n.startswith('Toggle_bar'): collapse(n, 8)
even_rim('Vest', lambda c: c.z > 1.285 and abs(c.x) < .115, 12); me = O['Vest'].data; me.update(); [setattr(v, 'co', v.co - v.normal * .0034 * float(np.clip((.030 - np.linalg.norm(edge_f - np.array(v.co), axis=1).min()) / .006, 0, 1))) for v in me.vertices]      # under the band
def bent(z0, w_): return lambda c: .3 + .5 * math.exp(-((c.z - z0) / w_) ** 2)
collapse('Trousers', 1060, lambda c: .22 + .5 * math.exp(-((c.z - .52) / .07) ** 2) + .55 * math.exp(-((c.z - .81) / .07) ** 2) * (abs(c.x) < .13))
for s in ('.L', '.R'):
    el = np.array(json.loads((P / 'work/body_joints.json').read_text())['lowerarm01' + s][0]); 
    wr = np.array(json.loads((P / 'work/body_joints.json').read_text())['wrist' + s][0]); sleeve('Sleeve' + s, el, wr); rows('Hem' + s, 6, 13)
    collapse('Boot' + s, 296, lambda c: .3 + .4 * (c.z < .16)); collapse(f'Boot{s}_ball', 24); collapse(f'Boot{s}_heel', 24); collapse(f'Boot{s}_sole', 60)
def unfold(name):                                          # triangles that the thinning turned over in a cloth fold: relax them
    me = O[name].data; n_ = 0
    for it in range(12):
        bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); bad = set()
        for f in bm.faces:
            m = Vector((0, 0, 0))
            for v in f.verts:
                for q in v.link_faces:
                    if q is not f: m += q.normal * q.calc_area()
            if m.length and f.normal.dot(m.normalized()) < .15: bad |= {v for v in f.verts if not v.is_boundary and not (name == 'Skin' and np.linalg.norm(eye - np.array(v.co), axis=1).min() < .030)}
        if it == 0: n_ = len(bad)
        for v in bad: v.co = v.co * .4 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .6
        left = len(bad); bm.to_mesh(me); bm.free()
        if not left: break
    print('unfold', name, n_, '->', left)
bm = bmesh.new(); bm.from_mesh(O['Skin'].data); bmesh.ops.triangulate(bm, faces=bm.faces)      # cheeks: turn the diagonals that crease the smooth skin
q_ = [f for f in bm.faces if all(.018 < abs(v.co.x) < .075 and eye[0, 2] - .062 < v.co.z < eye[0, 2] - .012 for v in f.verts)]; bmesh.ops.beautify_fill(bm, faces=q_, edges=list({e for f in q_ for e in f.edges if all(x in q_ for x in e.link_faces)}), method='ANGLE'); bm.to_mesh(O['Skin'].data); bm.free()
for n in ('Blouse', 'Trousers', 'Sash', 'Skin', 'Hand.L', 'Hand.R', 'Hair'): unfold(n)
def sink(name, covers, gap, out_=.012, only=None):                                 # what lies under another cloth stays under it after the thinning
    me = O[name].data; n_ = 0; T_ = [BVHTree.FromPolygons([v.co[:] for v in O[c].data.vertices], [p.vertices[:] for p in O[c].data.polygons]) for c in covers]
    for it in range(3):
        for v in me.vertices:
            if only and not only(v.co): continue
            for t in T_:
                h, n, i, d = t.find_nearest(v.co, .03)
                if h is None or np.linalg.norm(edge_v - np.array(h), axis=1).min() < .006: continue
                s = (v.co - h).dot(n)
                if -gap < s < out_ and abs(s) > .5 * d: v.co -= n * (s + gap); n_ += 1
    print('sink', name, n_)
sink('Blouse', ['Vest'], .0055, .012, lambda c: np.linalg.norm(rbv - np.array(c), axis=1).min() > .008); sink('Blouse', ['Sash'], .0070, .022); sink('Skin', ['Blouse', 'Vest'], .0040); sink('Collar', ['Skin'], .0030, .006, lambda c: c.y < -.02 and abs(c.x) < .075 and c.z < 1.345)
def beneath(name, cover, gap, rim=.0, turns=10, most=.010):
    """No triangle of name comes nearer than gap to the outer side of cover; tested on points inside the triangles, both ways."""
    BC = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)]); log = []
    for x in (name, cover): bm = bmesh.new(); bm.from_mesh(O[x].data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(O[x].data); bm.free()
    cv = V_(cover); cf = np.array([p.vertices[:] for p in O[cover].data.polygons]); TC = BVHTree.FromPolygons(cv.tolist(), cf.tolist()); f = np.array([p.vertices[:] for p in O[name].data.polygons]); v = V_(name); v0_ = v.copy()
    fn = lambda v, f: (lambda q: q / (np.linalg.norm(q, axis=1)[:, None] + 1e-12))(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); cn = fn(cv, cf); cp = np.einsum('kj,fjx->fkx', BC, cv[cf])
    for it in range(turns):
        T = BVHTree.FromPolygons(v.tolist(), f.tolist()); n_ = fn(v, f); mv = np.zeros_like(v); bad = 0
        def push(tri, w, nrm, s):
            for a, u in zip(tri, w):
                d = -nrm * s * (.5 + u)
                if np.linalg.norm(d) > np.linalg.norm(mv[a]): mv[a] = d
        for i in range(len(cf)):
            for p in cp[i]:
                if rim and np.linalg.norm(edge_f - p, axis=1).min() < rim: continue
                h, n, k, d = T.find_nearest(Vector(p), .02)
                if h is None or np.dot(n_[k], cn[i]) < .5: continue
                s = np.dot(p - np.array(h), cn[i])
                if s < gap and abs(s) > .4 * d: bad += 1; push(f[k], (.5, .5, .5), cn[i], gap - s)
        for k, ps in enumerate(np.einsum('kj,fjx->fkx', BC, v[f])):
            for w, p in zip(BC, ps):
                h, n, i, d = TC.find_nearest(Vector(p), .02)
                if h is None or np.dot(n_[k], cn[i]) < .5 or rim and np.linalg.norm(edge_f - np.array(h), axis=1).min() < rim: continue
                s = np.dot(np.array(h) - p, cn[i])
                if s < gap and abs(s) > .4 * d: bad += 1; push(f[k], w, cn[i], gap - s)
        log.append(bad)
        if not bad: break
        t_ = v + mv - v0_; l_ = np.linalg.norm(t_, axis=1)[:, None]; v = v0_ + t_ * np.minimum(1, most / np.maximum(l_, 1e-9))
    O[name].data.vertices.foreach_set('co', v.ravel()); O[name].data.update(); print('beneath', name, cover, log)
me = O['Vest'].data; bm = bmesh.new(); bm.from_mesh(me); CT_ = BVHTree.FromPolygons([v.co[:] for v in O['Collar'].data.vertices], [p.vertices[:] for p in O['Collar'].data.polygons]); ax_ = Vector((0, float(np.mean(V_('Collar')[:, 1])), 0)); n_ = 0      # the neckline of the vest ends inside the collar, whose lower edge draws the line
for v in bm.verts:
    if v.is_boundary and v.co.z > 1.27 and abs(v.co.x) < .135 and (CT_.find_nearest(v.co, .024)[0] is not None):
        o_ = Vector((v.co.x, v.co.y, 0)) - ax_; o_.normalize(); h, n, i, d = CT_.ray_cast(v.co + o_ * .05, -o_, .08)
        if h is not None: v.co = Vector((h.x, h.y, max(v.co.z, h.z))) - o_ * .0032 + Vector((0, 0, .003)); n_ += 1
bm.to_mesh(me); bm.free(); me.update(); print('neckline into the collar', n_)
def collar_line():
    """The collar's outer wall ends on the vest instead of diving into it: its own lower edge draws an even line round the neck."""
    ce = O['Collar'].data; CI = BVHTree.FromPolygons([v.co[:] for v in ce.vertices], [p.vertices[:] for p in ce.polygons]); n_ = 0
    for v in O['Vest'].data.vertices:                      # nothing of the vest shows inside the collar
        if v.co.z < 1.285 or abs(v.co.x) > .12 or v.co.y < -.092: continue
        o_ = Vector((v.co.x, v.co.y, 0)) - ax_; r = o_.length; o_.normalize(); h = CI.ray_cast(Vector((ax_.x, ax_.y, v.co.z)), o_, .16)
        if h[0] is not None and h[3] > r - .0015 and h[3] - r < .025: v.co += o_ * (h[3] + .0020 - r); n_ += 1
    vm = O['Vest'].data; vm.materials.append(ce.materials[0]); k_ = 0      # what is still seen of its inside there is the collar's linen
    def inside(c): o_ = Vector((c.x, c.y, 0)) - ax_; r = o_.length; o_.normalize(); h = CI.ray_cast(Vector((ax_.x, ax_.y, c.z)), o_, .16); return h[0] is not None and r < h[3] + .0045
    for p in vm.polygons:
        if p.center.z > 1.285 and p.center.y > -.092 and all(inside(vm.vertices[i].co) for i in p.vertices): p.material_index = len(vm.materials) - 1; k_ += 1
    print('vest out of the collar', n_, 'linen faces', k_)
    VT = BVHTree.FromPolygons([v.co[:] for v in O['Vest'].data.vertices], [p.vertices[:] for p in O['Vest'].data.polygons]); me = O['Collar'].data; CT = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]); q = []
    for v in me.vertices:
        if v.co.y < -.080 or VT.find_nearest(v.co)[3] > .012: continue
        o_ = Vector((v.co.x, v.co.y, 0)) - ax_; o_.normalize(); h = CT.ray_cast(v.co + o_ * .04 + Vector((0, 0, .002)), -o_, .08)
        if h[0] is None or (h[0] - v.co).dot(o_) > .0016: continue      # the inner wall stays
        a = CT.ray_cast(v.co + o_ * .04 + Vector((0, 0, .026)), -o_, .08)
        if a[0] is None: continue
        d = v.co - a[0]; l = d.length; d.normalize(); x = VT.ray_cast(a[0] + o_ * .0004, d, l + .014)
        if x[0] is not None: q.append((math.atan2(v.co.x, v.co.y + .10), v, x[0].copy(), o_))
    q.sort(key=lambda t: t[0]); z = np.array([t[2].z for t in q]); a_ = np.array([t[0] for t in q]); z0 = z.copy()
    for _ in range(6): m = z.copy(); w_ = (a_[1:-1] - a_[:-2]) / (a_[2:] - a_[:-2] + 1e-9); m[1:-1] = z[:-2] * (1 - w_) + z[2:] * w_; z[1:-1] = .5 * z[1:-1] + .5 * m[1:-1]
    z = np.maximum(z, z0 - .0015)
    for (_, v, x, o_), zz in zip(q, z):
        h = VT.ray_cast(Vector((x.x, x.y, zz)) + o_ * .05, -o_, .10); c = CT.ray_cast(Vector((x.x, x.y, zz + .001)) + o_ * .05, -o_, .10); r = max([(y[0] - ax_).dot(o_) for y in (h, c) if y[0] is not None], default=(x - ax_).dot(o_)); p_ = ax_ + o_ * (r + .0022); v.co = Vector((p_.x, p_.y, float(zz)))
    me.update(); print('collar line', len(q), 'moved up mm', [round((b - v0) * 1000) for b, v0 in zip(z, z0)])
collar_line()
# the back of the mouth: a small closed strip between the lips, so that nothing shows through the slit (dark in the paint)
me = O['Skin'].data; mz_, my_ = O['Skin']['mouth'], O['Skin']['mouth_y']; mz_ = mz_[0]; bm = bmesh.new(); bm.from_mesh(me); xs_ = [-.025, -.018, -.009, 0, .009, .018, .025]; r_ = [[bm.verts.new((x, my_[abs(i - 3)] + .0075, mz_ + dz)) for i, x in enumerate(xs_)] for dz in (-.0065, .0075)]
for i in range(6): f = bm.faces.new((r_[0][i], r_[0][i + 1], r_[1][i + 1], r_[1][i])); f.normal_update(); (f.normal_flip() if f.normal.y > 0 else None)
bm.to_mesh(me); bm.free(); me.update()
me.calc_loop_triangles(); eo_ = np.array(edge_o); ot_ = [BVHTree.FromPolygons([v.co[:] for v in O[c].data.vertices], [p.vertices[:] for p in O[c].data.polygons]) for c in ('Vest', 'Collar')]; nn_ = [v.normal.copy() for v in me.vertices]; n_ = 0      # the chest beside the opening goes deeper under the vest
for v, n in zip(me.vertices, nn_):
    if 1.10 < v.co.z < 1.345 and v.co.y < -.01 and .012 < abs(v.co.x) < .13:
        d = np.linalg.norm(eo_ - np.array(v.co), axis=1).min()
        if d > .008 and any(t.ray_cast(v.co - n * .006, n, .03)[0] is not None for t in ot_): v.co -= n * .0045 * min(1, (d - .008) / .010); n_ += 1
me.update(); print('chest under the vest', n_)
me = O['Blouse'].data; bm = bmesh.new(); bm.from_mesh(me)      # the rear armpits: creased triangles go flat
for _ in range(8):
    q_ = {v: v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) * .5 for v in bm.verts if not v.is_boundary and abs(v.co.x) > .085 and v.co.y > .005 and 1.055 < v.co.z < 1.19}
    for v, c in q_.items(): v.co = c
bm.to_mesh(me); bm.free(); me.update(); print('rear armpit', len(q_))
beneath('Blouse', 'Vest', .0055, .0005, 16, .018); beneath('Blouse', 'Sash', .0015); beneath('Trousers', 'Sash', .0035); beneath('Skin', 'Blouse', .0015); beneath('Skin', 'Vest', .0015)
q_ = np.load(P / 'work/band_v.npz')['r0']; mid_ = (q_[:, 5] + q_[:, 13]) / 2; me = O['Blouse'].data; bm = bmesh.new(); bm.from_mesh(me); n_ = 0      # the cloth ends under the middle of its hem
for v in bm.verts:
    if v.is_boundary and v.co.y < 0 and abs(v.co.x) < .07 and v.co.z > 1.08:
        k = int(np.argmin(np.linalg.norm(mid_ - np.array(v.co), axis=1)))
        if (Vector(mid_[k]) - v.co).length < .02 and 0 < k < len(mid_) - 1: v.co = Vector(mid_[k]) - v.normal * .0010; n_ += 1
bm.to_mesh(me); bm.free(); me.update(); print('blouse rim set', n_)
bm = bmesh.new(); bm.from_mesh(O['Skin'].data); left = {e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts) < 1.37}; n_ = 0      # small holes left by the cuts on the neck and chest
while left:
    st = [left.pop()]; c_ = []
    while st:
        e = st.pop(); c_.append(e)
        for v in e.verts:
            for q in v.link_edges:
                if q in left: left.discard(q); st.append(q)
    if len(c_) <= 12: bmesh.ops.holes_fill(bm, edges=c_, sides=12); n_ += 1
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(O['Skin'].data); bm.free(); print('skin holes closed', n_)
def skin_in():
    """Whole triangles of the skin (the closed holes too) stay inside the vest: samples outside of it, seen from the neck's axis, are drawn in."""
    me = O['Skin'].data; TV = BVHTree.FromPolygons([v.co[:] for v in O['Vest'].data.vertices], [p.vertices[:] for p in O['Vest'].data.polygons]); log = []; W_ = [(a / 6, b / 6, (6 - a - b) / 6) for a in range(7) for b in range(7 - a)]
    for _ in range(12):
        mv = {}; bad = 0
        for f in me.polygons:
            if min(me.vertices[i].co.z for i in f.vertices) > 1.40 or max(me.vertices[i].co.z for i in f.vertices) < 1.05: continue
            q = [me.vertices[i].co for i in f.vertices]
            for w in W_:
                c = sum((x * u for x, u in zip(q, w)), Vector()); a_ = Vector((0, .0, c.z)); o_ = c - a_; d_ = o_.length; o_.normalize(); h = TV.ray_cast(a_, o_, d_ + .0015)
                if h[0] is None or d_ - h[3] > .03: continue
                bad += 1; e_ = d_ - h[3] + .0020
                for i, u in zip(f.vertices, w):
                    if e_ * (.4 + .6 * u) > mv.get(i, (0,))[0]: mv[i] = (e_ * (.4 + .6 * u), o_)
        log.append(bad)
        if not bad: break
        for i, (e_, o_) in mv.items(): me.vertices[i].co -= o_ * min(e_, .006)
    me.update(); print('skin inside the vest', log)
skin_in()
me = O['Sash'].data; bm = bmesh.new(); bm.from_mesh(me); es = [e for e in bm.edges if e.is_boundary]; zc = np.mean([v.co.z for v in bm.verts]); r = bmesh.ops.extrude_edge_only(bm, edges=es); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]      # both rims of the sash run inwards onto the cloth
for v in nv: q = Vector((v.co.x, (v.co.y + .02), 0)); v.co -= q.normalized() * .016; v.co.z += .005 if v.co.z < zc else -.005
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update(); print('sash rims', len(es), len(nv))
def no_ears():
    """The thinned head without its ears: the hair lies on the head, a free ear stands in front of it."""
    with bpy.data.libraries.load(str(P / 'work/body.blend')) as (src, dst): dst.objects = [n for n in src.objects if n == 'Body']
    b = dst.objects[0]; EM = np.load(P / 'work/ear_mask.npy'); kd = KDTree(len(b.data.vertices)); [kd.insert(v.co, v.index) for v in b.data.vertices]; kd.balance(); me = O['Skin'].data; e_ = [EM[kd.find(v.co)[1]] for v in me.vertices]; bpy.data.objects.remove(b); global EV_; EV_ = e_; f = [p.vertices[:] for p in me.polygons if min(e_[i] for i in p.vertices) < .75]; print('ear faces left out', len(me.polygons) - len(f)); return BVHTree.FromPolygons([v.co[:] for v in me.vertices], f)
me = O['Hair'].data; bm = bmesh.new(); bm.from_mesh(me); top_ = max((v.co for v in bm.verts), key=lambda c: c.z).copy(); es = [e for e in bm.edges if e.is_boundary and (e.verts[0].co - top_).length > .06]; hc = Vector((0, .01, 1.47)); rv_ = [v for v in {x for e in es for x in e.verts} if v.co.y > -.022 and v.co.z < 1.452]; TK_ = no_ears()      # the nape gets an even line, then the hairline runs inwards onto the skin
for _ in range(8):
    z_ = {v: v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) * .25 for v in rv_ if sum(e.is_boundary for e in v.link_edges) == 2}
    for v, c in z_.items(): v.co = c
    for v in rv_:
        h, n, i, d = TK_.find_nearest(v.co, .03)
        if h is not None and (v.co - h).dot(n) < .0022: v.co += n * (.0022 - (v.co - h).dot(n))
for v in {x for e in es for x in e.verts}:                 # and it lies on the thinned skin all the way round, never in it
    h, n, i, d = TK_.find_nearest(v.co, .03)
    if h is not None and (v.co - h).dot(n) < .0016: v.co += n * (.0016 - (v.co - h).dot(n))
for _ in range(4):                                         # the middle of every edge as well: a straight edge across the round cheek dives in
    for e in es:
        c_ = (e.verts[0].co + e.verts[1].co) / 2; h, n, i, d = TK_.find_nearest(c_, .03)
        if h is not None and (c_ - h).dot(n) < .0010:
            for v in e.verts: v.co += n * (.0010 - (c_ - h).dot(n)) * .7
print('nape rim', len(rv_))
r = bmesh.ops.extrude_edge_only(bm, edges=es)
for v in [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]: v.co += (hc - v.co).normalized() * (.024 if v.co.y > -.022 and v.co.z < 1.452 else .021 if abs(v.co.x) > .052 else .013)
bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); BC_ = [(a / 8, b / 8, (8 - a - b) / 8) for a in range(9) for b in range(9 - a)]; inr = {v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)}; log = []
for _ in range(24):                                        # the thinned hair lies over the thinned skin: also the middle of its triangles, seen both ways
    mv = {}; bad = 0; bm.normal_update(); TH_ = BVHTree.FromBMesh(bm); hf = list(bm.faces)
    def lift(f, w, d, g):
        for v, u in zip(f.verts, w):
            if v not in inr and d * (.4 + .6 * u) > mv.get(v, (0,))[0]: mv[v] = (d * (.4 + .6 * u), g)
    for f in hf:
        if any(v in inr for v in f.verts): continue
        for w in BC_:
            c_ = sum((v.co * u for v, u in zip(f.verts, w)), Vector()); o_ = (c_ - hc).normalized(); h = TK_.ray_cast(c_ + o_ * .016, -o_, .0168)      # skin above, or less than .8 mm below
            if h[0] is not None and h[1].dot(o_) > .3 and h[1].dot(f.normal) > .1: d = .0168 - h[3]; bad += 1; lift(f, w, min(d + .0002, .004), o_)
    log.append(bad)
    if not bad: break
    for v, (d, o_) in mv.items(): v.co += o_ * d
print('hair over the skin', log)
sm = O['Skin'].data; sf = [p.vertices[:] for p in sm.polygons]; TE_ = BVHTree.FromPolygons([v.co[:] for v in sm.vertices], sf); n_ = []      # hair points that come out of the front of the free ear go back behind it
for v in bm.verts:
    if min((Vector(t) - v.co).length for t in TIPS) > .045: continue
    o_ = Vector((math.copysign(1, v.co.x), 0, 0)); h = TE_.ray_cast(v.co + o_ * .0008, -o_, .0045)
    if h[0] is not None and h[1].dot(o_) > .3 and min(EV_[i] for i in sf[h[2]]) >= .75: v.co -= o_ * (h[3] + .0007); n_.append(round(h[3] * 1000, 1))
print('hair behind the ear flap, mm', n_)
bm.to_mesh(me); bm.free(); me.update(); print('hair rim', len(es))
me = O['Blouse'].data; bm = bmesh.new(); bm.from_mesh(me); n_ = 0      # shoulder seam: the blouse reaches under the sleeve, the sleeve starts inside the blouse
for v in bm.verts:
    if v.is_boundary and abs(v.co.x) > .150: t_ = min(1, max(0, (v.co.z - 1.150) / .050)); v.co.x = math.copysign(.1672 + .0063 * t_, v.co.x); n_ += 1      # less far in the armpit, where the sleeve folds away
bm.to_mesh(me); bm.free(); me.update(); TB_ = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]); log = []
for s, k in (('.L', 1), ('.R', -1)):
    v = O['Sleeve' + s].data.vertices; c = Vector((k * .164, -.016, 1.215))
    m_u = len(np.load(P / f'work/sleeve_cols_{s[1]}.npy')) // 2
    for i in range(m_u):
        d = Vector((0, v[i].co.y - c.y, v[i].co.z - c.z)); l = d.length; d.normalize(); h = TB_.ray_cast(c, d); assert h[0] is not None and h[3] < .16
        m = min(0, h[3] - .0045 - l); v[i].co += d * m; d2 = Vector((0, v[m_u + i].co.y - c.y, v[m_u + i].co.z - c.z)); l2 = d2.length; d2.normalize(); h2 = TB_.ray_cast(Vector((k * .1655, c.y, c.z)), d2); m2 = min(0, h2[3] + .0095 - l2) if h2[0] is not None else 0; v[m_u + i].co += d2 * m2; log.append((round(m * 1000), round(m2 * 1000)))
for s, k in (('.L', 1), ('.R', -1)):                         # and no corner of the blouse comes out through the sleeve
    q = O['Sleeve' + s].data; TS_ = BVHTree.FromPolygons([v.co[:] for v in q.vertices], [p.vertices[:] for p in q.polygons]); c = Vector((k * .1735, -.016, 1.215)); bm = bmesh.new(); bm.from_mesh(me)
    for v in bm.verts:
        if v.is_boundary and v.co.x * k > .150:
            c.x = v.co.x; d = Vector((0, v.co.y - c.y, v.co.z - c.z)); l = d.length; d.normalize(); h = TS_.ray_cast(c, d)
            if h[0] is not None and h[3] < .2 and l > h[3] - .0035: v.co += d * (h[3] - .0035 - l); log.append(round((h[3] - .0035 - l) * 1000))
    bm.to_mesh(me); bm.free(); me.update()
print('shoulder seam', n_, log)
for n, o in O.items():                                     # parts laid out from their own rows may come out inside out: the game draws front faces only
    v = np.array([x.co[:] for x in o.data.vertices]); v = v - v.mean(0); vol = 0
    for p in o.data.polygons: q = v[list(p.vertices)]; vol += sum(np.dot(q[0], np.cross(q[i], q[i + 1])) for i in range(1, len(q) - 1))
    if vol < 0: o.data.flip_normals(); print('turned', n, end=' ')
tot = 0
for n, o in O.items():
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    tot += len(o.data.polygons)
print('LOW', tot, {n: len(o.data.polygons) for n, o in O.items()})
out = dict(x.split('=') for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x).get('out', 'low'); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{out}.blend'))
