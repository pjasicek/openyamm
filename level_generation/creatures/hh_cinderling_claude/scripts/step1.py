"""Step 1: Smart Topology return -> work/step1.blend ('Body'): weld, triangulate, centre on the torso midline, floor
at the lowest talon, scale so the skull top (midline, horns excluded) stands 1.15 m (H-7). The tail barb, returned as a
loose piece behind a gap, is moved onto the tail tip. Point attribute 'part' = loose-part rank (0 = main body).
Args: -- <glb>"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(P, a[0]))
body = next(o for o in bpy.data.objects if o.type == 'MESH'); body.name = 'Body'
for o in list(bpy.data.objects):
    if o != body: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for m in list(body.data.materials): pass
body.data.materials.clear()
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.triangulate(bm, faces=bm.faces)
bm.verts.ensure_lookup_table()
lab = -np.ones(len(bm.verts), int); k = 0
for v in bm.verts:
    if lab[v.index] >= 0: continue
    st = [v]; lab[v.index] = k
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if lab[y.index] < 0: lab[y.index] = k; st.append(y)
    k += 1
sizes = np.bincount(lab); order = np.argsort(-sizes); rank = np.empty(k, int); rank[order] = np.arange(k)
lab = rank[lab]
co = np.array([v.co[:] for v in bm.verts])
main = lab == 0
# torso midline x: median x of main-body verts in the chest band
z0, z1 = co[main, 2].min(), co[main, 2].max(); H = z1 - z0
band = main & (co[:, 2] > z0 + 0.45 * H) & (co[:, 2] < z0 + 0.6 * H) & (np.abs(co[:, 0]) < 0.12)
xm = float(np.median(co[band, 0]))
# skull top: midline main verts in front half above the shoulders, horns are off the midline
head = main & (np.abs(co[:, 0] - xm) < 0.02) & (co[:, 1] < 0.0) & (co[:, 2] > z0 + 0.6 * H)
ztop = float(co[head, 2].max()); zfloor = float(co[:, 2].min())
s = 1.15 / (ztop - zfloor)
print('STEP1 midline x', round(xm, 4), 'skull top', round(ztop, 4), 'floor', round(zfloor, 4), 'scale', round(s, 4))
co = (co - np.array([xm, 0, zfloor])) * s
# centre y on the feet (mean of the lowest 3 cm of main body)
feet = main & (co[:, 2] < 0.03)
co[:, 1] -= co[feet, 1].mean()
# barb: the loose part lying farthest from the torso along +y/+x at the tail tip
cand = [r for r in range(1, k) if (lab == r).sum() > 20]
tail = main & (co[:, 2] < 0.35) & (co[:, 1] > 0.15)
best = None
for r in cand:
    c = co[lab == r].mean(0)
    d = np.linalg.norm(co[tail] - c, axis=1).min() if tail.any() else 9
    if c[2] < 0.6 and (best is None or d < best[1]):
        best = (r, d)
if best:
    r = best[0]; pc = co[lab == r]
    # tail tip = main vertex of the tail farthest from the pelvis (along the tail)
    tp = co[tail]; pelvis = np.array([0, 0, 0.5])
    tip = tp[np.argmax(np.linalg.norm(tp - pelvis, axis=1))]
    near = pc[np.argmin(np.linalg.norm(pc - tip, axis=1))]
    print('STEP1 barb part', r, (lab == r).sum(), 'verts, gap to tail tip cm', round(100 * np.linalg.norm(near - tip), 1))
    co[lab == r] += (tip - near) * 1.0
for v, c in zip(bm.verts, co): v.co = Vector(c)
bm.to_mesh(body.data); bm.free()
at = body.data.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', lab.astype(np.int32))
print('STEP1 verts', len(co), 'tris', len(body.data.polygons), 'bbox', co.min(0).round(3), co.max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work', 'step1.blend'))
