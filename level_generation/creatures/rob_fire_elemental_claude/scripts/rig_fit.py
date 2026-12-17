"""Reduce the clean mesh, fit the base figure skeleton's joints to it and weight it (all in the mesh's own frame:
Blender Z up, facing -Y, file units, Meshy's A-pose).
1. Decimate (collapse) to TARGET triangles; face and hands protected (vertex group factor).
2. Joints: Meshy's auto-rig joints (work/meshy_joints.json) for the trunk, arms and legs (spine chain mapped by
   order); fingers by connectivity: hand vertices cut at increasing depth along the hand direction, the thumb is the
   first piece to separate, the other four follow; each piece's base (extended into the palm by WEB of its length)
   and tip give the knuckle FRAC of the wrist-to-tip hand length back from the tip (thumb CMC: FRAC_THUMB) along the
   piece, then the middle and distal joints at PHAL of that length.
3. Armature 'Fit' with the base's figure bones (names and parents from work/base/joints.json), heads at the fitted
   joints, tails at the main child; Body parented with automatic weights; then: everything above the Head joint
   (skull, flame hair) rigid on Head, no shoulder/arm weight above the neck, legs below the crotch keep only their
   own side's leg bones.
Writes work/rig_v1.blend, work/rig_joints.json and prints the checks.
Usage: run_creature_blender.sh ... rig_fit.py -- [target triangles]"""
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
TARGET = int(argv[0]) if argv else 7000
FRAC = (0.40, 0.44, 0.42, 0.34)          # MCP-to-tip length per finger, share of the wrist-to-tip hand length
PHAL = (0.47, 0.76)
FRAC_THUMB = 0.52                         # thumb CMC-to-tip
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v1.blend'))
body = bpy.data.objects['Body']
MJ = json.load(open(os.path.join(HERE, 'work', 'meshy_joints.json')))['joints']
BASE = json.load(open(os.path.join(HERE, 'work', 'base', 'joints.json')))['joints']
P = lambda n: np.array(MJ[n]['head'])

# 1. decimate with protection
co = np.array([v.co[:] for v in body.data.vertices])
head_z = P('Head')[2]
protect = np.zeros(len(co), bool)
protect |= (co[:, 2] > head_z - 0.035) & (co[:, 2] < head_z + 0.045) & (co[:, 1] < P('Head')[1] - 0.03)
for side in ('Left', 'Right'):
    w = P(f'{side}Hand')
    protect |= np.linalg.norm(co - w, axis=1) < 0.11
vg = body.vertex_groups.new(name='decimate')
vg.add([int(i) for i in np.nonzero(~protect)[0]], 1.0, 'REPLACE')
vg.add([int(i) for i in np.nonzero(protect)[0]], 0.0, 'REPLACE')
tris0 = sum(len(p.vertices) - 2 for p in body.data.polygons)
ratio = TARGET / tris0
for it in range(8):
    mod = body.modifiers.new('dec', 'DECIMATE')
    mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio; mod.vertex_group = 'decimate'
    mod.vertex_group_factor = 1.0; mod.use_collapse_triangulate = True
    deps = bpy.context.evaluated_depsgraph_get()
    n = len(body.evaluated_get(deps).data.polygons)
    body.modifiers.remove(mod)
    if abs(n - TARGET) < 0.02 * TARGET:
        break
    ratio *= TARGET / n
mod = body.modifiers.new('dec', 'DECIMATE')
mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio; mod.vertex_group = 'decimate'
mod.vertex_group_factor = 1.0; mod.use_collapse_triangulate = True
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects:
    o.select_set(o == body)
bpy.ops.object.modifier_apply(modifier='dec')
body.vertex_groups.remove(body.vertex_groups['decimate'])
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(body.data); bm.free()
print('DECIMATE', tris0, '->', len(body.data.polygons), 'ratio', round(ratio, 4))

