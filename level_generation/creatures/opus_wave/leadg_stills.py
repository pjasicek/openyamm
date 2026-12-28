"""leadg_stills.py: lead G's large still pictures of one candidate GLB, straight from the file.
blender -b --factory-startup -P leadg_stills.py -- <body.glb> <out dir> <clip>:<frame at 30 Hz> <shots> [held.glb=node ...]
shots: comma list of name=az:el (whole figure) or name=az:el:bone:metres (close-up of that height around the bone).
Writes <out>/<name>.png, 1100 px high. MODE=grey ignores colours and textures, SIZE=<px> changes the height, LOD=1..3 shows that level."""
import bpy, math, os, sys
from pathlib import Path
from mathutils import Matrix, Vector
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
glb, out, moment, shots = args[:4]
out = Path(out)
out.mkdir(parents=True, exist_ok=True)
clip, frame = moment.split(':')
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = 30
LOD = os.environ.get('LOD', '0')


def shown(o):
    name = o.name.upper()
    if o.type != 'MESH' or name.startswith('ICOSPHERE') or 'SHADOW' in name:
        return False
    level = next((k for k in '123' if 'LOD' + k in name), '0')
    return level == LOD


bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in S.objects if o.type == 'ARMATURE')
body = [o for o in S.objects if shown(o)]
for spec in args[4:]:
    path, node = spec.split('=')
    old = set(S.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in S.objects if o not in old]
    for o in new:
        if o.parent is None:
            hold = bpy.data.objects.new('hold', None)
            S.collection.objects.link(hold)
            c = hold.constraints.new('COPY_TRANSFORMS')
            c.target, c.subtarget = arm, node
            turn = bpy.data.objects.new('turn', None)
            S.collection.objects.link(turn)
            turn.parent = hold
            turn.matrix_local = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
            m = o.matrix_world.copy()
            o.parent = turn
            o.matrix_local = m
    body += [o for o in new if shown(o)]
for o in S.objects:
    if o.type == 'MESH' and o not in body:
        o.hide_render = True
arm.animation_data_create()
for track in arm.animation_data.nla_tracks:
    track.mute = True
action = next((a for a in bpy.data.actions if a.name.split('_' + arm.name)[0] == clip), None)
if action:
    arm.animation_data.action = action
    if getattr(action, 'slots', None):
        arm.animation_data.action_slot = action.slots[0]
S.frame_set(int(float(frame) + (action.frame_range[0] if action else 0)))
print('MESHES', [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in body], 'clip', action and action.name)
dg = bpy.context.evaluated_depsgraph_get()
points = []
for o in body:
    e = o.evaluated_get(dg)
    mesh = e.to_mesh()
    v = np.empty(len(mesh.vertices) * 3, 'f4')
    mesh.vertices.foreach_get('co', v)
    M = np.array(e.matrix_world)
    points.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    e.to_mesh_clear()
points = np.concatenate(points)
print('BOX', points.min(0).round(3), points.max(0).round(3))
S.render.engine = 'BLENDER_WORKBENCH'
sh = S.display.shading
sh.light = 'STUDIO'
sh.color_type = 'SINGLE' if os.environ.get('MODE') == 'grey' else 'TEXTURE'
sh.single_color = (.62, .62, .60)
sh.show_cavity = True
sh.show_shadows = False  # shadow volumes of open meshes draw false stripes
sh.show_backface_culling = True
S.display.render_aa = '16'
world = bpy.data.worlds.new('w')
S.world = world
world.color = (.32, .36, .42)
S.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
S.collection.objects.link(cam)
S.camera = cam
cam.data.type = 'ORTHO'
H = int(os.environ.get('SIZE', 1100))
S.render.image_settings.file_format = 'PNG'
for shot in shots.split(','):
    name, spec = shot.split('=')
    part = spec.split(':')
    az, el = math.radians(float(part[0])), math.radians(float(part[1]))
    away = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    rot = away.to_track_quat('Z', 'Y').to_matrix()
    if len(part) > 2:
        bone = arm.evaluated_get(dg).pose.bones[':'.join(part[2:-1])]
        centre = arm.matrix_world @ ((bone.head + bone.tail) / 2)
        high = wide = float(part[-1])
    else:
        local = points @ np.array(rot)
        low, top = local.min(0), local.max(0)
        centre = rot @ Vector(((low[0] + top[0]) / 2, (low[1] + top[1]) / 2, (low[2] + top[2]) / 2))
        high, wide = (top[1] - low[1]) * 1.06, (top[0] - low[0]) * 1.06
    S.render.resolution_y, S.render.resolution_x = H, max(300, int(H * wide / high))
    cam.data.ortho_scale = max(high, wide)
    cam.matrix_world = Matrix.Translation(centre + away * 20) @ rot.to_4x4()
    cam.data.clip_end = 60
    S.render.filepath = str(out / f'{name}.png')
    bpy.ops.render.render(write_still=True)
print('DONE', len(shots.split(',')))
