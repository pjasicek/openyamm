"""Crescent clearance trace over every clip (48 fps): the fan is rigid on Socket_Back, so each body vertex is taken
into the fan's rest frame (inverse of the fan's world matrix) and tested against the plate: through or behind its front
face, inside the outline. Reports per clip: body vertices through or behind it by dominant bone group (head, arms/hands, cloak,
other) with the worst depth, the fan's lowest point (floor: z = 0) and the frames where they happen.
Also writes a JSON report. Args: <blend (wings_build output)> <contour json> <wings info json> <out json> [fps]"""
import bpy, sys, json
import numpy as np
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
BLEND, CONTOUR, INFO, OUT = argv[:4]
FPS = float(argv[4]) if len(argv) > 4 else 48.0
bpy.ops.wm.open_mainfile(filepath=BLEND)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['Body']
fan = bpy.data.objects['Crescents']
C = json.load(open(CONTOUR)); I = json.load(open(INFO))
x0b, y0b, x1b, y1b = C['bbox']
xc = 0.5 * (x0b + x1b)
k = I['m_per_px']
loop = np.array(C['loops'][0]['points'], float)
LX = I['socket'][0] + (loop[:, 0] - xc) * k
LZ = I['z_top'] - (loop[:, 1] - y0b) * k
LX2, LZ2 = np.roll(LX, -1), np.roll(LZ, -1)
Y0, Y1 = I['y_front'], I['y_front'] + I['plate']


def inside(px, pz):
    cond = (LZ[None] > pz[:, None]) != (LZ2[None] > pz[:, None])
    dz = np.where(LZ2 - LZ == 0, 1e-12, LZ2 - LZ)
    xs = LX[None] + (pz[:, None] - LZ[None]) * (LX2 - LX)[None] / dz[None]
    return (np.sum(cond & (px[:, None] < xs), 1) % 2) == 1


# dominant group per vertex
names = [g.name for g in body.vertex_groups]
dom = np.full(len(body.data.vertices), -1)
best = np.zeros(len(body.data.vertices))
for v in body.data.vertices:
    for g in v.groups:
        if g.weight > best[v.index]:
            best[v.index] = g.weight; dom[v.index] = g.group


def cls(gname):
    n = gname.lower()
    if n.startswith('cloak'):
        return 'cloak'
    if 'head' in n or n == 'neck':
        return 'head'
    if 'arm' in n or 'hand' in n or 'shoulder' in n or 'thumb' in n or 'index' in n or 'middle' in n \
            or 'ring' in n or 'pinky' in n or 'finger' in n:
        return 'arms'
    return 'other'


vcls = np.array([cls(names[d]) if d >= 0 else 'other' for d in dom])
fan_co = np.array([tuple(v.co) for v in fan.data.vertices])     # mesh coords
report = {}
scene = bpy.context.scene
src_fps = scene.render.fps / scene.render.fps_base
if rig.animation_data is None:
    rig.animation_data_create()
for t in rig.animation_data.nla_tracks:
    t.mute = True
for act in bpy.data.actions:
    rig.animation_data.action = act
    if act.slots:
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = int(round((f1 - f0) / src_fps * FPS))
    res = {'head': [0, 0.0, None], 'arms': [0, 0.0, None], 'cloak': [0, 0.0, None], 'other': [0, 0.0, None],
           'fan_min_z': [9.0, None]}
    for i in range(n + 1):
        f = f0 + i * src_fps / FPS
        scene.frame_set(int(f), subframe=f - int(f))
        dg = bpy.context.evaluated_depsgraph_get()
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
        ev.to_mesh_clear()
        co = co.reshape(-1, 3)
        mw = np.array(body.matrix_world); co = co @ mw[:3, :3].T + mw[:3, 3]
        fm = np.array(fan.matrix_world)
        # the fan's mesh coords are its rest-pose world coords (its world matrix is identity at rest), so
        # inverse(fan world) takes a posed body vertex into the fan's rest frame
        inv = np.linalg.inv(fm)
        rest_world = co @ inv[:3, :3].T + inv[:3, 3]
        y = rest_world[:, 1]
        slab = (y > Y0) & (y < Y0 + 0.35)   # through or behind the plate within the outline
        if slab.any():
            ins = np.zeros(len(co), bool)
            idx = np.where(slab)[0]
            ins[idx] = inside(rest_world[idx, 0], rest_world[idx, 2])
            depth = y - Y0                         # behind the front face
            for c in ('head', 'arms', 'cloak', 'other'):
                m = ins & (vcls == c)
                if m.sum() > res[c][0]:
                    res[c] = [int(m.sum()), float(depth[m].max()), round(i / FPS, 4)]
        fw = fan_co @ fm[:3, :3].T + fm[:3, 3]
        if fw[:, 2].min() < res['fan_min_z'][0]:
            res['fan_min_z'] = [float(fw[:, 2].min()), round(i / FPS, 4)]
    report[act.name] = res
    print('TRACE', act.name, json.dumps(res))
json.dump(report, open(OUT, 'w'), indent=1)
