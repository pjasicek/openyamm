"""Render a GLB LOD0 node with a per-face label colour (labels from an .npy per GLB face, in primitive order), clay.
blender -b -P label_view.py -- <glb> <node> <labels.npy> <out_prefix> <views: name=x,y,z:dist:target_z,...>
Views give the camera direction (Blender coords, z up), distance and target height (m)."""
import sys, os, math
import bpy, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
argv = sys.argv[sys.argv.index('--') + 1:]
glb, node, labp, out = argv[:4]
views = argv[4].split(',,')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bglbio as gb
doc, b = gb.read(glb); nd = next(n for n in doc['nodes'] if n.get('name') == node and 'mesh' in n)
cent = np.concatenate([p['POSITION'][p['T']].mean(1) for p in gb.prims(doc, b, nd['mesh'])])
lab = np.load(labp)
obj = bpy.data.objects[node]
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not obj:
        o.hide_render = True
me = obj.data
kd = KDTree(len(cent))
for i, c in enumerate(cent):
    kd.insert((c[0], -c[2], c[1]), i)
kd.balance()
pal = np.array([(0.75, 0.72, 0.68), (0.95, 0.25, 0.2), (0.2, 0.75, 0.3), (0.25, 0.45, 0.95), (0.95, 0.8, 0.15),
                (0.85, 0.3, 0.85), (0.15, 0.85, 0.85), (0.5, 0.3, 0.15), (0.3, 0.3, 0.3), (1, 0.55, 0.1)])
ca = me.color_attributes.new('lab', 'BYTE_COLOR', 'CORNER')
for p in me.polygons:
    c = sum((me.vertices[v].co for v in p.vertices), Vector()) / len(p.vertices)
    _, i, d = kd.find(c)
    col = pal[int(lab[i]) % len(pal)]
    for li in p.loop_indices:
        ca.data[li].color = (*col, 1)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = True
sc.render.resolution_x = sc.render.resolution_y = 700
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 60
for v in views:
    name, d, dist, tz = v.split(':')
    d = Vector([float(x) for x in d.split(',')]).normalized(); tgt = Vector([float(x) for x in tz.split(";")]) if ";" in tz else Vector((0, 0, float(tz)))
    cam.location = tgt + d * float(dist)
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.abspath(f'{out}_{name}.png'); bpy.ops.render.render(write_still=True)
