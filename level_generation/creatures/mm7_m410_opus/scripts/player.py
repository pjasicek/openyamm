"""What the player sees: perspective from his eye (1.65 m high, 2.0 m from the thief's feet) of the hit frame and two frames on each side, and small silhouettes with the weapon.
player.py <out.png> <blow frame> <silhouettes.png>. Reads work/rigged.blend, rig.npz, clips.npz."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; out, blow, sil = sys.argv[sys.argv.index('--') + 1:][:3]; blow = int(blow); g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); sc = bpy.context.scene; o = bpy.data.objects['M410']; o.vertex_groups.clear()
def pose(k, f): R, p = c[k + '|R'][f], c[k + '|p'][f]; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); v = np.einsum('vj,jab,vb->va', g['w'], A, g['v'], optimize=True) + g['w'] @ t; o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update()
bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object; m = bpy.data.materials.new('floor'); m.diffuse_color = (.10, .11, .10, 1); fl.data.materials.append(m)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(62); cam.data.clip_start = .02; tmp = str(P / 'work/tmp/player.png')
def shoot(w, h): sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)
def save(a, f): im = bpy.data.images.new('o', a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
cam.location = (0, -2.0, 1.65); cam.rotation_euler = (Vector((0, 0, 1.05)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); rows = []
for fs in ((8, 13, 15, 18, 20), range(blow - 2, blow + 3)): r = []; [(pose('Attack', f), r.append(shoot(500, 640))) for f in fs]; rows.append(np.concatenate(r, 1))
save(np.concatenate(rows[::-1]), out)
fl.hide_render = True; sh.light = 'FLAT'; sh.color_type = 'SINGLE'; sh.single_color = (0, 0, 0); sh.show_cavity = False; sh.background_color = (.6, .6, .6); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.1; cells = []
for h in (200, 96):
    for k, f, az in (('Standing', 0, 0), ('Standing', 0, -90), ('Walking', 8, 0), ('Attack', 18, 0), ('Attack', 18, -90), ('Attack', blow, 0), ('Attack', blow, -90), ('Attack', blow, -45)):
        pose(k, f); a = math.radians(az); d = Vector((math.sin(a), -math.cos(a), 0)); cam.location = Vector((0, -.3 if az else 0, .95)) + d * 6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); x = np.full((200, 200, 4), (.6, .6, .6, 1), 'f4'); x[:h, :h] = shoot(h, h); cells.append(x)
save(np.concatenate([np.concatenate(cells[8:], 1), np.concatenate(cells[:8], 1)]), sil); print('PLAYER', out, sil)
