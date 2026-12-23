"""One LOD of the final GLB as it is (own textures, front faces only), rest pose: lodview.py <glb> <out.png> <node> spec ... ; spec = azimuth:elevation:x,y,z:size"""
import bpy, sys, math
from mathutils import Vector
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != a[2]: bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type == 'ARMATURE': o.data.pose_position = 'REST'
for s in bpy.data.objects[a[2]].material_slots:
    t = s.material.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.transparent_max_bounces = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .45, .65, 1); sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.5; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = 600; sc.render.image_settings.file_format = 'PNG'; row = []
for q in a[3:]:
    az, el, at, size = q.split(':'); e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = Vector([float(x) for x in at.split(',')]) + d * 5; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); sun.rotation_euler = (d + Vector((0, 0, .6))).to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = a[1] + '.tmp.png'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(sc.render.filepath, check_existing=False); row.append(np.array(i.pixels[:]).reshape(600, 600, 4)); bpy.data.images.remove(i)
A = np.concatenate(row, 1); im = bpy.data.images.new('o', A.shape[1], 600); im.pixels.foreach_set(A.astype('f4').ravel()); im.filepath_raw = a[1]; im.file_format = 'PNG'; im.save()