# 2. joints
me = body.data
co = np.array([v.co[:] for v in me.vertices])
E = np.array([tuple(e.vertices) for e in me.edges])
J = {}
order = {'Hips': 'Hips', 'Spine': 'Spine', 'Spine1': 'Spine1', 'Spine2': 'Spine2', 'Neck': 'Neck', 'Head': 'Head'}
for k in order:
    J[k] = P(k)
for side in ('Left', 'Right'):
    for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase'):
        J[side + b] = P(side + b)
J['HeadTop_End'] = P('HeadTop_End')


def components(mask):
    idx = np.nonzero(mask)[0]; s = set(idx.tolist())
    adj = {i: [] for i in idx}
    for a, b in E:
        if a in s and b in s:
            adj[a].append(b); adj[b].append(a)
    seen, comps = set(), []
    for i in idx:
        if i in seen:
            continue
        st = [i]; seen.add(i); c = []
        while st:
            x = st.pop(); c.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); st.append(y)
        comps.append(np.array(c))
    return comps


finger_report = {}
for side in ('Left', 'Right'):
    w, e = J[side + 'Hand'], J[side + 'ForeArm']
    a = (w - e) / np.linalg.norm(w - e)
    near = np.linalg.norm(co - w, axis=1) < 0.13
    d = (co - w) @ a
    hand = near & (d > -0.01)
    thumb = None; fingers = None
    for depth in np.arange(0.0, 0.08, 0.002):
        comps = [c for c in components(hand & (d > depth)) if len(c) >= 4]
        if thumb is None and len(comps) >= 2:
            comps.sort(key=len)
            thumb = comps[0]; thumb_depth = depth
            continue
        if thumb is not None:
            rest = [c for c in comps if not np.intersect1d(c, thumb).size]
            if len(rest) >= 4:
                rest.sort(key=len, reverse=True)
                fingers = rest[:4]; finger_depth = depth
                break
    assert thumb is not None and fingers is not None, side

    def ends(c):
        dd = d[c]
        base = co[c[dd < dd.min() + 0.004]].mean(0)
        tip = co[c[np.argmax(np.linalg.norm(co[c] - base, axis=1))]]
        return base, tip

    def chain(base, tip, length):
        """Knuckle `length` back from the tip along the piece's own direction (base -> tip)."""
        u = (tip - base) / np.linalg.norm(tip - base)
        k = tip - u * length
        return [k, k + u * PHAL[0] * length, k + u * PHAL[1] * length, tip], length

    tb, tt = ends(thumb)
    fe = [ends(c) for c in fingers]
    fe.sort(key=lambda t: np.linalg.norm(t[0] - tb))         # index nearest the thumb
    hand_len = max(np.linalg.norm(t[1] - w) for t in fe)     # wrist to the longest fingertip
    fc = [chain(b, t, FRAC[i] * hand_len) for i, (b, t) in enumerate(fe)]
    tc, tl = chain(tb, tt, FRAC_THUMB * hand_len)
    names = ('Index', 'Middle', 'Ring', 'Pinky')
    finger_report.setdefault(side, {})['hand_length'] = round(float(hand_len), 4)
    for nm, (ch, L) in zip(names, fc):
        for i in range(3):
            J[f'{side}Hand{nm}{i + 1}'] = ch[i]
        J[f'{side}Hand{nm}4'] = ch[3]
    for i in range(3):
        J[f'{side}HandThumb{i + 1}'] = tc[i]
    J[f'{side}HandThumb4'] = tc[3]
    finger_report[side] |= {'thumb_depth': round(float(thumb_depth), 3), 'finger_depth': round(float(finger_depth), 3),
                           'lengths': [round(float(tl), 4)] + [round(float(L), 4) for _, L in fc]}
print('FINGERS', finger_report)

# 3. armature
figure = [n for n in BASE if n in J and n not in ('HeadTop_End',)]
missing = [n for n in BASE if n not in J and not n.startswith(('Cage', 'Fx', 'Burst')) and n != 'Root']
print('MISSING joints', missing)
main_child = {'Hips': 'Spine', 'Spine2': 'Neck', 'Head': 'HeadTop_End', 'LeftHand': 'LeftHandMiddle1',
              'RightHand': 'RightHandMiddle1', 'LeftShoulder': 'LeftArm', 'RightShoulder': 'RightArm'}
