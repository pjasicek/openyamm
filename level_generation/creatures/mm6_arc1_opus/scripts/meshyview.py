"""meshyview.py <glb> <out.png> [res=600] [az=..]: a static GLB (Meshy head) painted and in clay, whole bounding box in view."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=') for x in a[2:]); S = int(o.get('res', 600)); az = [float(x) for x in o.get('az', '0,40,90,-90,180').split(',')]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=str(P / a[0])); ms = [x for x in bpy.data.objects if x.type == 'MESH']; V = np.concatenate([np.array([x.matrix_world @ v.co for v in x.data.vertices]) for x in ms]); lo, hi = V.min(0), V.max(0); print('BOX', lo.round(3), hi.round(3), 'tris', sum(len(x.data.polygons) for x in ms), [len(x.material_slots) for x in ms])
at = Vector((lo + hi) / 2); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .6, .7, 1); bg.inputs[1].default_value = .55; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.resolution_percentage = 100
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = float((hi - lo).max()) * 1.03; rows = []
for clay in (0, 1):
    for x in ms:
        for p in x.data.polygons: p.use_smooth = True
        for s in x.material_slots:
            b = next(n for n in s.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); nt = s.material.node_tree; [nt.links.remove(l) for l in list(nt.links) if l.to_node == b and (clay or l.to_socket.name != 'Base Color')]; b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .7
            if clay: b.inputs['Base Color'].default_value = (.42, .40, .38, 1)
    r = []
    for z in az:
        z = math.radians(z); d = Vector((math.sin(z), -math.cos(z), 0)); cam.location = at + d * 9; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(P / 'work/tmp/mv_t.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); x = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(x); r.append(x.reshape(S, S, 4)); bpy.data.images.remove(im)
    rows.append(np.concatenate(r, 1))
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = str(P / a[1]); im.file_format = 'PNG'; im.save()
