"""Pictures of painted GLBs in a given clip and moment, one light for all models (Eevee, metal and gloss as in the file): blender -b -P close.py -- <jobs.json>
jobs: [{"glb", "attach": [[glb, node], ...], "clip", "t", "override": {"image name part": png}, "shots": [[out.png, [x, y, z] or node name, azimuth (0 = front, 90 = his left), elevation, metres in the picture, camera distance (0 = parallel), px], ...]}]
"times": [...] instead of "t" makes a film, "#" in the picture name is the number. Coordinates: metres, z up, he looks along -y."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
for J in json.load(open(sys.argv[sys.argv.index('--') + 1])):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=J['glb']); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(k in o.name + o.data.name for k in ('LOD', 'Shadow')): o.hide_render = True
    acts = {a.name.split('_' + arm.name)[0]: a for a in bpy.data.actions}; a = acts.get(J['clip']) or next(x for n, x in acts.items() if n.startswith(J['clip'])); arm.animation_data_create(); [setattr(t, 'mute', True) for t in arm.animation_data.nla_tracks]; arm.animation_data.action = a
    if hasattr(arm.animation_data, 'action_slot') and a.slots: arm.animation_data.action_slot = a.slots[0]
    fps = sc.render.fps; held = []
    def go(t):
        fr = t * fps; sc.frame_set(int(fr), subframe=fr % 1); bpy.context.view_layer.update()
        for o, pb, m in held: o.matrix_world = arm.matrix_world @ pb.matrix @ m
    go(J.get('t', 0))
    for g, node in J.get('attach', []):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g)
        for o in set(bpy.data.objects) - old:
            if o.type == 'MESH' and any(k in o.name + o.data.name for k in ('LOD', 'Shadow')): o.hide_render = True
            if o.parent is None and o.type == 'MESH':
                pb = arm.pose.bones.get(node); w = o.matrix_world.copy(); rest = arm.data.bones[node].matrix_local
                fix = Matrix(J.get('bone_fix', [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])); held.append((o, pb, rest.inverted() @ Matrix.Translation(rest.translation) @ w))
    go(J.get('t', 0))
    for m in bpy.data.materials:
        m.node_tree and [setattr(n, 'image', bpy.data.images.load(p, check_existing=True)) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image for k, p in J.get('override', {}).items() if k in n.image.name]
    for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: sc.render.engine = e; break
        except TypeError: pass
    sc.view_settings.view_transform = 'Standard'; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .45, .50, 1); bg.inputs[1].default_value = .75
    sc.render.film_transparent = J.get('alpha', False)      # for the look into openings: anything see-through takes the colour laid behind
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
    for (e, rot) in ((2.7, (48, 0, -32)), (.9, (62, 0, 140))): s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = e; s.data.angle = .06; s.rotation_euler = [math.radians(x) for x in rot]; sc.collection.objects.link(s)
    for out, at, az, el, size, dist, px, t in [(o_.replace('#', f'{n:03d}'), *q, t) for n, t in enumerate(J.get('times', [J.get('t', 0)])) for o_, *q in J['shots']]:
        'times' in J and go(t)
        c = arm.matrix_world @ arm.pose.bones[at].matrix.translation if isinstance(at, str) else Vector(at); z, y = math.radians(az), math.radians(el); d = Vector((math.sin(z) * math.cos(y), -math.cos(z) * math.cos(y), math.sin(y)))
        if dist: cam.data.type = 'PERSP'; cam.data.angle = 2 * math.atan(size / 2 / dist)
        else: cam.data.type = 'ORTHO'; cam.data.ortho_scale = size
        cam.location = c + d * (dist or 6); cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.render.resolution_x = sc.render.resolution_y = px; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    print('CLOSE', J['glb'].split('/')[-1], len(J['shots']))
