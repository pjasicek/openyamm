"""Textured review renders of one GLB (before or after a reduction) in every requested skin, pose and view.
Workbench, texture colour, studio light; the skin is the baked engine colour (work/tex_<material>_<skin>.png from
skin_textures.py) put on the node's primitive materials; other nodes (the toad's tongue) keep their own texture.
blender -b -P render_pair.py -- <glb> <node> <out_prefix> <skins,...> <shots>
shots: name=clip@time:dir x,y,z:dist:target(x,y,z|auto):lens ;; ...   (dir in Blender coords; target auto = posed bounds centre)"""
import os, sys
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, node, out, skins, shots = a[0], a[1], a[2], a[3].split(','), a[4]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
sc = bpy.context.scene
obj = bpy.data.objects[node]
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_cavity = False; sh.show_backface_culling = False
sc.render.resolution_x = sc.render.resolution_y = 640
sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
fps = sc.render.fps / sc.render.fps_base
mats = {m.name: m for m in obj.data.materials}
images = {}
for skin in skins:
    for mname, m in mats.items():
        path = os.path.join(HERE, 'work', f'tex_{mname}_{skin}.png')
        if os.path.exists(path) and m.use_nodes:
            tex = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.outputs['Color'].links
                        and any(l.to_socket.name == 'Base Color' for l in n.outputs['Color'].links)), None)
            if tex is not None:
                images.setdefault((mname, skin), (tex, bpy.data.images.load(path)))
for skin in skins:
    for (mname, s), (tex, im) in images.items():
        if s == skin:
            tex.image = im
    for shot in shots.split(';;'):
        name, rest = shot.split('=')
        pose, d, dist, tgt, lens = rest.split(':')
        clip, t = pose.split('@')
        act = next((x for x in bpy.data.actions if x.name.split('_')[0] == clip or x.name == clip), None)
        if rig.animation_data is None:
            rig.animation_data_create()
        rig.animation_data.action = act
        sc.frame_set(int(round(float(t) * fps)))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg)
        pts = [ev.matrix_world @ v.co for v in ev.to_mesh().vertices]; ev.to_mesh_clear()
        lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
        target = (lo + hi) / 2 if tgt == 'auto' else Vector([float(x) for x in tgt.split(',')])
        dv = Vector([float(x) for x in d.split(',')]).normalized()
        cam.location = target + dv * float(dist); cam.data.lens = float(lens)
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.abspath(f'{out}_{skin}_{name}.png'); bpy.ops.render.render(write_still=True)
print('ACTIONS', [x.name for x in bpy.data.actions])
