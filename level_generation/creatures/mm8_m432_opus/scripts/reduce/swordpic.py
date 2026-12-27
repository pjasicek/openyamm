"""swordpic.py -- <out.png> <glb> ... (Blender): the sword's four levels, rows: guard oblique, guard from the point, pommel, blade tip, whole; textured, front faces only."""
import bpy, sys, math; from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_backface_culling = True; sh.show_cavity = False; col = 0; root = []
import json, struct, tempfile, os
for f in a[1:]:
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    for l in range(4):
        d = json.loads(b[20:20 + n]); d['meshes'][0].pop('extras', 0); d['nodes'][0]['mesh'] = l; j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; t = tempfile.mktemp('.glb'); open(t, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 20 + len(j) + len(r), len(j), 0x4E4F534A) + j + r); old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=t); os.unlink(t)
        for o in set(bpy.data.objects) - old: o.rotation_mode = 'XYZ'; o.location.x = col * 3.; root.append(o)
        col += 1
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; sc.render.resolution_x = sc.render.resolution_y = 300; sc.view_settings.view_transform = 'Standard'; import numpy as np; rows = []
for (c, d, s) in (((0, 0, .055), (.45, -1, -.45), .15), ((0, 0, .055), (.3, -.4, 1), .15), ((0, 0, -.21), (.5, -1, .35), .12), ((0, 0, 1.06), (.25, -1, .1), .26), ((0, 0, .45), (.0, -1, .0), 1.5)):
    r = []
    for k in range(col):
        D = Vector(d).normalized(); t = Vector((c[0] + 3. * k, c[1], c[2])); cam.location = t + D * 2; cam.rotation_euler = D.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = s; p = a[0] + '.t.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(p); q = np.array(i.pixels[:]).reshape(300, 300, 4); bpy.data.images.remove(i); r.append(q)
    rows.append(np.hstack(r))
A = np.vstack(rows[::-1]); i = bpy.data.images.new('o', A.shape[1], A.shape[0]); i.pixels = A.ravel(); i.filepath_raw = a[0]; i.file_format = 'PNG'; i.save(); os.unlink(p); print('SHEET', a[0], A.shape)
