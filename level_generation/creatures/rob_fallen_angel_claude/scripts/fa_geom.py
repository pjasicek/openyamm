"""Fallen Angel geometry, step 1: imports the copied base (work/base/mm7_m150.glb), keeps LOD0 + rig, rest pose;
deletes the kilt, its tabs, the thighs, knees and greaves under the robe (build_parts.py's rule, same face count),
welds the UV-seam splits (1e-5 m), and joins the robe and hair parts (work/parts_v1.npz, glTF coordinates) with their
vertex-group weights. Saves the blend and a static preview GLB.
Usage: run_creature_blender.sh ... fa_geom.py <base glb> <parts npz> <out blend> <preview glb>"""
import bpy
import bmesh
import sys
import json
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
GLB, PARTS, OUT, PREVIEW = args[:4]
parts = np.load(PARTS)
prm = json.loads(str(parts['params']))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
body = next(o for o in meshes if o.data.name == 'M150')
for o in meshes:
    if o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'
body.data.name = 'Body'
mw = np.array(body.matrix_world)
assert np.allclose(mw, np.eye(4), atol=1e-6), mw
me = body.data
gnames = {g.index: g.name for g in body.vertex_groups}


def gl(co):
    """Blender world -> glTF (x, y up, z front)."""
    return np.array([co[0], co[2], -co[1]])


def bl(p):
    return (float(p[0]), float(-p[2]), float(p[1]))


dom = []
for v in me.vertices:
    best = max(v.groups, key=lambda g: g.weight) if len(v.groups) else None
    dom.append(gnames[best.group] if best else '')
armish = np.array([any(s in n for s in ('Arm', 'Hand', 'Finger', 'Wing', 'Forearm', 'Shield', 'Sword')) for n in dom])
G = np.array([gl(v.co) for v in me.vertices])
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
kill = []
for f in bm.faces:
    ids = [v.index for v in f.verts]
    p = G[ids]
    if ((p[:, 1] > prm['del_lo']) & (p[:, 1] < prm['del_hi'])).all() and (np.abs(p[:, 0]) < prm['del_x']).all() \
            and not armish[ids].any():
        kill.append(f)
print('DELETE faces', len(kill), 'expected', int(parts['del_face'].sum()))
bmesh.ops.delete(bm, geom=kill, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
r = bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(me)
bm.free()
print('BODY after delete+weld', len(me.vertices), 'verts', len(me.polygons), 'faces')


def add_part(name, V, F, weights):
    m = bpy.data.meshes.new(name)
    m.from_pydata([bl(p) for p in V], [], [list(map(int, q)) for q in F])
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    for gname, w in weights.items():
        vg = o.vertex_groups.new(name=gname)
        for i, wi in enumerate(w):
            if wi > 1e-4:
                vg.add([i], float(wi), 'REPLACE')
    return o


robe = add_part('Robe', parts['RV'], parts['RF'], json.loads(str(parts['robe_w'])))
hair = add_part('HairCurtain', parts['HV'], parts['HF'], json.loads(str(parts['hair_w'])))
# material slot 0 for everything (the body keeps its slot)
for o in (robe, hair):
    for mat in body.data.materials[:1]:
        o.data.materials.append(mat)
# face sets kept as integer attribute 'part' (0 body, 1 robe, 2 hair) for later steps
for o, k in ((body, 0), (robe, 1), (hair, 2)):
    at = o.data.attributes.new('part', 'INT', 'FACE')
    at.data.foreach_set('value', [k] * len(o.data.polygons))
for o in bpy.data.objects:
    o.select_set(o in (body, robe, hair))
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
print('JOINED', len(body.data.vertices), 'verts', len(body.data.polygons), 'faces',
      sum(len(p.vertices) - 2 for p in body.data.polygons), 'tris')
# normalise weights
for v in body.data.vertices:
    s = sum(g.weight for g in v.groups)
    if s > 0:
        for g in v.groups:
            g.weight /= s
bpy.ops.wm.save_as_mainfile(filepath=OUT)
for o in bpy.data.objects:
    o.select_set(o in (body, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=PREVIEW, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_materials='EXPORT')
print('SAVED', OUT, PREVIEW)
