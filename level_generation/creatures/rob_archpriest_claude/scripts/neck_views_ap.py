"""Neck work (2026-12-12): render a runtime GLB's LOD0 (tier A textures) posed at clips, from the masters' angles
(front, three-quarter as 00_three_quarter, profile as 04_right: face to the right), orthographic, in one fixed world
box so before and after line up. Eevee, a sun from above-front and a grey sky.
Args: <glb> <out dir> <prefix> <zc> <half height> <size> <action:seconds|rest>...
Writes <out dir>/<prefix>_<pose>_<view>.png (pose = action or 'rest')."""
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT, PREFIX = a[:3]; ZC, HALF, SIZE = float(a[3]), float(a[4]), int(a[5]); POSES = a[6:]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 48   # before the import: the importer turns key times into frames at this rate
bpy.ops.import_scene.gltf(filepath=GLB)
print("ACTIONS", [(x.name, tuple(round(v, 1) for v in x.frame_range)) for x in bpy.data.actions])
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == 'Archpriest')
rig = next(m.object for m in body.modifiers if m.type == 'ARMATURE')
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not body: o.hide_render = True
# NECK_NOWINGS=1: delete the wing vertices (over half their weight on Wing_* bones), for the bowed cast whose head the
# wings hide from the side
if os.environ.get('NECK_NOWINGS'):
    import bmesh
    wg = {g.index for g in body.vertex_groups if g.name.startswith('Wing_')}
    bm = bmesh.new(); bm.from_mesh(body.data)
    dl = bm.verts.layers.deform.active
    kill = [v for v in bm.verts if sum(w for g, w in v[dl].items() if g in wg) > 0.5]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(body.data); bm.free()
    print('NOWINGS deleted', len(kill))
# the GLB stands on the floor; the box is in the master's space (floor at the dump's lowest point, as the probes)
FLOOR = float(os.environ.get('NECK_FLOOR', '0'))
sc = bpy.context.scene; sc.render.fps = 48
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.40, 0.42, 0.46, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 2.6; sun.rotation_euler = (math.radians(50), 0, math.radians(-20))
sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE; sc.render.film_transparent = False
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2 * HALF; cam.data.clip_end = 50
C = Vector((0.0, 0.0, ZC - FLOOR))
VIEWS = (('front', Vector((0, 1, 0))), ('quarter', Vector((math.sin(math.radians(35)), math.cos(math.radians(35)), 0))),
         ('profile', Vector((1, 0, 0))))
rig.animation_data_create()
for spec in POSES:
    if spec == 'rest':
        rig.animation_data.action = None
        for pb in rig.pose.bones: pb.matrix_basis.identity()
        name = 'rest'
    else:
        an, secs = spec.split(':')
        act = next(x for x in bpy.data.actions if x.name == an or x.name.split('|')[-1] == an)
        rig.animation_data.action = act
        if hasattr(rig.animation_data, 'action_slot') and act.slots:
            rig.animation_data.action_slot = act.slots[0]
        sc.frame_set(int(round(float(secs) * 48)))
        name = an
    bpy.context.view_layer.update()
    for vn, d in VIEWS:
        cam.location = C - d * 6; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        # NECK_NEAR=<m>: clip what lies nearer than that in front of the centre (the near wing in the side views)
        near = float(os.environ.get("NECK_NEAR", "0"))
        cam.data.clip_start = 6 - near if (near > 0 and vn != "front") else 0.1
        sc.render.filepath = os.path.join(OUT, f'{PREFIX}_{name}_{vn}.png')
        bpy.ops.render.render(write_still=True)
print('NECKVIEWS', PREFIX, POSES)
