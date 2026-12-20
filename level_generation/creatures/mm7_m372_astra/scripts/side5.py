"""Lead's eye-height camera, framing and lighting on both sides of the standing figure."""
import math,sys,bpy,os
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
stage='s6' if os.environ.get('ASTRA_STAGE')=='6' else 's5'
label=sys.argv[-1]
glb=P/('work/before_install/mm7_m372.glb' if label=='old' else 'review/viewer/m372_aa_lod0.glb')
clip='Standing'
frame=0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in bpy.data.objects:
    if o.type == 'MESH':
        low = o.name.lower()
        o.hide_render = any(k in low for k in ('lod1', 'lod2', 'lod3', 'shadow'))
act = next(a for a in bpy.data.actions if a.name == clip or a.name.split('|')[-1] == clip)
arm.animation_data.action = act
scene = bpy.context.scene
scene.frame_set(int(frame))
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
scene.render.resolution_x = 800
scene.render.resolution_y = 900
world = bpy.data.worlds.new('w')
world.color = (0.4, 0.42, 0.46)
scene.world = world
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), 0, math.radians(-60))
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.lens = 50
scene.collection.objects.link(cam)
scene.camera = cam
# She faces -Y in the export; her right side is -X.
target = Vector((0, 0, 1.05))
for side,sign in [('R',-1),('L',1)]:
    cam.location=Vector((sign*1.9,-.6,1.5))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(P/f'work/{stage}/{label}_{side}.png')
    bpy.ops.render.render(write_still=True)
