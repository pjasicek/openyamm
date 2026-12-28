"""stills.py: lit pictures of the painted candidate straight from the two GLB files (Cycles, sun and sky, normal maps on).
blender -b -P stills.py -- <spec.json> <out dir>      spec: [{name, clip, frame, az, el, on: bone | [x,y,z], off: [x,y,z], width: metres (parallel) | dist: metres (60 degree upright field, like the game), size: [w,h], tier: 0..2, light: day|flat}]
az 0 = from the front, 90 = his left side seen, 180 = from behind. Figure in metres, Z up."""
import bpy, json, math, os, sys
from pathlib import Path
from mathutils import Matrix, Vector
spec, out = sys.argv[sys.argv.index('--') + 1:][:2]; out = Path(out); out.mkdir(parents=True, exist_ok=True); P = Path(__file__).resolve().parents[2]; E = Path(os.environ.get('STILLS_FROM', P / 'export/t'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30
def take(f): old = set(S.objects); bpy.ops.import_scene.gltf(filepath=str(f)); return [o for o in S.objects if o not in old]
body = take(E / 'mm8_m440.glb'); arm = next(o for o in body if o.type == 'ARMATURE'); club = take(E / 'mm8_m440_club.glb')
for o in body + club:
    if o.type == 'MESH' and (o.name.upper().startswith('ICOSPHERE') or 'SHADOW' in o.name.upper() or 'LOD' in o.name.upper().replace('LOD0', '')): o.hide_render = True
for o in club:
    if o.parent is None:
        hold = bpy.data.objects.new('hold', None); S.collection.objects.link(hold); c = hold.constraints.new('COPY_TRANSFORMS'); c.target, c.subtarget = arm, 'Club'
        turn = bpy.data.objects.new('turn', None); S.collection.objects.link(turn); turn.parent = hold; turn.matrix_local = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); m = o.matrix_world.copy(); o.parent = turn; o.matrix_local = m
arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.render.threads_mode = 'FIXED'; S.render.threads = 6; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND')
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun); sun.data.angle = .05
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start = .02; cam.data.clip_end = 90
for d in json.loads(Path(spec).read_text()):
    act = next(a for a in bpy.data.actions if a.name.split('_' + arm.name)[0] == d.get('clip', 'Standing')); arm.animation_data.action = act
    if getattr(act, 'slots', None): arm.animation_data.action_slot = act.slots[0]
    S.frame_set(int(d.get('frame', 0) + act.frame_range[0])); dg = bpy.context.evaluated_depsgraph_get(); on = d.get('on', [0, 0, 1.0])
    if isinstance(on, str): b = arm.evaluated_get(dg).pose.bones[on]; c = arm.matrix_world @ b.head
    else: c = Vector(on)
    c = c + Vector(d.get('off', [0, 0, 0])); az, el = math.radians(d.get('az', 0)), math.radians(d.get('el', 0)); away = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); rot = away.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    w, h = d.get('size', [800, 1000]); S.render.resolution_x, S.render.resolution_y = w, h
    if 'dist' in d: cam.data.type = 'PERSP'; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(d.get('fov', 60)); far = d['dist']
    else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = d['width'] * max(1, h / w); far = 12
    cam.matrix_world = Matrix.Translation(c + away * far) @ rot; flat = d.get('light') == 'flat'
    sa = az + math.radians(d.get('sun', -40)); s = Vector((math.sin(sa) * .75, -math.cos(sa) * .75, .8)); sun.matrix_world = s.to_track_quat('Z', 'Y').to_matrix().to_4x4(); sun.data.energy = 1. if flat else 3.2; sun.data.color = (1, .95, .86); bg.inputs[0].default_value = (.62, .70, .82, 1); bg.inputs[1].default_value = 1. if flat else .75
    S.render.filepath = str(out / (d['name'] + '.png')); bpy.ops.render.render(write_still=True); print('STILL', d['name'], flush=True)
