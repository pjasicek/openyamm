"""pose_cmp.py <out.png> <clip:frame:native sprite,...> [az list]: one frame of the clay GLB with sword and arrows beside the native bitmap at equal height, plus the outline of the sprite laid over it. Blender, workbench."""
import bpy, math, sys, os
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; U = .00955; S7 = 7
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; E = P / 'work/export'; bpy.ops.import_scene.gltf(filepath=str(E / 'mm7_m398.glb')); arm = next(o for o in S.objects if o.type == 'ARMATURE')
for o in S.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
def hold(f, b):
    old = set(S.objects); bpy.ops.import_scene.gltf(filepath=str(E / f)); new = [o for o in S.objects if o not in old]; e = bpy.data.objects.new('h', None); S.collection.objects.link(e); c = e.constraints.new('COPY_TRANSFORMS'); c.target = arm; c.subtarget = b; r = bpy.data.objects.new('t', None); S.collection.objects.link(r); r.parent = e; r.matrix_local = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    for o in new:
        if o.parent is None: m = o.matrix_world.copy(); o.parent = r; o.matrix_local = m
for f, b in (('mm7_m398_sword_opus.glb', 'Sword'), ('mm7_m398_arrows_opus.glb', 'Arrows'), ('mm7_m398_arrows_flank_opus.glb', 'ArrowsFlank')): hold(f, b)
S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; S.display.render_aa = '8'; w = bpy.data.worlds.new('w'); S.world = w; w.color = (.35, .35, .35); S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'
for m in bpy.data.materials:
    n = next((x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == 'BSDF_PRINCIPLED'), None)
    if n: m.diffuse_color = n.inputs[0].default_value[:]
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; arm.animation_data_create(); acts = {x.name.split('_' + arm.name)[0]: x for x in bpy.data.actions}
for t in arm.animation_data.nla_tracks: t.mute = True
FR = P / 'review/inputs'; rows = []
def native(n):
    from glob import glob
    f = [x for x in glob(str(P / 'work/native' / (n + '.png')))]; im = bpy.data.images.load(f[0]); w_, h_ = im.size; b = np.empty(w_ * h_ * 4, 'f4'); im.pixels.foreach_get(b); bpy.data.images.remove(im); return b.reshape(h_, w_, 4)
HP, WP = 200, 170; H, W = HP * S7, WP * S7
for spec in A[1].split(','):
    clip, fr, nat, az, cx = spec.split(':'); act = acts[clip]; arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    S.frame_set(int(fr)); a = math.radians(float(az)); q = Vector((math.sin(a), -math.cos(a), 0)); cam.rotation_euler = q.to_track_quat('Z', 'Y').to_euler(); S.render.resolution_x, S.render.resolution_y = W, H; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = HP * U; cam.location = q * 6 + Vector((0, 0, (HP / 2 - 6) * U)); S.render.filepath = str(P / f'work/tmp/pc{os.getpid()}.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); b = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(b); bpy.data.images.remove(im); b = b.reshape(H, W, 4)
    n = native(nat); al = n[..., 3] > .5; big = np.zeros((HP, WP, 4), 'f4'); y0 = 6; x0 = int(round(WP / 2 - float(cx))); yy, xx = np.nonzero(al); k = (xx + x0 >= 0) & (xx + x0 < WP) & (yy + y0 < HP); yy, xx = yy[k], xx[k]; big[yy + y0, xx + x0] = n[yy, xx]; big = big.repeat(S7, 0).repeat(S7, 1); bg = np.full((H, W, 4), .42, 'f4'); bg[..., 3] = 1
    comp = lambda i: np.where(i[..., 3:] > 0, i * i[..., 3:] + bg * (1 - i[..., 3:]), bg); m = comp(b); s = comp(big); al = big[..., 3] > .5; ed = np.zeros_like(al); 
    for d in range(1, 3):
        for ax in (0, 1): ed |= al != np.roll(al, d, ax)
    o = m.copy(); o[ed] = [1, .85, .1, 1]; am = b[..., 3] > .5; print(nat, 'overlap', round((am & al).sum() / (am | al).sum(), 3), 'model height px', round((np.nonzero(am.any(1))[0].max() / S7 - 6), 1), 'sprite', yy.max()); rows.append(np.concatenate([s, m, o], 1))
os.remove(P / f'work/tmp/pc{os.getpid()}.png'); c = int(A[2]) if len(A) > 2 else 2; rows += [np.full_like(rows[0], .2)] * (-len(rows) % c); g = np.concatenate([np.concatenate(rows[i:i + c], 1) for i in range(0, len(rows), c)][::-1], 0); g = g[::2, ::2]; g[..., 3] = 1; im = bpy.data.images.new('s', g.shape[1], g.shape[0]); im.pixels.foreach_set(np.ascontiguousarray(g, 'f4').ravel()); im.filepath_raw = str(P / out); im.file_format = 'PNG'; im.save(); print('PICTURE', P / out)
