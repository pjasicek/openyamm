"""Magog King mesh (T of rob_devil): the devil's uv_v1 body without the whip (faces with the whip attribute, the Whip_Grip
chain and Socket_WhipTip), plus
  - a tail on the MM9 STAGE1DEMON tail chain (Xtailbase .. XtailE, unweighted in the devil): a tapered tube through the
    chain's joints from just inside the lower back, then a barbed arrowhead on XtailE; rigid weights blended between
    neighbouring tail bones, the root held by the pelvis; UV strips packed into free cells of the body atlas (the
    whip's old charts are free now); its paint is added by paint_tail_mg.py from the rects in work/tail_uv.json;
  - Socket_Palm_Right: a non-deforming bone on the right hand, 4.5 cm off the palm (palm frame from the devil's fist
    calculation), for the fire in the hand (cast and ranged charge, clip effects).
Args: <in blend> <out blend> <out json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
IN, OUT, OJ = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
LIFT = 1.303
rep = {}

# ---- remove the whip
nf = len(me.polygons)
wf = np.zeros(nf, np.int32); me.attributes['whip'].data.foreach_get('value', wf)
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(wf)[0]], context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(me); bm.free()
rep['whip_faces_removed'] = int(wf.sum()); rep['faces_after'] = len(me.polygons)
WHIPB = [b.name for b in rig.data.bones if b.name.startswith('Whip') or b.name == 'Socket_WhipTip']
for n in WHIPB:
    if n in body.vertex_groups:
        body.vertex_groups.remove(body.vertex_groups[n])

# ---- the tail lives in the 1K head set (HeadUV, 41 % free; the body atlas has only scattered gaps): occupancy of the
# head faces' HeadUV charts; the tail's own density TD in head-texture px per metre
G = 256; TEXSIZE = 1024; PX = TEXSIZE / G
hdf = np.zeros(len(me.polygons), np.int32); me.attributes['head'].data.foreach_get('value', hdf)
uvl = np.zeros(len(me.loops) * 2); me.uv_layers['UVMap'].data.foreach_get('uv', uvl); uvl = uvl.reshape(-1, 2)
huv = np.zeros(len(me.loops) * 2); me.uv_layers['HeadUV'].data.foreach_get('uv', huv); huv = huv.reshape(-1, 2)
co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
occ = np.zeros((G, G), bool)
a3 = a2 = 0.0
for p in me.polygons:
    li = list(p.loop_indices); vi = list(p.vertices)
    for k in range(1, len(li) - 1):
        t = uvl[[li[0], li[k], li[k + 1]]]; q = co[[vi[0], vi[k], vi[k + 1]]]
        a2 += abs(float(np.cross(np.append(t[1] - t[0], 0), np.append(t[2] - t[0], 0))[2])) / 2
        a3 += np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) / 2
        if not hdf[p.index]:
            continue
        t = huv[[li[0], li[k], li[k + 1]]]
        lo = np.floor(t.min(0) * G).astype(int); hi = np.ceil(t.max(0) * G).astype(int)
        xs = np.arange(max(lo[0], 0), min(hi[0], G)); ys = np.arange(max(lo[1], 0), min(hi[1], G))
        if not len(xs) or not len(ys):
            continue
        X, Y = np.meshgrid(xs + 0.5, ys + 0.5); P = np.stack([X / G, Y / G], -1)
        d0 = t[1] - t[0]; d1 = t[2] - t[0]; den = d0[0] * d1[1] - d0[1] * d1[0]
        if abs(den) < 1e-12:
            continue
        r = P - t[0]; u = (r[..., 0] * d1[1] - r[..., 1] * d1[0]) / den; v = (d0[0] * r[..., 1] - d0[1] * r[..., 0]) / den
        m = (u > -0.6 / G * 4) & (v > -0.6 / G * 4) & (u + v < 1 + 0.6 / G * 4)       # conservative cover
        occ[Y[m].astype(int), X[m].astype(int)] = True
dens = math.sqrt(a2 / a3) * 2048                          # body density (2K)
o2 = occ.copy()
o2[1:] |= occ[:-1]; o2[:-1] |= occ[1:]; o2[:, 1:] |= occ[:, :-1]; o2[:, :-1] |= occ[:, 1:]
occ = o2
rep['density_px_per_m'] = round(dens, 1); rep['atlas_occupied_cells'] = round(float(occ.mean()), 3)

# ---- tail curve through the chain
bones = ['Xtailbase', 'Xtailpiv', 'XtailA', 'XtailB', 'XtailC', 'XtailD', 'XtailE']
J = [np.array(rig.data.bones[n].head_local) for n in bones]
near = co[(np.abs(co[:, 0]) < 0.035) & (np.abs(co[:, 2] - J[0][2]) < 0.04)]
surf_y = float(near[:, 1].max())
root = np.array([0.0, surf_y - 0.035, J[0][2] + 0.02])
d_end = J[6] - J[5]; d_end = d_end / np.linalg.norm(d_end)
curl = np.array([0.0, 0.85, 0.5]); curl /= np.linalg.norm(curl)        # the last span bends back up off the floor
end = J[6] + 0.13 * (0.4 * d_end + 0.6 * curl) / np.linalg.norm(0.4 * d_end + 0.6 * curl)
ctrl = [root] + [j for j in J[1:]] + [end]
rep['surface_y'] = round(surf_y, 3); rep['root'] = root.round(3).tolist(); rep['end'] = end.round(3).tolist()


def catmull(pts, n=24):
    P = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n; p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1]); return np.array(out)


dense = catmull(ctrl)
seg = np.linalg.norm(np.diff(dense, axis=0), axis=1); s_acc = np.concatenate([[0], np.cumsum(seg)]); L = s_acc[-1]
NR = int(round(L / 0.032)) + 1; SIDES = 10
ss = np.linspace(0, L, NR)
cen = np.stack([np.interp(ss, s_acc, dense[:, k]) for k in range(3)], 1)
tan = np.gradient(cen, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
ref = np.array([1.0, 0, 0]); frames = []
nrm = ref - tan[0] * tan[0].dot(ref); nrm /= np.linalg.norm(nrm)
for i in range(NR):                                      # parallel transport
    if i:
        nrm = nrm - tan[i] * tan[i].dot(nrm); nrm /= np.linalg.norm(nrm)
    frames.append((nrm.copy(), np.cross(tan[i], nrm)))
R0, R1 = 0.052, 0.015
rad = R0 + (R1 - R0) * (ss / L) ** 0.75
rep['tail_length'] = float(L); rep['rings'] = NR; rep['R0'] = R0; rep['R1'] = R1; rep['sides'] = SIDES

verts = []; faces = []; fuv = []; fvw = []          # fvw: per vertex {group: w}
# joint arclengths of the chain on the curve (nearest dense point)
js = [float(s_acc[np.argmin(np.linalg.norm(dense - j, axis=1))]) for j in J] + [float(L)]
centres = [(js[k] + js[k + 1]) / 2 for k in range(len(bones))]


def tail_weights(s):
    w = {}
    if s <= centres[0]:
        w[bones[0]] = 1.0
    elif s >= centres[-1]:
        w[bones[-1]] = 1.0
    else:
        k = int(np.searchsorted(centres, s)) - 1; f = (s - centres[k]) / (centres[k + 1] - centres[k])
        w[bones[k]] = 1 - f; w[bones[k + 1]] = f
    pel = float(np.clip(1 - (s - 0.03) / 0.07, 0, 1))      # root ring held by the pelvis, blending out by 10 cm
    if pel > 0:
        w = {k: v * (1 - pel) for k, v in w.items()}; w['Bip01 Pelvis'] = w.get('Bip01 Pelvis', 0) + pel
    return w


for i in range(NR):
    n1, n2 = frames[i]
    for j in range(SIDES):
        a = 2 * math.pi * j / SIDES
        verts.append(cen[i] + rad[i] * (math.cos(a) * n1 + math.sin(a) * n2)); fvw.append(tail_weights(ss[i]))
# UV strips: split the tube into segments that fit free atlas cells (strip width = mean circumference * density)
TD = float(__import__('os').environ.get('TAIL_TD', 420))   # head-texture px per metre (body: ~818 px/m at 2K)
circ = 2 * math.pi * rad
tube_faces = []
for i in range(NR - 1):
    for j in range(SIDES):
        a, b = i * SIDES + j, i * SIDES + (j + 1) % SIDES
        tube_faces.append((i, j, [a, a + SIDES, b + SIDES, b]))
sat = np.cumsum(np.cumsum(occ.astype(int), 0), 1)


def free(y, x, h, w):
    if y + h > G or x + w > G:
        return False
    t = sat[y + h - 1, x + w - 1] - (sat[y - 1, x + w - 1] if y else 0) - (sat[y + h - 1, x - 1] if x else 0) \
        + (sat[y - 1, x - 1] if x and y else 0)
    return t == 0


def place(h, w):
    global sat
    for y in range(G):
        for x in range(G):
            for (hh, ww, rot) in ((h, w, False), (w, h, True)):
                if free(y, x, hh, ww):
                    occ[max(0, y - 1):y + hh + 1, max(0, x - 1):x + ww + 1] = True
                    sat = np.cumsum(np.cumsum(occ.astype(int), 0), 1)
                    return y, x, rot
    return None


rects = []; seg_rings = []
i0 = 0
while i0 < NR - 1:                                       # greedy: the longest run of rings that fits somewhere
    best = None
    for i1 in range(NR - 1, i0, -1):
        wcell = int(math.ceil(circ[i0:i1 + 1].max() * TD / PX)) + 1
        hcell = int(math.ceil((ss[i1] - ss[i0]) * TD / PX)) + 1
        pl = place(hcell, wcell)
        if pl:
            best = (i1, pl, hcell, wcell); break
    if not best:
        raise SystemExit('no free atlas cell for the tail strip at ring %d' % i0)
    i1, (y, x, rot), hcell, wcell = best
    rects.append(dict(rings=[i0, i1], y=y, x=x, h=hcell, w=wcell, rot=rot, kind='tube')); i0 = i1
rep['tube_rects'] = len(rects); rep['TD'] = TD; rep['texsize'] = TEXSIZE
for (i, j, quad) in tube_faces:
    r = next(r for r in rects if r['rings'][0] <= i < r['rings'][1])
    i0, i1 = r['rings']; uvq = []
    for (ri, cj) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
        u = cj / SIDES; v = (ss[ri] - ss[i0]) / max(ss[i1] - ss[i0], 1e-6)
        mu, mv = 0.5 / r['w'], 0.5 / r['h']               # half a cell of margin inside the rect
        u = mu + u * (1 - 2 * mu); v = mv + v * (1 - 2 * mv)
        if r['rot']:
            u, v = v, u
            cu = (r['x'] + u * r['h']) / G; cv = (r['y'] + v * r['w']) / G
        else:
            cu = (r['x'] + u * r['w']) / G; cv = (r['y'] + v * r['h']) / G
        uvq.append((cu, cv))
    faces.append(quad); fuv.append(uvq)

# arrowhead: flat-shaded (own vertices per face), on XtailE
tip_dir = tan[-1]; lat = frames[-1][0]; up = np.cross(tip_dir, lat)
base = cen[-1] - 0.01 * tip_dir
HW, HT, LEN, BACK = 0.072, 0.03, 0.17, 0.045
P = dict(tip=base + LEN * tip_dir, l=base + HW * lat - BACK * tip_dir, r=base - HW * lat - BACK * tip_dir,
         t=base + HT * up, b=base - HT * up, n=base + 0.025 * tip_dir)
tris = [('tip', 'l', 't'), ('tip', 't', 'r'), ('tip', 'r', 'b'), ('tip', 'b', 'l'),
        ('n', 't', 'l'), ('n', 'r', 't'), ('n', 'b', 'r'), ('n', 'l', 'b')]
pl = None
for sc in (1.0, 0.8, 0.65, 0.5, 0.4):                    # the arrowhead may take a lower density than the body
    sp_w = int(math.ceil(2 * HW * TD * sc / PX)) + 2; sp_h = int(math.ceil((LEN + BACK) * TD * sc / PX)) + 2
    pl = place(sp_h, sp_w)
    if pl:
        rep['spade_density_scale'] = sc; break
if not pl:
    raise SystemExit('no free atlas cell for the arrowhead: %s occ %.3f' % (json.dumps(rects), occ.mean()))
y, x, rot = pl; rects.append(dict(y=y, x=x, h=sp_h, w=sp_w, rot=rot, kind='spade'))
for tri in tris:
    q = [P[k] for k in tri]
    nn = np.cross(q[1] - q[0], q[2] - q[0])
    if nn.dot(np.mean(q, 0) - (base + 0.06 * tip_dir)) < 0:   # outward winding (from a point inside the head)
        tri = (tri[0], tri[2], tri[1]); q = [P[k] for k in tri]
    idx = []
    uvq = []
    for p in q:
        idx.append(len(verts)); verts.append(p); fvw.append({'XtailE': 1.0})
        lu = (p - base).dot(lat) / (2 * HW) + 0.5; lv = ((p - base).dot(tip_dir) + BACK) / (LEN + BACK)
        lu = 0.08 + 0.84 * lu; lv = 0.08 + 0.84 * lv
        if rot:
            lu, lv = lv, lu; cu = (x + lu * sp_h) / G; cv = (y + lv * sp_w) / G
        else:
            cu = (x + lu * sp_w) / G; cv = (y + lv * sp_h) / G
        uvq.append((cu, cv))
    faces.append(idx); fuv.append(uvq)

tm = bpy.data.meshes.new('Tail'); tm.from_pydata([tuple(v) for v in verts], [], faces); tm.update()
tm.uv_layers.new(name='UVMap'); ul = tm.uv_layers.new(name='HeadUV')
k = 0
for p, uvq in zip(tm.polygons, fuv):
    for li, uv in zip(p.loop_indices, uvq):
        ul.data[li].uv = uv
to = bpy.data.objects.new('Tail', tm); bpy.context.scene.collection.objects.link(to)
to.parent = rig; to.matrix_world = body.matrix_world.copy()
for vi, w in enumerate(fvw):
    for g, wt in w.items():
        if wt <= 1e-4:
            continue
        vg = to.vertex_groups.get(g) or to.vertex_groups.new(name=g); vg.add([vi], wt, 'REPLACE')
mod = to.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
# outward normals on the tube (ring order decides it): flip if the first quad faces the curve
tm.calc_loop_triangles() if hasattr(tm, 'calc_loop_triangles') else None
p0 = tm.polygons[0]; cpos = np.array(p0.center); nv = np.array(p0.normal)
if nv.dot(cpos - cen[0]) < 0:
    bm = bmesh.new(); bm.from_mesh(tm)
    tube_n = len(tube_faces)
    bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in range(tube_n)])
    bm.to_mesh(tm); bm.free(); rep['tube_flipped'] = True
tail_faces = len(tm.polygons)
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); to.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
rep['tail_faces'] = tail_faces; rep['faces_total'] = len(me.polygons)
ta = me.attributes.get('tail') or me.attributes.new('tail', 'INT', 'FACE')
tv = np.zeros(len(me.polygons), np.int32); tv[-tail_faces:] = 1; ta.data.foreach_set('value', tv)
hd2 = np.zeros(len(me.polygons), np.int32); me.attributes['head'].data.foreach_get('value', hd2)
hd2[-tail_faces:] = 1; me.attributes['head'].data.foreach_set('value', hd2)      # the head material carries the tail

# ---- armature: drop the whip chain, add the palm socket
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for n in WHIPB:
    if n in eb:
        eb.remove(eb[n])
fist = json.load(open(bpy.path.abspath('//../../rob_devil_claude/work/fist.json')))
g2b = lambda v: Vector((v[0], -v[2], v[1] - LIFT))
wr = np.array(fist['wrist']); h = np.array(fist['palm_h']); n_ = np.array(fist['palm_n'])
pc = wr + 0.065 * h + 0.045 * n_
sb = eb.new('Socket_Palm_Right'); sb.head = g2b(pc); sb.tail = g2b(pc + 0.04 * n_); sb.parent = eb['Bip01 R Hand']
sb.use_deform = False
rep['palm_socket_gltf'] = pc.round(4).tolist()
bpy.ops.object.mode_set(mode='OBJECT')
rep['bones'] = len(rig.data.bones)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(dict(rep, rects=rects, grid=G), open(OJ, 'w'), indent=1)
print('MAGOG', json.dumps(rep)[:900])
