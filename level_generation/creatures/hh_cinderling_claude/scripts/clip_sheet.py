"""Clay contact sheet: one row per action, N evenly spaced frames, one view. Args: -- <blend> <out.png> [view] [N] [actions,...]"""
import bpy, sys, os, math, subprocess, tempfile
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); out = os.path.abspath(a[1])
view = a[2] if len(a) > 2 else 'three_quarter'; N = int(a[3]) if len(a) > 3 else 6
sc = bpy.context.scene; rig = bpy.data.objects['Rig']
acts = a[4].split(',') if len(a) > 4 else [x.name for x in bpy.data.actions if x.use_fake_user]
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
sh.show_cavity = True; sh.background_type = 'VIEWPORT'; sh.background_color = (0.78, 0.78, 0.76)
sc.render.resolution_x = sc.render.resolution_y = 300
ang = {'front': 0, 'left': 90, 'three_quarter': 35, 'back': 180, 'right': -90}[view]
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 2.0
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); t = math.radians(ang)
cam.location = (math.sin(t) * 5, -math.cos(t) * 5 + 0.1, 0.8); cam.rotation_euler = (math.radians(90), 0, t); sc.camera = cam
# floor line
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0.2, 0)); fl = bpy.context.object
m = bpy.data.materials.new('fl'); m.diffuse_color = (0.45, 0.45, 0.5, 1); fl.data.materials.append(m)
tmp = tempfile.mkdtemp(); files = []
for an in acts:
    act = bpy.data.actions[an]; rig.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots): rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range; row = []
    for i in range(N):
        f = f0 + (f1 - f0) * i / max(N - 1, 1); sc.frame_set(int(f), subframe=f - int(f))
        p = os.path.join(tmp, f'{an}_{i}.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True); row.append(p)
    files.append((an, row, f1 - f0))
import json; json.dump([(an, r, float(l)) for an, r, l in files], open(os.path.join(tmp, 'm.json'), 'w'))
subprocess.run(['python3', '-c', '''
import json,sys
from PIL import Image, ImageDraw
rows=json.load(open(sys.argv[1])); W=300; s=Image.new("RGB",(W*len(rows[0][1]),W*len(rows)),"white"); d=ImageDraw.Draw(s)
for r,(an,fs,l) in enumerate(rows):
    for c,f in enumerate(fs): s.paste(Image.open(f).convert("RGB"),(c*W,r*W))
    d.text((4,r*W+4),"%s %.0ff"%(an,l),fill=(0,0,0))
s.save(sys.argv[2])''', os.path.join(tmp, 'm.json'), out], check=True)
print('SHEET', out)
