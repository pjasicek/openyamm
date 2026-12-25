"""The exported GLB itself, only front faces drawn, as the game does: glbcull.py -- <glb> <out.png>. Two rows: whole figure and head, eight sides, in the rest pose of the file. Prints the share of faces whose stored normals point against their winding."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith('Icosphere') or 'hadow' in o.name): o.hide_render = True
    if o.type == 'MESH':
        me = o.data; n = np.array([c.vector[:] for c in me.corner_normals]); bad = sum(1 for p in me.polygons if (n[list(p.loop_indices)].mean(0) @ np.array(p.normal)) < -.2); print('CULL', o.name, 'faces', len(me.polygons), 'normals against the winding', bad)
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
if arm: arm.data.pose_position = 'REST'; arm.hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.show_backface_culling = True; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; at = next((m.color_attributes[0].name for m in bpy.data.meshes if m.color_attributes), None); sh.color_type = 'VERTEX' if at else 'MATERIAL'; sh.show_cavity = True
w = bpy.data.worlds.new('w'); w.color = (.75, .0, .6); sc.world = w; sh.background_type = 'WORLD'; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; R = 620; sc.render.resolution_x = sc.render.resolution_y = R; T = []
import os, tempfile; tmp = tempfile.mkdtemp()
for z, size, views in ((.70, 1.55, [(k * 45, 5) for k in range(8)]), (1.14, .50, [(0, 0), (45, 10), (90, 0), (135, 10), (180, 15), (225, 10), (270, 0), (30, -30)])):
    row = []
    for az, el in views:
        q, e = math.radians(az), math.radians(el); d = Vector((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))); cam.location = Vector((0, -.03, z)) + d * 4; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = size; f = os.path.join(tmp, 'v.png'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); x = np.empty(R * R * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); row.append(x.reshape(R, R, 4))
    T.append(np.concatenate(row, 1))
x = np.concatenate(T[::-1], 0); im = bpy.data.images.new('o', x.shape[1], x.shape[0]); im.pixels.foreach_set(x.ravel()); im.filepath_raw = a[1]; im.file_format = 'PNG'; im.save(); os.remove(os.path.join(tmp, 'v.png')); os.rmdir(tmp)
