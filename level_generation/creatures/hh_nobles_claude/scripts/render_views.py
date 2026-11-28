"""Rest-pose orthographic views of a GLB for Codex shape guides and before/after sheets (Eevee, soft light).
Usage: blender --background --python render_views.py -- <in.glb> <out_prefix> [size] [views=front,back,left,right,tq]
       [hide=substr,...] [grey=1]
Front is Blender -Y (glTF +Z). 'left' = the creature's left side (camera on +X... see code), 'tq' front-right 3/4."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
size = int(args[2]) if len(args) > 2 else 1024
opts = dict(a.split('=', 1) for a in args[3:])
views = opts.get('views', 'front,back,left,right,tq').split(',')
hide = [h for h in opts.get('hide', '').split(',') if h]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for arm in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if arm.animation_data:
        arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not any(k in o.name or k in o.data.name
          for k in ('Shadow', 'LOD')) and not any(h in o.name for h in hide)]
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in meshes:
        o.hide_render = True
if opts.get('grey') == '1':
    g = bpy.data.materials.new('grey'); g.diffuse_color = (0.6, 0.6, 0.6, 1)
    for o in meshes:
        for s in o.material_slots:
            s.material = g
dg = bpy.context.evaluated_depsgraph_get()
co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.evaluated_get(dg).data.vertices]) for o in meshes])
lo, hi = co.min(0), co.max(0)
c = Vector((lo + hi) / 2); ext = float((hi - lo).max())
print('EXTENT', np.round(lo, 3), np.round(hi, 3))
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 2.0
sc.render.resolution_x = sc.render.resolution_y = size; sc.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = ext * 1.04
dirs = {'front': (0, 1, 0), 'back': (0, -1, 0), 'left': (-1, 0, 0), 'right': (1, 0, 0), 'tq': (0.7, 1, -0.15)}
# camera looks along d; front camera sits at -Y looking +Y. 'left' view shows the creature's left side: the creature
# faces -Y, its left hand is at +X, so the camera sits at +X looking -X.
for name in views:
    d = Vector(dirs[name]).normalized()
    cam.location = c - d * ext * 4; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sun.rotation_euler.x -= math.radians(25)
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
print('RENDERED', out)
