"""bobfilm.py <out.png> clip=Walk n=8 az=0,90 px=300 size=1.9 z=.95 files=old.glb,installed.glb,candidate.glb [follow=Head x=.5]: one row per view and file, textured, as in the game.
Yellow lines: mean height (front: and mean sideways place) of the head joint over the cycle; red dot: the joint now."""
import bpy, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; kw = dict(x.split('=') for x in a[1:]); n = int(kw.get('n', 8)); px = int(kw.get('px', 300)); size = float(kw.get('size', 1.9)); zc = float(kw.get('z', .95)); az = [float(x) for x in kw.get('az', '0,90').split(',')]; files = kw['files'].split(','); clip = kw.get('clip', 'Walk'); lo, hi = (float(x) for x in kw.get('span', '0,1').split(','))
S = np.zeros((len(az) * len(files) * px, n * px, 4), 'f4'); H = S.shape[0]
for fi, f in enumerate(files):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 60; bpy.ops.import_scene.gltf(filepath=f); sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]
    ms = [o for o in bpy.data.objects if o.type == 'MESH']; best = max((o for o in ms if any(m.type == 'ARMATURE' for m in o.modifiers)), key=lambda o: len(o.data.polygons))
    for o in ms: o.hide_render = o is not best
    act = next(x for x in bpy.data.actions if x.name.split('_')[0].split('.')[0] == clip); rig.animation_data.action = act
    if hasattr(act, 'slots') and act.slots: rig.animation_data.action_slot = act.slots[0]
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_specular_highlight = False; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .7; sc.render.resolution_x = sc.render.resolution_y = px; w = bpy.data.worlds.new('w'); w.color = (.25, .27, .3); sc.world = w
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; sc.collection.objects.link(cam); sc.camera = cam; hb = next(b for b in ('B_Head', 'Head') if b in rig.pose.bones); f0, f1 = act.frame_range
    def head(x): sc.frame_set(int(x), subframe=x - int(x)); return np.array(rig.matrix_world @ rig.pose.bones[hb].head)
    hm = np.mean([head(x) for x in np.linspace(f0, f1, 40, endpoint=False)], 0); print(Path(f).parts[-6:-5], best.name, len(best.data.polygons), 'frames', f0, f1, 'head mean', hm.round(3))
    for v, z in enumerate(math.radians(q) for q in az):
        rt = np.array([math.cos(z), math.sin(z), 0]); c = np.array([hm[0], hm[1], 0]) * (0 if size > 1.2 else 1); c[2] = zc if size > 1.2 else hm[2] + .05
        for i, x in enumerate(f0 + (f1 - f0) * np.linspace(lo, hi, n, endpoint=False)):
            h = head(x); d = Vector((math.sin(z) * math.cos(.05), -math.cos(z) * math.cos(.05), math.sin(.05))); cam.location = Vector(c) + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); g = P / f'work/tmp/bf_{Path(a[0]).stem}.png'; sc.render.filepath = str(g); bpy.ops.render.render(write_still=True)
            q = bpy.data.images.load(str(g)); q.colorspace_settings.name = 'Non-Color'; m = np.array(q.pixels[:], 'f4').reshape(px, px, 4); bpy.data.images.remove(q); g.unlink(); s = px / size; m[..., 3] = 1
            Y = int(px / 2 + (hm[2] - c[2]) * s); X = int(px / 2 + (hm - c) @ rt * s); m[Y, ::2] = (1, .9, .1, 1)
            if abs(z) < .1: m[::2, X] = (1, .9, .1, 1)
            y, k = int(px / 2 + (h[2] - c[2]) * s), int(px / 2 + (h - c) @ rt * s); m[y - 3:y + 4, k - 3:k + 4] = (1, .1, .1, 1); r = v * len(files) + fi; m[:2] = (.1, .1, .1, 1); S[H - (r + 1) * px:H - r * px, i * px:(i + 1) * px] = m
z = bpy.data.images.new('s', S.shape[1], S.shape[0]); z.colorspace_settings.name = 'Non-Color'; z.pixels = S.ravel(); z.filepath_raw = a[0]; z.file_format = 'PNG'; z.save(); print('SHOT', a[0])
