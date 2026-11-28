#!/usr/bin/env python3
"""Film sheet of the Sin-Harvester body clips.

    python3 hv_film.py <glb> <out.png>        (plans the samples, renders through Blender in a hive slot, composes)
    blender -b --python hv_film.py -- render <glb> <plan.json> <out_dir>   (the Blender part)

Each clip: five samples from the front three-quarter at party eye height and one side view (EEVEE, the body's own
paint); the blades are stand-in segments along Socket_Blade_* +Y (0.9 lower-forearm lengths)."""
import json
import os
import subprocess
import sys

SAMPLES = {'HV_Standing': [0.0, 0.07, 0.13], 'HV_Walking': None, 'HV_Attack': [0.0, 0.2, 0.3, 0.34, 0.5, 0.7],
           'HV_Cast': None, 'HV_Hit': None, 'HV_Death': None, 'HV_Dead': [0.0], 'HV_Fidget': None}
SIDE = {'HV_Attack': 0.34, 'HV_Cast': 0.5, 'HV_Walking': 0.5, 'HV_Death': 4.5}


def blender_render(glb, plan_path, out):
    import bpy
    from mathutils import Vector
    plan = json.load(open(plan_path))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 300, 360
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.5, 0.52, 0.56, 1)
    bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 3.5
    sun.rotation_euler = (0.85, 0, -0.5)
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
    gm = bpy.data.materials.new('g')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.22, 0.2, 0.19, 1)
    bpy.context.object.data.materials.append(gm)
    bm = bpy.data.materials.new('blade')
    bm.use_nodes = True
    bsdf = bm.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.1, 0.9, 1.0, 1)
    bsdf.inputs['Emission Color'].default_value = (0.1, 0.9, 1.0, 1)
    bsdf.inputs['Emission Strength'].default_value = 2.0
    cams = {'tq': (Vector((2.3, -3.1, 1.3)), Vector((0, -0.25, 0.88))),
            'side': (Vector((3.9, -0.25, 1.2)), Vector((0, -0.25, 0.88)))}
    cam_objs = {}
    for c, (p, t) in cams.items():
        cam = bpy.data.objects.new('cam_' + c, bpy.data.cameras.new('cam_' + c))
        sc.collection.objects.link(cam)
        cam.location = p
        cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = 62
        cam_objs[c] = cam
    blades = []
    for item in plan:
        act = next(x for x in bpy.data.actions if x.name.split('|')[-1] == item['clip'] or x.name == item['clip'])
        arm.animation_data.action = act
        if hasattr(act, 'slots') and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
        f0 = act.frame_range[0]
        f = f0 + item['t'] * 24
        sc.frame_set(int(f), subframe=f - int(f))
        for o in blades:
            bpy.data.objects.remove(o, do_unlink=True)
        blades = []
        for a, b in item['blades']:
            a = Vector(a)
            b = Vector(b)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=(b - a).length, location=(a + b) / 2)
            o = bpy.context.object
            o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
            o.data.materials.append(bm)
            blades.append(o)
        sc.camera = cam_objs[item['cam']]
        sc.render.filepath = os.path.join(out, item['file'])
        bpy.ops.render.render(write_still=True)
    print('RENDERED', len(plan))


def plan_and_compose(glb, out_png):
    import numpy as np
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from hv_glb import glb_pose
    g = glb_pose.Glb(glb)
    m = glb_pose.Model(g)
    names = [n.get('name', '') for n in g.json['nodes']]
    idx = {n: i for i, n in enumerate(names)}
    W0 = m.world({})
    fore = np.linalg.norm(W0[idx['B_L_Arm2_Hand']][:3, 3] - W0[idx['B_L_Arm2_Forearm']][:3, 3])
    work = os.path.join(os.path.dirname(os.path.abspath(out_png)), 'harvester_film_frames')
    os.makedirs(work, exist_ok=True)
    plan, rows = [], []
    for clip, ts in SAMPLES.items():
        length = m.clip_times(clip)[-1]
        ts = ts or list(np.linspace(0, length, 5))
        ts = ts[:5]
        row = [(t, 'tq') for t in ts] + [(SIDE.get(clip, ts[len(ts) // 2]), 'side')]
        cells = []
        for t, cam in row:
            W = m.world(m.sample(clip, t))
            bl = []
            for s in 'LR':
                S = W[idx[f'Socket_Blade_{s}']]
                y = S[:3, 1] / np.linalg.norm(S[:3, 1])
                a, b = S[:3, 3], S[:3, 3] + y * 0.9 * fore
                conv = lambda p: [float(p[0]), float(-p[2]), float(p[1])]
                bl.append([conv(a), conv(b)])
            name = f'{clip}_{cam}_{t:.3f}.png'
            plan.append({'clip': clip, 't': float(t), 'cam': cam, 'file': name, 'blades': bl})
            cells.append((name, f'{clip} {cam} {t:.2f}s'))
        rows.append(cells)
    plan_path = os.path.join(work, 'plan.json')
    json.dump(plan, open(plan_path, 'w'))
    repo = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
    cmd = [os.path.join(repo, 'level_generation/projects/hesper_hive/tools/slot.sh'), '16', '/snap/bin/blender', '-b',
           '--factory-startup', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', 'render',
           os.path.abspath(glb), plan_path, work]
    with open(os.path.join(work, 'blender.log'), 'w') as log:
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)
    cw, ch = 300, 360
    sheet = Image.new('RGB', (cw * 6, ch * len(rows)), (25, 25, 28))
    dr = ImageDraw.Draw(sheet)
    for r, cells in enumerate(rows):
        for c, (name, label) in enumerate(cells):
            im = Image.open(os.path.join(work, name)).convert('RGB')
            sheet.paste(im, (c * cw, r * ch))
            dr.text((c * cw + 5, r * ch + 5), label, fill=(255, 255, 255))
    sheet.save(out_png)
    print(out_png)


if __name__ == '__main__':
    if '--' in sys.argv:
        args = sys.argv[sys.argv.index('--') + 1:]
        blender_render(args[1], args[2], args[3])
    else:
        plan_and_compose(sys.argv[1], sys.argv[2])
