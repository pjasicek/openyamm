"""lodshot.py <glb> <out.png> [pixels] [az ...]: LOD0-LOD3 of a GLB in the first frame of Standing, back faces culled like in the game (flat texture colours). Rows = angles, columns = LODs.
The LODs are meshes without a node, so a copy of the GLB is written per LOD whose body node uses that mesh."""
import bpy, json, math, struct, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; px = int(a[2]) if len(a) > 2 else 640; az = [float(x) for x in a[3:]] or [25., 155.]; W = round(px * .62); S = np.zeros((len(az) * px, 4 * W, 4), 'f4'); raw = open(a[0], 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); rest = raw[20 + n:]
for l in range(4):
    d = json.loads(json.dumps(doc)); m = next(i for i, x in enumerate(d['meshes']) if x['name'] == 'Lizardman' + (f'_LOD{l}' if l else '')); node = next(x for x in d['nodes'] if x.get('name') == 'Lizardman' and 'mesh' in x); node['mesh'] = m; node.pop('extensions', None); j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); f = P / f'work/tmp/lod_{Path(a[1]).stem}_{l}.glb'; f.write_bytes(raw[:8] + struct.pack('<I', 20 + len(j) + len(rest)) + struct.pack('<I', len(j)) + b'JSON' + j + rest)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(f)); f.unlink(); sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); act = next(x for x in bpy.data.actions if x.name.startswith('Standing')); rig.animation_data_create(); [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]; rig.animation_data.action = act
    if hasattr(act, 'slots') and act.slots: rig.animation_data.action_slot = act.slots[0]
    sc.frame_set(1); sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_specular_highlight = False; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .7; sc.render.resolution_x = W; sc.render.resolution_y = px
    w = bpy.data.worlds.new('w'); w.color = (.25, .27, .3); sc.world = w; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.0; sc.collection.objects.link(cam); sc.camera = cam
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o.name != 'Lizardman'
        if o.name == 'Lizardman': print('LOD', l, sum(len(p.vertices) - 2 for p in o.data.polygons))
    for i, z in enumerate(az):
        r = math.radians(z); v = Vector((math.sin(r), -math.cos(r), .1)).normalized(); cam.location = Vector((0, -.05, .92)) + v * 4; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); g = P / f'work/tmp/ls_{Path(a[1]).stem}_{l}{i}.png'; sc.render.filepath = str(g); bpy.ops.render.render(write_still=True); q = bpy.data.images.load(str(g)); q.colorspace_settings.name = 'Non-Color'; S[(len(az) - 1 - i) * px:(len(az) - i) * px, l * W:(l + 1) * W] = np.array(q.pixels[:], 'f4').reshape(px, W, 4)
z = bpy.data.images.new('s', S.shape[1], S.shape[0]); z.colorspace_settings.name = 'Non-Color'; z.pixels = S.ravel(); z.filepath_raw = a[1]; z.file_format = 'PNG'; z.save(); print('SHOT', a[1])
