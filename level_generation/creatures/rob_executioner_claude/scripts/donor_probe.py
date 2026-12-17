"""Donor probe: bind-pose joint positions of the MM9 GLB and, per clip, head height/forward travel and hand reach
(relative to the pelvis at frame 0) to judge which clip carries a head butt. Also renders clay strips of chosen
clips. Args: <donor glb> <out prefix> [clip,clip,...]"""
import bpy, sys, json
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
STRIP = a[2].split(',') if len(a) > 2 else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
acts = list(bpy.data.actions)
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
J = {b.name: [round(x, 3) for x in arm.matrix_world @ b.head_local] for b in arm.data.bones}
print('BIND ' + json.dumps(J))
mesh = [o for o in bpy.data.objects if o.type == 'MESH']
P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in mesh])
print('MESHBOX', P.min(0).round(3).tolist(), P.max(0).round(3).tolist())
fps = sc.render.fps
res = {}
arm.animation_data_create()
for act in acts:
    arm.animation_data.action = act
    f0, f1 = [int(x) for x in act.frame_range]
    rows = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        pw = lambda n: np.array(arm.matrix_world @ arm.pose.bones[n].head)
        HB = 'Bip01 Head' if 'Bip01 Head' in arm.pose.bones else 'Xhead'
        rows.append(np.concatenate([pw(HB), pw('Bip01 Pelvis'), pw('Bip01 R Hand'), pw('Bip01 L Hand')]))
    R = np.array(rows)
    hd = R[:, 0:3] - R[0, 3:6]
    res[act.name] = {'frames': f1 - f0 + 1, 'head_z_min': round(float(hd[:, 2].min()), 3), 'head_z0': round(float(hd[0, 2]), 3),
                     'head_y_range': [round(float(hd[:, 1].min()), 3), round(float(hd[:, 1].max()), 3)],
                     'rhand_y_range': [round(float((R[:, 6:9] - R[0, 3:6])[:, 1].min()), 3), round(float((R[:, 6:9] - R[0, 3:6])[:, 1].max()), 3)],
                     'rhand_z_max': round(float((R[:, 6:9] - R[0, 3:6])[:, 2].max()), 3)}
    print('CLIP', act.name, json.dumps(res[act.name]))
if STRIP:
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'
    sh.single_color = (.72, .72, .72)
    sc.render.resolution_x = 360; sc.render.resolution_y = 480
    sc.world = bpy.data.worlds.new('W'); sc.world.color = (0.25, 0.25, 0.28)
    cd = bpy.data.cameras.new('C'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam)
    sc.camera = cam
    c = (P.min(0) + P.max(0)) / 2; h = float(np.ptp(P[:, 2]))
    cd.ortho_scale = h * 1.4
    for name in STRIP:
        act = bpy.data.actions.get(name)
        if act is None: continue
        arm.animation_data.action = act
        f0, f1 = [int(x) for x in act.frame_range]
        for k, f in enumerate(np.linspace(f0, f1, 6).astype(int)):
            sc.frame_set(int(f))
            for vn, d in (('side', (1, 0, 0)), ('front', (0, -1, 0)), ('q34', (0.7, -0.7, 0.15))):
                d = Vector(d)
                cam.location = Vector(c) + d * 10; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
                sc.render.filepath = f'{OUT}_{name}_{vn}_{k}.png'; bpy.ops.render.render(write_still=True)
print('DONE')
