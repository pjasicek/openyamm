"""Textured review renders straight from a GLB (no weld, the file's own normals), one per shot and skin, for the
before/after sheets. Skins: work/tiers/<variant>.png (tier_bake.py) replaces the body material's base colour.
Shot spec (json list): {"name", "clip", "t" (0-1 of the clip), "dir": [x,y,z] camera direction from the target in
Blender axes (the model faces -Y), "focus": "body" | "bone:<name>" | "vg:<group>" (centroid of vertices weighted > 0.5),
"scale": ortho size (body: bbox x scale), "offset": [x,y,z] added to the target}.
Usage: blender -b -P shots.py -- <glb> <node> <shots.json> <out dir> <tiers comma list | all> [res]"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, node, spec, out, tiers = a[:5]; res = int(a[5]) if len(a) > 5 else 640
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shots = json.load(open(spec))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
body = bpy.data.objects[node]
rig = next(m.object for m in body.modifiers if m.type == 'ARMATURE')
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not body:
        o.hide_render = True
sc = bpy.context.scene
tex_node = next(n for n in body.active_material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and
                any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links))
tdir = os.path.join(HERE, 'work', 'tiers')
names = sorted(f[:-4] for f in os.listdir(tdir)) if tiers == 'all' else tiers.split(',')
imgs = {t: bpy.data.images.load(os.path.join(tdir, t + '.png')) for t in names}
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2
sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
fill = bpy.data.objects.new('Fill', bpy.data.lights.new('Fill', 'SUN')); fill.data.energy = 0.8
fill.rotation_euler = (math.radians(70), 0, math.radians(150)); sc.collection.objects.link(fill)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.30, .31, .34, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
sc.view_settings.view_transform = 'Standard'; sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = sc.render.resolution_y = res
gi = {g.name: g.index for g in body.vertex_groups}
os.makedirs(out, exist_ok=True)
for s in shots:
    act = bpy.data.actions[s['clip']]; rig.animation_data_create(); rig.animation_data.action = act
    if len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range; f = f0 + (f1 - f0) * s.get('t', 0)
    sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    P = np.array([body.matrix_world @ v.co for v in me.vertices]); ev.to_mesh_clear()
    foc = s.get('focus', 'body')
    if foc == 'body':
        lo, hi = P.min(0), P.max(0); tgt = Vector((lo + hi) / 2); scale = float((hi - lo).max()) * s.get('scale', 1.12)
    elif foc.startswith('bone:'):
        pb = rig.pose.bones[foc[5:]]; tgt = rig.matrix_world @ pb.head; scale = s['scale']
    else:
        g = gi[foc[3:]]
        sel = [v.index for v in body.data.vertices if any(e.group == g and e.weight > 0.5 for e in v.groups)]
        tgt = Vector(P[sel].mean(0)); scale = s['scale']
    tgt += Vector(s.get('offset', (0, 0, 0)))
    d = Vector(s['dir']).normalized(); cam.location = tgt + d * 6; cam.data.ortho_scale = scale
    cam.data.clip_end = 20; cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for t in names:
        tex_node.image = imgs[t]
        sc.render.filepath = os.path.join(out, f"{t}__{s['name']}.png"); bpy.ops.render.render(write_still=True)
print('SHOTS DONE', len(shots), 'x', len(names))
