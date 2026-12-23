"""glbfilm.py <glb> <out.png> key=value ...: pictures of the exported file itself, textured, back faces culled as in the game. One row per clip and view, one column per frame.
clip=Attack,Run (name or name:first-last)  n=9  az=35,90 (or az:el, 35:20,90:0)  lod=0  tier=a|b|c  px=420  size=2.0 (metres)  c=0,-.05,.92 (centre)  follow=B_R_Hand"""
import bpy, json, math, struct, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; kw = dict(x.split('=') for x in a[2:]); n = int(kw.get('n', 9)); px = int(kw.get('px', 420)); size = float(kw.get('size', 2.)); c0 = Vector([float(x) for x in kw.get('c', '0,-.05,.92').split(',')]); lod = int(kw.get('lod', 0)); tag = Path(a[1]).stem; axe_ok = 'noaxe' not in kw
views = [tuple(float(x) for x in (v + ':4').split(':')[:2]) for v in kw.get('az', '35,90').split(',')]; clips = kw.get('clip', 'Attack').split(',')
raw = open(a[0], 'rb').read(); m = struct.unpack('<I', raw[12:16])[0]; d = json.loads(raw[20:20 + m]); rest = raw[20 + m:]; ROOT = next(x['name'] for x in d['nodes'] if 'mesh' in x); me = next(i for i, x in enumerate(d['meshes']) if x['name'] == ROOT + (f'_LOD{lod}' if lod else '')); nd = next(x for x in d['nodes'] if x.get('name') == ROOT and 'mesh' in x); nd['mesh'] = me; nd.pop('extensions', None); names = [v['name'] for v in d['extensions']['KHR_materials_variants']['variants']]; want = next(i for i, x in enumerate(names) if x.lower().endswith(kw.get('tier', 'a')))
for p in d['meshes'][me]['primitives']:
    for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
        if want in q['variants']: p['material'] = q['material']
j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); f = P / f'work/tmp/film_{tag}.glb'; f.write_bytes(raw[:8] + struct.pack('<I', 20 + len(j) + len(rest)) + struct.pack('<I', len(j)) + b'JSON' + j + rest)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=str(f)); f.unlink(); sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); rig.animation_data_create(); [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_specular_highlight = False; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .7; sc.render.resolution_x = sc.render.resolution_y = px; w = bpy.data.worlds.new('w'); w.color = (.25, .27, .3); sc.world = w
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; sc.collection.objects.link(cam); sc.camera = cam
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = o.name != ROOT
# the axe in his hand: the engine hangs it on node Sword without an offset
import_ = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm7/models/mm7_m190_axe.glb')) if axe_ok else None; new = [o for o in bpy.data.objects if o not in import_]; [setattr(o, 'hide_render', any(k in o.name for k in ('LOD', 'hadow'))) for o in new]; new = [(o, o.matrix_world.copy()) for o in new if o.type == 'MESH' and not o.hide_render]
from mathutils import Matrix, Quaternion
def rest(i):
    x = d['nodes'][i]; q = x.get('rotation', [0, 0, 0, 1]); m = Matrix.Translation(x.get('translation', [0, 0, 0])) @ Quaternion((q[3], *q[:3])).to_matrix().to_4x4(); p = next((k for k, y in enumerate(d['nodes']) if i in y.get('children', [])), None); return rest(p) @ m if p is not None else m
Y = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); N0 = Y @ rest(next(i for i, x in enumerate(d['nodes']) if x.get('name') == 'Sword')) @ Y.inverted(); B0 = rig.data.bones['Sword'].matrix_local.inverted()
def hold():
    for o, m in new: o.parent = None; o.matrix_world = rig.matrix_world @ rig.pose.bones['Sword'].matrix @ B0 @ N0 @ m
R = len(clips) * len(views); S = np.zeros((R * px, n * px, 4), 'f4'); r = 0
for cl in clips:
    name, _, rg = cl.partition(':'); act = next(x for x in bpy.data.actions if x.name.split('_')[0].split('.')[0] == name); rig.animation_data.action = act
    if hasattr(act, 'slots') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range; lo, hi = (f0 + float(x) for x in rg.split('-')) if rg else (f0, f1); fr = np.linspace(lo, hi, n)
    for az, el in views:
        for i, x in enumerate(fr):
            sc.frame_set(int(round(x))); bpy.context.view_layer.update(); hold(); c = c0 if 'follow' not in kw else rig.matrix_world @ rig.pose.bones[kw['follow']].head; z, e = math.radians(az), math.radians(el); v = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = c + v * 5; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); g = P / f'work/tmp/film_{tag}_{r}_{i}.png'; sc.render.filepath = str(g); bpy.ops.render.render(write_still=True)
            q = bpy.data.images.load(str(g)); q.colorspace_settings.name = 'Non-Color'; S[(R - 1 - r) * px:(R - r) * px, i * px:(i + 1) * px] = np.array(q.pixels[:], 'f4').reshape(px, px, 4); bpy.data.images.remove(q); g.unlink()
        r += 1
    print(name, 'frames', [int(round(x - f0)) for x in fr])
z = bpy.data.images.new('s', S.shape[1], S.shape[0]); z.colorspace_settings.name = 'Non-Color'; z.pixels = S.ravel(); z.filepath_raw = a[1]; z.file_format = 'PNG'; z.save(); print('SHOT', a[1])
