"""Clay contact sheet of clips: rows = clips, columns = evenly spaced frames, from a view (q|side|front|top).
Usage: blender -b --factory-startup --python clip_sheet.py -- <blend> <out.png> <view> <clip,clip,...> [cols]"""
import sys, os, bpy, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
blend, out, view, clips = a[0], a[1], a[2], a[3].split(',')
cols = int(a[4]) if len(a) > 4 else 6
bpy.ops.wm.open_mainfile(filepath=blend)
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.color_type = 'SINGLE'
sh.single_color = (0.78, 0.72, 0.64); sh.background_type = 'VIEWPORT'; sh.background_color = (0.3, 0.3, 0.32)
W, H = 300, 240
sc.render.resolution_x, sc.render.resolution_y = W, H
for o in bpy.data.objects:
    if o.type == 'MESH' and o != body: o.hide_render = True
# floor plane
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, -0.2, 0)); fl = bpy.context.active_object
m = bpy.data.materials.new('f'); fl.data.materials.append(m)
sh.color_type = 'OBJECT'; body.color = (0.78, 0.72, 0.64, 1); fl.color = (0.45, 0.5, 0.55, 1)
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 3.0
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
d = {'q': (-0.75, -0.75, 0.35), 'side': (1, 0, 0.05), 'front': (0, -1, 0.1), 'top': (0, 0, 1), 'back': (0.3, 1, 0.3)}[view]
ctr = Vector((0, -0.2, 0.6)); loc = ctr + Vector(d).normalized() * 6
cam.matrix_world = Matrix.Translation(loc) @ (ctr - loc).normalized().to_track_quat('-Z', 'Y').to_matrix().to_4x4()
import json
tdir = out + '_tiles'; os.makedirs(tdir, exist_ok=True)
rig.animation_data_create()
meta = []
for r, c in enumerate(clips):
    act = bpy.data.actions[c]; rig.animation_data.action = act
    if len(getattr(act, 'slots', [])): rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    for i in range(cols):
        f = int(round(f0 + (f1 - f0) * i / max(cols - 1, 1)))
        sc.frame_set(f); p = f'{tdir}/{r}_{i}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        meta.append([r, i, p, f'{c} {f}'])
json.dump({'W': W, 'H': H, 'rows': len(clips), 'cols': cols, 'tiles': meta, 'out': out}, open(tdir + '/meta.json', 'w'))
print('TILES', tdir)
