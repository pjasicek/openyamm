"""Imp step 1: Meshy Smart Topology -> the LoMM GARGOYLE frame (metres, Blender z up, front -y), welded, scaled so
the head top (horns included) stands as high above the floor as the donor's in its Stand clip (frame 0), the soles on
the donor's Stand floor. Face attribute `part` by connected piece: 1 body (the largest), 5 teeth (small pieces in
front of the mouth), 6 other head pieces (horn and frill bits). The donor armature is imported as `Donor_Rig`, posed
at Stand frame 0 (the fit starts there). Args: <meshy glb> <donor glb> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector
MESHY, DONOR, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
rep = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=DONOR)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE'); arm.name = 'Donor_Rig'
act = bpy.data.actions.get('Stand')
arm.animation_data_create(); arm.animation_data.action = act
sc.frame_set(int(act.frame_range[0]))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in [o for o in sc.objects if o.type == 'MESH' and o.parent is arm]:
    e = o.evaluated_get(dg); m = e.to_mesh()
    pts.append(np.array([e.matrix_world @ v.co for v in m.vertices])); e.to_mesh_clear()
D = np.concatenate(pts)
floor = float(D[:, 2].min()); top = float(D[:, 2].max())
# donor head top: points within 0.25 m of the head joint's x (wings excluded)
hx = (arm.matrix_world @ arm.pose.bones['Bip01 Head'].head).x
cen = np.abs(D[:, 0] - hx) < 0.12
dtop = float(D[cen, 2].max())
rep['donor'] = {'floor': floor, 'top_all': top, 'head_top': dtop}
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
wid = np.ptp(co[:, 0])
up = co[:, 2] > zmin + 0.5 * np.ptp(co[:, 2])
# centre x on the head and torso column (the wings are symmetric enough, the body is not centred in Meshy's box)
col = up & (np.abs(co[:, 0] - np.median(co[up, 0])) < 0.12 * wid)
xc = float(np.median(co[col, 0]))
ccol = np.abs(co[:, 0] - xc) < 0.10 * wid
htop = float(co[ccol, 2].max())
SC = (dtop - floor) / (htop - zmin)
yc = float(np.median(co[ccol & up, 1]))
for v in bm.verts:
    v.co = Vector(((np.array(v.co[:]) - [xc, yc, zmin]) * SC + [0, 0, floor]).tolist())
rep['scale'] = SC; rep['raw_centre'] = [xc, yc, float(zmin)]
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
order = sorted(range(len(pieces)), key=lambda i: -len(pieces[i]))
P0 = np.array([v.co[:] for v in pieces[order[0]]])
head = P0[(np.abs(P0[:, 0]) < 0.1) & (P0[:, 2] > dtop - 0.4)]
snout_y = float(head[:, 1].min())
lab = {order[0]: 1}
for i in order[1:]:
    P = np.array([v.co[:] for v in pieces[i]])
    c = P.mean(0)
    # teeth: small pieces near the snout front (most negative y); the rest are horn and frill bits
    lab[i] = 5 if c[1] < snout_y + 0.12 else 6
rep['snout_y'] = snout_y
for i in order:
    P = np.array([v.co[:] for v in pieces[i]])
    info.append({'i': i, 'n': len(pieces[i]), 'label': lab[i], 'lo': P.min(0).round(3).tolist(),
                 'hi': P.max(0).round(3).tolist()})
rep['pieces'] = info
for f in bm.faces: f.smooth = True
attr = bm.faces.layers.int.new('part')
for f in bm.faces: f[attr] = lab[comp[f.verts[0]]]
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
    loops.append({'edges': len(cur), 'centre': P.mean(0).round(3).tolist(), 'part': lab[comp[cur[0].verts[0]]]})
rep['boundary_loops'] = loops
bm.to_mesh(me); bm.free()
P = np.array([v.co[:] for v in me.vertices])
rep['bbox'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
rep['tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('CLEAN scale %.4f donor %s' % (SC, rep['donor']))
print('PIECES', [(d['n'], d['label']) for d in info])
print('LOOPS', [(l['edges'], l['part'], l['centre']) for l in loops])
print('BBOX', rep['bbox'], 'TRIS', rep['tris'])
