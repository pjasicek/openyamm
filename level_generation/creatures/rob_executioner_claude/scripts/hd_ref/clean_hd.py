"""Horned Demon step 1: Meshy Smart Topology -> MM9 GEZZAMPT frame (scale SC, floor on MM9's floor -1.29), welded,
face attribute `part` by connected piece: 1 torso/arms/head shell, 2 legs + tail, 3 pauldrons, 4 beard (small pieces
near the chin), 0 other. Reports boundary loops and slices of the limbs (centre per height band) for the joint fit.
The donor armature (MM9 GEZZAMPT, true-handed) is imported as `MM9_Rig` at rest.
Args: <meshy glb> <mm9 true glb> <scale> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector
MESHY, MM9, SC, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
SC = float(SC); FLOOR = -1.29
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
co = np.array([v.co[:] for v in bm.verts])
zmin = co[:, 2].min()
# centre x on the torso (z in the upper third), keep y
up = co[:, 2] > zmin + 0.55 * np.ptp(co[:, 2])
xc = 0.5 * (co[up, 0].min() + co[up, 0].max())
for v in bm.verts:
    p = (np.array(v.co[:]) - [xc, 0, zmin]) * SC + [0, 0, FLOOR]
    v.co = Vector(p)
rep['scale'] = SC; rep['x_centre_raw'] = float(xc)
# pieces
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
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
info = []
lab_piece = {}
for i, cur in enumerate(pieces):
    P = np.array([v.co[:] for v in cur])
    lo, hi = P.min(0), P.max(0)
    info.append({'i': i, 'n': len(cur), 'lo': lo.round(3).tolist(), 'hi': hi.round(3).tolist()})
order = sorted(range(len(pieces)), key=lambda i: -len(pieces[i]))
lab_piece[order[0]] = 1 if info[order[0]]['hi'][2] > info[order[1]]['hi'][2] else 2
lab_piece[order[1]] = 3 - lab_piece[order[0]]
for i in order[2:]:
    lo, hi = np.array(info[i]['lo']), np.array(info[i]['hi'])
    if abs(0.5 * (lo[0] + hi[0])) < 0.08 and hi[0] - lo[0] < 0.12:
        lab_piece[i] = 4          # beard
    elif hi[2] - lo[2] > 0.15:
        lab_piece[i] = 3          # pauldron plates
    else:
        lab_piece[i] = 0
for d in info: d['label'] = lab_piece[d['i']]
rep['pieces'] = info
for f in bm.faces:
    f.smooth = True
attr = bm.faces.layers.int.new('part')
for f in bm.faces:
    f[attr] = lab_piece[comp[f.verts[0]]]
# boundary loops
bnd = [e for e in bm.edges if e.is_boundary]
seen = set(); loops = []
for e in bnd:
    if e in seen: continue
    st = [e]; seen.add(e); cur = [e]
    while st:
        x = st.pop()
        for v in x.verts:
            for y in v.link_edges:
                if y.is_boundary and y not in seen: seen.add(y); st.append(y); cur.append(y)
    P = np.array([v.co[:] for x in cur for v in x.verts])
    loops.append({'edges': len(cur), 'centre': P.mean(0).round(3).tolist(), 'part': lab_piece[comp[cur[0].verts[0]]]})
rep['boundary_loops'] = loops
bm.to_mesh(me); bm.free()
# slices: per side, legs (part 2) and arms (part 1, |x| > 0.25)
P = np.array([v.co[:] for v in me.vertices])
vp = np.zeros(len(P), int)
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
for p in me.polygons:
    for v in p.vertices: vp[v] = fp[p.index]
sl = {}
for side, sx in (('L', 1), ('R', -1)):
    rows = []
    for z in np.arange(FLOOR, FLOOR + 1.3, 0.04):
        m = (vp == 2) & (P[:, 0] * sx > 0.02) & (np.abs(P[:, 2] - z) < 0.02) & (P[:, 1] < 0.15)
        if m.sum() < 5: continue
        Q = P[m]
        rows.append([round(float(z), 3), round(float(Q[:, 0].mean()), 3), round(float(Q[:, 1].min()), 3), round(float(Q[:, 1].max()), 3), round(float(Q[:, 1].mean()), 3)])
    sl[side + '_leg'] = rows
rep['slices'] = sl
rep['bbox'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('CLEAN pieces', [(d['n'], d['label']) for d in info], 'loops', [(l['edges'], l['part'], l['centre']) for l in loops])
print('BBOX', rep['bbox'])