for n in figure:
    kids = [c for c in figure if BASE[c]['parent'] == n]
    if n not in main_child:
        if kids:
            main_child[n] = kids[0]
        elif n[:-1] + '4' in J:
            main_child[n] = n[:-1] + '4'
arm_data = bpy.data.armatures.new('Fit')
rig = bpy.data.objects.new('Fit', arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
for n in figure:
    eb = arm_data.edit_bones.new(n)
    h = J[n]
    if n in main_child and main_child[n] in J:
        t = J[main_child[n]]
    else:
        par = BASE[n]['parent']
        t = h + (h - J[par]) * 0.5
    if np.linalg.norm(t - h) < 1e-4:
        t = h + np.array([0, 0, 0.01])
    eb.head = Vector(h); eb.tail = Vector(t)
for n in figure:
    par = BASE[n]['parent']
    if par in figure:
        arm_data.edit_bones[n].parent = arm_data.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
# weight rules
groups = {vg.name: vg.index for vg in body.vertex_groups}
names = {vg.index: vg.name for vg in body.vertex_groups}
W = np.zeros((len(me.vertices), len(groups)))
for v in me.vertices:
    for g in v.groups:
        W[v.index, g.group] = g.weight
unweighted0 = int((W.sum(1) < 1e-6).sum())
gi = lambda n: groups[n]
headz = J['Head'][2]; neckz = J['Neck'][2]
above = co[:, 2] > headz
W[above] = 0; W[above, gi('Head')] = 1
neck_band = co[:, 2] > neckz
for n in ('LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm'):
    W[neck_band, gi(n)] = 0
crotch = min(J['LeftUpLeg'][2], J['RightUpLeg'][2]) - 0.03
legs = {s: [n for n in groups if n.startswith(s + 'UpLeg') or n.startswith(s + 'Leg') or n.startswith(s + 'Foot')
            or n.startswith(s + 'ToeBase')] for s in ('Left', 'Right')}
low = co[:, 2] < crotch
for s, other in (('Left', 'Right'), ('Right', 'Left')):
    side = low & ((co[:, 0] > 0) if s == 'Left' else (co[:, 0] < 0))
    for n in legs[other]:
        W[side, gi(n)] = 0
tot = W.sum(1, keepdims=True)
zero = tot[:, 0] < 1e-6
print('UNWEIGHTED before rules', unweighted0, 'after', int(zero.sum()))
W = np.where(tot > 1e-6, W / np.maximum(tot, 1e-9), 0)
ok = np.nonzero(~zero)[0]
for i in np.nonzero(zero)[0]:
    same = ok[np.sign(co[ok, 0]) == np.sign(co[i, 0])] if co[i, 2] < crotch else ok
    W[i] = W[same[np.argmin(np.linalg.norm(co[same] - co[i], axis=1))]]
zero = W.sum(1) < 1e-6
for vg in body.vertex_groups:
    vg.remove(list(range(len(me.vertices))))
for j in range(W.shape[1]):
    nz = np.nonzero(W[:, j] > 1e-4)[0]
    for i in nz:
        body.vertex_groups[names[j]].add([int(i)], float(W[i, j]), 'REPLACE')
dom = {}
for i in range(len(me.vertices)):
    if W[i].sum() > 0:
        dom[names[int(np.argmax(W[i]))]] = dom.get(names[int(np.argmax(W[i]))], 0) + 1
print('DOMINANT', sorted(dom.items(), key=lambda t: -t[1])[:20])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
json.dump({'joints': {k: [round(float(x), 6) for x in v] for k, v in J.items()}, 'fingers': finger_report,
           'triangles': len(me.polygons), 'unweighted': int(zero.sum())},
          open(os.path.join(HERE, 'work', 'rig_joints.json'), 'w'), indent=1)
print('RIG done', len(me.polygons))
