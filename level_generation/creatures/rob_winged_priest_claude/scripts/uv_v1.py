"""Variant UVs (TEXTURE_QUALITY_PASS.md section 0) on the bald body, plus the back socket bone.
Adds bone Socket_Back (parent Spine) on the upper back surface between the shoulder blades (the crescent attachment's
node), then uv_atlas.unwrap() with the defaults (PartUV, seam pass, sparrow), head x2.2 (no separate head set: no head
turnaround masters for this V family), hands x1.3; saves the blend, the report and the neutral static upload GLB.
Args: <in blend> <out blend> <upload glb> <report json> [key=value unwrap options]"""
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas

argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UPLOAD, REPORT = argv[:4]
options = {}
for k, v in (a.split('=', 1) for a in argv[4:]):
    try:
        options[k] = int(v)
    except ValueError:
        try:
            options[k] = float(v)
        except ValueError:
            options[k] = v
bpy.ops.wm.open_mainfile(filepath=IN)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()

# back socket: the back surface point behind the Spine bone at shoulder-blade height
co = np.array([tuple(mesh.matrix_world @ v.co) for v in mesh.data.vertices])
Z = 1.255
band = co[(np.abs(co[:, 2] - Z) < 0.015) & (np.abs(co[:, 0] - 0.012) < 0.03)]
back_y = float(band[:, 1].max())
print('BACK SURFACE y', back_y, 'samples', len(band))
if 'Socket_Back' not in rig.data.bones:
    bpy.context.view_layer.objects.active = rig
    for o in bpy.data.objects:
        o.select_set(o == rig)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = rig.data.edit_bones
    sb = eb.new('Socket_Back')
    inv = rig.matrix_world.inverted()
    sb.head = inv @ Vector((0.012, back_y, Z))
    sb.tail = inv @ Vector((0.012, back_y, Z + 0.10))
    sb.roll = 0.0
    sb.parent = eb['Spine']
    sb.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
socket = rig.data.bones['Socket_Back']
print('SOCKET', list(rig.matrix_world @ socket.head_local), list(rig.matrix_world @ socket.tail_local))

for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
report = uv_atlas.unwrap(mesh, head_groups=('Head', 'headfront'), head_factor=2.2,
                         group_factors={'LeftHand': 1.3, 'RightHand': 1.3}, **options)
report['socket_back'] = {'head': list(rig.matrix_world @ socket.head_local), 'parent': 'Spine'}
print('UV_ATLAS', json.dumps({k: v for k, v in report.items() if k not in ('seam_log',)})[:3000])
json.dump(report, open(REPORT, 'w'), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
os.makedirs(os.path.dirname(UPLOAD), exist_ok=True)
dup = mesh.copy(); dup.data = mesh.data.copy(); dup.modifiers.clear(); dup.parent = None
dup.matrix_world = mesh.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for o in bpy.data.objects:
    o.select_set(o == dup)
bpy.context.view_layer.objects.active = dup
bpy.ops.export_scene.gltf(filepath=UPLOAD, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
print('UV done; upload', UPLOAD, len(mesh.data.polygons))
