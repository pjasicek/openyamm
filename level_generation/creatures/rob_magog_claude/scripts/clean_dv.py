"""Baa devil step 1 (after rob_horned_demon_claude clean_hd.py + mirror_hd.py): Meshy Smart Topology -> MM9 STAGE1DEMON
frame (uniform scale SC about the floor, floor on MM9's -1.368, x centred on the chest), welded; face attribute `part`
by connected piece (rules on the normalised Meshy height):
 1 body skin (largest piece), 2 skull ornament, 3 belt, 4 necklace cord, 5 necklace fangs, 6 front panel,
 7 back panel, 8 small head pieces (eyes, teeth).
Then a symmetric body: the head turned back to mirror symmetry about x = 0 (yaw/roll search, blended over the neck), the
figure's right half (x < 0) kept and mirrored, small closed-surface holes filled (panels stay open).
The donor armature (MM9 STAGE1DEMON, true-handed) is imported as `MM9_Rig` at rest.
Args: <meshy glb> <mm9 true glb> <scale> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector, kdtree
MESHY, MM9, SC, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
SC = float(SC); FLOOR = -1.368
rep = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=MM9)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE'); arm.name = 'MM9_Rig'
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o, do_unlink=True)
exist = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=MESHY)
new = [o for o in bpy.data.objects if o not in exist]
body = next(o for o in new if o.type == 'MESH')
Mw = body.matrix_world.copy(); body.parent = None; body.matrix_world = Mw
for o in new:
    if o is not body: bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'; body.data.name = 'Body'
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects: o.select_set(o is body)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = body.data; me.materials.clear()
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
co = np.array([v.co[:] for v in bm.verts])
zmin, H = co[:, 2].min(), np.ptp(co[:, 2])
# pieces (normalised coordinates: z from 0 at the floor, units of the Meshy height)
comp = {}; pieces = []
for v in bm.verts:
    if v in comp: continue
    st = [v]; comp[v] = len(pieces); cur = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in comp: comp[y] = len(pieces); st.append(y); cur.append(y)
    pieces.append(cur)
order = sorted(range(len(pieces)), key=lambda i: -len(pieces[i]))
lab = {}
info = []
for i in order:
    Q = np.array([v.co[:] for v in pieces[i]]); Q[:, 2] = (Q[:, 2] - zmin) / H
    lo, hi = Q.min(0), Q.max(0); c = 0.5 * (lo + hi)
    if i == order[0]: L = 1
    elif c[2] > 0.84: L = 8
    elif 0.64 < c[2] <= 0.84:
        L = 4 if (hi[1] - lo[1]) > 0.08 else 5
    elif hi[2] - lo[2] > 0.18: L = 6 if c[1] < 0 else 7
    elif len(pieces[i]) > 400: L = 2
    else: L = 3
    lab[i] = L
    info.append({'n': len(pieces[i]), 'label': L, 'lo': lo.round(3).tolist(), 'hi': hi.round(3).tolist()})
rep['pieces'] = info
# scale, floor, centre x on the chest (normalised z 0.62..0.75, body)
chest = np.array([lab[comp[v]] == 1 and 0.62 < (v.co.z - zmin) / H < 0.75 for v in bm.verts])
xc = 0.5 * (co[chest, 0].min() + co[chest, 0].max())
for v in bm.verts:
    v.co = Vector(((np.array(v.co[:]) - [xc, 0, zmin]) * SC + [0, 0, FLOOR]).tolist())
rep['scale'] = SC; rep['x_centre_raw'] = float(xc)
attr = bm.faces.layers.int.new('part')
for f in bm.faces:
    f.smooth = True; f[attr] = lab[comp[f.verts[0]]]
vpart = {v: lab[comp[v]] for v in bm.verts}
# head symmetry: yaw/roll/x0 about the neck so the head mirrors onto itself
zt = max(v.co.z for v in bm.verts)
Z1 = FLOOR + 0.86 * (zt - FLOOR); Z0 = FLOOR + 0.80 * (zt - FLOOR)
hv = [v for v in bm.verts if v.co.z > Z1 and vpart[v] in (1, 8)]
Hp = np.array([v.co[:] for v in hv])
neck = [v for v in bm.verts if abs(v.co.z - Z0) < 0.03 and vpart[v] == 1 and abs(v.co.x) < 0.2]
NC = np.array([v.co[:] for v in neck]).mean(0)
rng = np.random.default_rng(0)
Hs = Hp[rng.choice(len(Hp), min(1500, len(Hp)), replace=False)]


def turn(Q, yaw, roll, x0):
    c = np.array([x0, NC[1], Z0])
    cy, sy = np.cos(yaw), np.sin(yaw); cr, sr = np.cos(roll), np.sin(roll)
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]); Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    return (Q - c) @ (Ry @ Rz).T + c - [x0, 0, 0]


def score(Q):
    kd = kdtree.KDTree(len(Q))
    for i, p in enumerate(Q): kd.insert(Vector(p), i)
    kd.balance()
    return float(np.mean([kd.find(Vector((-p[0], p[1], p[2])))[2] for p in Q]))


best = (score(Hs), 0.0, 0.0, 0.0)
for yaw in np.radians(np.arange(-30, 31, 2)):
    for x0 in np.arange(-0.06, 0.061, 0.02):
        s = score(turn(Hs, yaw, 0.0, x0))
        if s < best[0]: best = (s, yaw, 0.0, x0)
for yaw in best[1] + np.radians(np.arange(-2, 2.1, 0.5)):
    for roll in np.radians(np.arange(-6, 6.1, 2)):
        for x0 in best[3] + np.arange(-0.02, 0.021, 0.005):
            s = score(turn(Hs, yaw, roll, x0))
            if s < best[0]: best = (s, yaw, roll, x0)
rep['head_fix'] = {'score0': round(score(Hs), 4), 'score': round(best[0], 4), 'yaw_deg': round(float(np.degrees(best[1])), 1),
                   'roll_deg': round(float(np.degrees(best[2])), 1), 'x0': round(float(best[3]), 3), 'Z0': round(Z0, 3), 'Z1': round(Z1, 3)}
for v in bm.verts:
    if vpart[v] not in (1, 4, 5, 8) or v.co.z < Z0: continue
    w = float(np.clip((v.co.z - Z0) / (Z1 - Z0), 0, 1)); w = w * w * (3 - 2 * w)
    p = np.array(v.co[:])
    v.co = Vector(turn(p[None], best[1] * w, best[2] * w, best[3])[0] + [best[3] * (1 - w), 0, 0])
geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True, dist=1e-5)
for v in bm.verts:
    if abs(v.co.x) < 2e-4: v.co.x = 0
bmesh.ops.mirror(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), axis='X', merge_dist=2e-4)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
attr = bm.faces.layers.int['part']
bnd = [e for e in bm.edges if e.is_boundary]
seen = set(); filled = []
for e in bnd:
    if e in seen: continue
    st = [e]; seen.add(e); cur = [e]
    while st:
        x = st.pop()
        for v in x.verts:
            for y in v.link_edges:
                if y.is_boundary and y not in seen: seen.add(y); st.append(y); cur.append(y)
    part = cur[0].link_faces[0][attr]
    c = np.mean([v.co[:] for x in cur for v in x.verts], 0)
    if part in (6, 7) or len(cur) > 80:
        filled.append(('open', len(cur), part, np.round(c, 3).tolist())); continue
    res = bmesh.ops.holes_fill(bm, edges=cur, sides=0)
    for f in res['faces']:
        f[attr] = part; f.smooth = True
    filled.append(('filled', len(cur), part, np.round(c, 3).tolist()))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
rep['holes'] = filled
bm.to_mesh(me); bm.free()
P = np.array([v.co[:] for v in me.vertices])
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
vp = np.zeros(len(P), int)
for p in me.polygons:
    for v in p.vertices: vp[v] = fp[p.index]
# measurements for the joint fit: per side, leg and arm centre lines (body skin only)
sl = {}
sk = vp == 1
for z in np.arange(FLOOR, FLOOR + 2.4, 0.03):
    m = sk & (np.abs(P[:, 2] - z) < 0.015)
    if m.sum() < 5: continue
    Q = P[m]
    L = Q[Q[:, 0] > 0.02]
    sl[round(float(z), 3)] = {'n': int(m.sum()), 'xmax': round(float(Q[:, 0].max()), 3),
                              'Lx': [round(float(L[:, 0].min()), 3), round(float(L[:, 0].max()), 3)] if len(L) else None,
                              'y': [round(float(Q[:, 1].min()), 3), round(float(Q[:, 1].max()), 3)]}
rep['slices'] = sl
rep['bbox'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
rep['verts'] = len(P); rep['faces'] = len(me.polygons)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('CLEAN pieces', [(d['n'], d['label']) for d in info])
print('HEADFIX', json.dumps(rep['head_fix']), 'HOLES', [h[:3] for h in filled])
print('BBOX', rep['bbox'], 'faces', rep['faces'])
