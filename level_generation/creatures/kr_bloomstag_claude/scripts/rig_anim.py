"""C-13 Bloomstag: its own quadruped rig and procedural clips (CLAUDE_QUADRUPED_PLAYBOOK.md steps 4-7, after
mm6_rat_claude/scripts/rig_rat.py and anim_rat.py; the orchestrator's 2026-12-05 16:25 answer: an own rig, not MM9's
goat skeleton). Run through `kr_shared/bl.sh kr_bloomstag_claude rig_anim.py <version>`.

The Smart Topology body (7,963 triangles) is one clean deer core (3,603 triangles: legs, head, pedicles, tail) and 429
loose shards (the ruff and the moss saddle as cards). The core takes Blender's automatic (heat) weights; every shard
takes the weights of the core vertex nearest to it, whole (rig_v1: a card rides the skin under it, never stretched);
from rig_v2 each shard vertex takes its own nearest core vertex's weights (the card's base stays on the skin).

Joints are read from the mesh (work/joints_slices.json and the z-clustered leg slices in the README), in the glTF
frame (x left, y up, z forward) and converted to Blender's (x, -z, y), the floor at 0. Forward is -Y.
Skeleton: Spine1..3 (root Spine1 at the hips), Neck1, Neck2, Head, Tail1..2, per side UpperArm, ForeArm, FrontPaw
(shoulder, elbow, carpus, hoof: the cannon is the paw) and Thigh, Shin, HindPaw (hip, stifle, hock, hoof).
`Socket_Antlers` on Head between the pedicles, upright (the blossom antlers are an attachment; none on the hind and the
fawn).

Clips (24 fps; legs by two-bone IK on footholds, the cannon aimed, floor rules every frame):
  Standing  2.0 s  breathing, a slow look round          Walking  0.6 s  trot, stride 1.0 model units a cycle
  Running   0.5 s  transverse gallop, stride 1.8          Attack   0.667 s head-down antler butt, impact 0.42 s
  RunAttack 0.6 s  the charge strike: antlers in at 0,    Hit      0.5 s  flinch
                   toss, back into the gallop             Death    1.3 s  front knees buckle, rolls onto its side
  Fidget    2.0 s  head up, looks left and right, a shake Dead     1.0 s  the last Death pose held
Writes work/<version>/rigged.blend, kr_bloomstag_rig.glb (untextured, material Bloomstag_Body) and info.json.
"""
import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'mm6_rat_claude', 'scripts'))
import posing as PO  # noqa: E402

VERSION = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'rig_v1'
WORK = os.path.join(HERE, 'work', VERSION)
os.makedirs(WORK, exist_ok=True)
FLOOR_GL = -0.4282


def J(x, y, z):
    """glTF (x, y up, z forward) of the Smart Topology mesh -> Blender, floor at 0."""
    return Vector((x, -z, y - FLOOR_GL))


# ---------------------------------------------------------------- mesh
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'meshy/kr_bloomstag_smart_topology_v1/model_urls_glb.glb'))
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
for o in list(bpy.data.objects):
    if o is not mesh:
        bpy.data.objects.remove(o, do_unlink=True)
mesh.parent = None
bpy.context.view_layer.objects.active = mesh
mesh.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
co = np.array([v.co[:] for v in mesh.data.vertices])
mesh.data.transform(Matrix.Translation(Vector((0, 0, -co[:, 2].min()))))
mesh.name = mesh.data.name = 'Bloomstag'
for p in mesh.data.polygons:
    p.use_smooth = True
material = bpy.data.materials.new('Bloomstag_Body')
mesh.data.materials.clear()
mesh.data.materials.append(material)

co = np.array([v.co[:] for v in mesh.data.vertices])
faces = np.array([p.vertices[:] for p in mesh.data.polygons])
key = np.round(co / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.reshape(-1)
parent = np.arange(weld.max() + 1)


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


for f in faces:
    w = weld[f]
    for a, b in ((w[0], w[1]), (w[1], w[2])):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
island = np.array([find(w) for w in weld])
labels, counts = np.unique(island, return_counts=True)
core_label = labels[np.argmax(counts)]
core = island == core_label
print('MESH vertices', len(co), 'core', int(core.sum()), 'shards', len(labels) - 1, flush=True)

# ---------------------------------------------------------------- skeleton
CHAINS = {
    'Spine': (None, [J(0, 0.10, -0.26), J(0, 0.10, -0.06), J(0, 0.11, 0.12), J(0, 0.15, 0.24)]),
    'Neck': ('Spine3', [J(0, 0.15, 0.24), J(0, 0.25, 0.30), J(0, 0.34, 0.36)]),
    'Head': ('Neck2', [J(0, 0.34, 0.36), J(0, 0.31, 0.50)]),
    'Tail': ('Spine1', [J(0, 0.17, -0.36), J(0, 0.10, -0.44), J(0, 0.03, -0.50)]),
    'Front_L': ('Spine3', [J(0.085, 0.03, 0.27), J(0.09, -0.10, 0.205), J(0.10, -0.27, 0.215), J(0.115, -0.428, 0.225)]),
    'Front_R': ('Spine3', [J(-0.075, 0.03, 0.27), J(-0.072, -0.10, 0.205), J(-0.08, -0.27, 0.21),
                           J(-0.097, -0.428, 0.215)]),
    'Hind_L': ('Spine1', [J(0.08, 0.07, -0.25), J(0.085, -0.07, -0.21), J(0.092, -0.19, -0.355),
                          J(0.115, -0.428, -0.29)]),
    'Hind_R': ('Spine1', [J(-0.07, 0.07, -0.25), J(-0.058, -0.07, -0.23), J(-0.063, -0.16, -0.41),
                          J(-0.10, -0.428, -0.44)]),
}
NAMES = {'Spine': ['Spine1', 'Spine2', 'Spine3'], 'Neck': ['Neck1', 'Neck2'], 'Head': ['Head'],
         'Tail': ['Tail1', 'Tail2']}
for side in ('L', 'R'):
    NAMES['Front_' + side] = [f'UpperArm_{side}', f'ForeArm_{side}', f'FrontPaw_{side}']
    NAMES['Hind_' + side] = [f'Thigh_{side}', f'Shin_{side}', f'HindPaw_{side}']

arm_data = bpy.data.armatures.new('Bloomstag_Rig')
rig = bpy.data.objects.new('Bloomstag_Rig', arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones
for chain in ('Spine', 'Neck', 'Head', 'Tail', 'Front_L', 'Front_R', 'Hind_L', 'Hind_R'):
    parent_name, points = CHAINS[chain]
    prev = eb[parent_name] if parent_name else None
    for i, name in enumerate(NAMES[chain]):
        b = eb.new(name)
        b.head, b.tail = points[i], points[i + 1]
        b.align_roll(Vector((0, 0, 1)) if chain in ('Spine', 'Neck', 'Head', 'Tail') else Vector((0, -1, 0)))
        b.parent = prev
        b.use_connect = prev is not None and i > 0
        prev = b
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- weights: heat on the core, shards whole
bm = bmesh.new()
bm.from_mesh(mesh.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(~core)], context='VERTS')
core_mesh = bpy.data.meshes.new('Core')
bm.to_mesh(core_mesh)
bm.free()
core_obj = bpy.data.objects.new('Core', core_mesh)
bpy.context.scene.collection.objects.link(core_obj)
for o in bpy.data.objects:
    o.select_set(o in (core_obj, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
bone_names = [b.name for b in arm_data.bones]
core_weights = []
for v in core_mesh.vertices:
    core_weights.append({core_obj.vertex_groups[g.group].name: g.weight for g in v.groups if g.weight > 1e-4})
empty = sum(1 for w in core_weights if not w)
tree = KDTree(len(core_mesh.vertices))
for i, v in enumerate(core_mesh.vertices):
    tree.insert(v.co, i)
tree.balance()
groups = {name: mesh.vertex_groups.new(name=name) for name in bone_names}
weights_of = [None] * len(co)
for i in np.flatnonzero(core):
    _, j, _ = tree.find(Vector(co[i]))
    weights_of[i] = core_weights[j]
for label in labels:
    if label == core_label:
        continue
    members = np.flatnonzero(island == label)
    if VERSION == 'rig_v1':
        best = min((tree.find(Vector(co[i])) for i in members), key=lambda r: r[2])
        for i in members:
            weights_of[i] = core_weights[best[1]]
    else:
        # rig_v2 (stint 8): each card vertex takes the weights of its own nearest core vertex, so a card's base stays
        # on the skin where the coat bends (rig_v1's whole-card weights lifted 43 cards 5-28 mm in Walking, Standing,
        # Fidget and Death: output/kore/C/audits/kr_bloomstag_detached.md).
        for i in members:
            weights_of[i] = core_weights[tree.find(Vector(co[i]))[1]]
for i, w in enumerate(weights_of):
    if not w:
        w = {'Spine2': 1.0}
    total = sum(w.values())
    for name, value in w.items():
        groups[name].add([int(i)], value / total, 'REPLACE')
bpy.data.objects.remove(core_obj, do_unlink=True)
modifier = mesh.modifiers.new('Armature', 'ARMATURE')
modifier.object = rig
mesh.parent = rig
print('RIGGED bones', len(bone_names), 'core vertices without weights', empty, flush=True)

# The antler socket: between the pedicles (the top of the head's core), upright.
head_tip = co[core & (co[:, 1] < -0.28) & (co[:, 1] > -0.46)]
top = head_tip[head_tip[:, 2] > np.percentile(head_tip[:, 2], 97)]
socket = bpy.data.objects.new('Socket_Antlers', None)
bpy.context.scene.collection.objects.link(socket)
socket.parent = rig
socket.parent_type = 'BONE'
socket.parent_bone = 'Head'
bpy.context.view_layer.update()
socket.matrix_world = Matrix.Translation(Vector((0.0, float(top[:, 1].mean()), float(top[:, 2].mean()) - 0.01)))
print('SOCKET Socket_Antlers at', [round(float(c), 4) for c in socket.matrix_world.translation], flush=True)

# ---------------------------------------------------------------- posing
FPS = 24
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
PO.reset(rig)
REST = {b.name: (rig.matrix_world @ b.matrix).copy() for b in rig.pose.bones}
CARPUS = {s: REST[f'FrontPaw_{s}'].translation.copy() for s in 'LR'}
HOCK = {s: REST[f'HindPaw_{s}'].translation.copy() for s in 'LR'}
# The Smart Topology stands with its right hind stepped back: both hind feet stand square, as the left one.
HOCK['R'] = Vector((HOCK['R'].x, HOCK['L'].y, HOCK['L'].z))
CANNON = {}
for s in 'LR':
    front = rig.pose.bones[f'FrontPaw_{s}']
    CANNON[('front', s)] = (front.tail - front.head)
left = rig.pose.bones['HindPaw_L']
hind_l = left.tail - left.head
CANNON[('hind', 'L')] = hind_l
ratio = rig.pose.bones['HindPaw_R'].length / hind_l.length
CANNON[('hind', 'R')] = Vector((-hind_l.x, hind_l.y, hind_l.z)) * ratio
# The right cannon is longer than the left: its hock stands higher by the difference, so both hooves meet the floor.
HOCK['R'].z += hind_l.z * (1.0 - ratio)
SIDE = {'L': 1.0, 'R': -1.0}
V = Vector


def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def rot(name, axis, deg, pivot=None):
    if abs(deg) > 1e-6:
        PO.rotate_world(rig, name, axis, deg, pivot)


def place_leg(kind, side, target, pitch=0.0, free=None):
    """target: the carpus or hock (world); pitch folds the cannon back (+, its hoof toward +Y and up)."""
    if free is not None:
        up, lo, splay = free
        u, l = (f'UpperArm_{side}', f'ForeArm_{side}') if kind == 'front' else (f'Thigh_{side}', f'Shin_{side}')
        rot(u, Y, splay * SIDE[side])
        rot(u, X, up)
        rot(l, X, lo)
        return
    if kind == 'front':
        pole = target + V((SIDE[side] * 0.03, 0.30, 0.05))
        PO.two_bone_ik(rig, f'UpperArm_{side}', f'ForeArm_{side}', target, pole)
    else:
        pole = target + V((SIDE[side] * 0.03, -0.30, 0.10))
        PO.two_bone_ik(rig, f'Thigh_{side}', f'Shin_{side}', target, pole)
    paw = f'FrontPaw_{side}' if kind == 'front' else f'HindPaw_{side}'
    direction = Quaternion(X, math.radians(pitch)) @ CANNON[(kind, side)]
    head = rig.matrix_world @ rig.pose.bones[paw].head
    PO.aim_bone(rig, paw, head + direction)


def tail_wave(amp_yaw, amp_pitch, phase, lift=0.0):
    for i in (1, 2):
        k = i / 2.0
        rot(f'Tail{i}', Z, amp_yaw * k * math.sin(2 * math.pi * (phase - 0.12 * i)))
        rot(f'Tail{i}', X, (lift if i == 1 else lift * 0.3) + amp_pitch * math.sin(2 * math.pi * (phase - 0.12 * i)))


def body(hips_d=V(), hips_pitch=0.0, hips_roll=0.0, spine_pitch=0.0, spine_yaw=0.0, head_pitch=0.0, head_yaw=0.0,
         neck_pitch=None):
    root = rig.pose.bones['Spine1']
    root.matrix = Matrix.Translation(hips_d) @ root.matrix
    bpy.context.view_layer.update()
    rot('Spine1', Y, hips_roll)
    rot('Spine1', X, hips_pitch)
    for n in ('Spine2', 'Spine3'):
        rot(n, X, spine_pitch * 0.5)
        rot(n, Z, spine_yaw * 0.5)
    neck = head_pitch * 0.5 if neck_pitch is None else neck_pitch
    rot('Neck1', X, neck * 0.5)
    rot('Neck2', X, neck * 0.5)
    rot('Head', X, head_pitch - neck)
    rot('Neck1', Z, head_yaw * 0.3)
    rot('Neck2', Z, head_yaw * 0.3)
    rot('Head', Z, head_yaw * 0.4)


# ---------------------------------------------------------------- floor rules
names = [g.name for g in mesh.vertex_groups]
dominant = np.array([names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in mesh.data.vertices])
CORE = np.array([n.startswith(('Spine', 'Neck', 'Head', 'Thigh', 'UpperArm', 'ForeArm', 'Shin')) for n in dominant])
TAIL = np.array([n.startswith('Tail') for n in dominant])
LIMBS = {(k, sd): np.array([n in ((f'UpperArm_{sd}', f'ForeArm_{sd}', f'FrontPaw_{sd}') if k == 'front' else
                                  (f'Thigh_{sd}', f'Shin_{sd}', f'HindPaw_{sd}')) for n in dominant])
         for k in ('front', 'hind') for sd in 'LR'}
FLOOR = 0.004


def mesh_co():
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = mesh.evaluated_get(depsgraph)
    data = evaluated.to_mesh()
    out = np.empty(len(data.vertices) * 3)
    data.vertices.foreach_get('co', out)
    evaluated.to_mesh_clear()
    return (np.array(rig.matrix_world) [:3, :3] @ out.reshape(-1, 3).T).T


def clamp_limbs():
    """A limb through the floor (the body lying on its side) swings up about its upper joint until it clears."""
    for (kind, sd), mask in LIMBS.items():
        upper = f'UpperArm_{sd}' if kind == 'front' else f'Thigh_{sd}'
        for _ in range(15):
            low = mesh_co()[mask, 2].min()
            if low > -0.006:
                break
            b = rig.pose.bones[upper]
            d = (b.tail - b.head).normalized()
            axis = d.cross(Z)
            if axis.length < 1e-3:
                axis = X.copy()
            axis.normalize()
            PO.rotate_world(rig, upper, axis, -6.0)
            if mesh_co()[mask, 2].min() < low:
                PO.rotate_world(rig, upper, axis, 12.0)


def floor_fit(lift_core=True):
    points = mesh_co()
    low = points[CORE | TAIL, 2].min() if lift_core else 0.0
    if low < -FLOOR:
        root = rig.pose.bones['Spine1']
        root.matrix = Matrix.Translation(V((0, 0, -low))) @ root.matrix
        bpy.context.view_layer.update()
    for i in (1, 2):
        b = rig.pose.bones[f'Tail{i}']
        tip = rig.matrix_world @ b.tail
        if tip.z < 0.02:
            h = rig.matrix_world @ b.head
            d = tip - h
            flat = V((d.x, d.y, 0)).normalized()
            dz = 0.02 - h.z
            length = d.length
            target = h + flat * math.sqrt(max(length * length - dz * dz, 1e-6)) + V((0, 0, dz)) \
                if abs(dz) < length else h + flat * length
            PO.aim_bone(rig, b.name, target)


# ---------------------------------------------------------------- clips
def stand_legs():
    for kind, base in (('front', CARPUS), ('hind', HOCK)):
        for side in 'LR':
            place_leg(kind, side, base[side].copy())


def gait(t, period, stride, duty, phases, lift_f, lift_h, flex, bob, pitch_amp=0.0, head=0.0, head_amp=2.0):
    p = (t / period) % 1.0
    PO.reset(rig)
    body(hips_d=V((0, 0, -bob * math.cos(4 * math.pi * p) - bob)), hips_pitch=pitch_amp * math.sin(2 * math.pi * p),
         spine_pitch=flex * math.sin(2 * math.pi * p), spine_yaw=2 * math.sin(2 * math.pi * p),
         head_pitch=head - head_amp * math.cos(4 * math.pi * p), head_yaw=-1.5 * math.sin(2 * math.pi * p))
    tail_wave(10, 6, p, lift=8)
    s = stride * duty
    for (kind, side), ph in phases.items():
        q = (p + ph) % 1.0
        if q < duty:
            dy, dz, pitch = -s / 2 + s * (q / duty), 0.0, 0.0
        else:
            u = (q - duty) / (1 - duty)
            dy = s / 2 - s * ss(u)
            dz = (lift_f if kind == 'front' else lift_h) * math.sin(math.pi * u)
            pitch = (55 if kind == 'front' else 30) * math.sin(math.pi * u)
        base = CARPUS[side] if kind == 'front' else HOCK[side]
        place_leg(kind, side, base + V((0, dy, dz)), pitch)


TROT = {('front', 'L'): 0.0, ('hind', 'R'): 0.0, ('front', 'R'): 0.5, ('hind', 'L'): 0.5}
GALLOP = {('hind', 'L'): 0.0, ('hind', 'R'): 0.1, ('front', 'L'): 0.45, ('front', 'R'): 0.55}
WALK_STRIDE, RUN_STRIDE = 1.0, 1.8


def walking(t):
    gait(t, 0.6, WALK_STRIDE, 0.55, TROT, 0.10, 0.08, 2.0, 0.006)


def running(t, head=0.0):
    gait(t, 0.5, RUN_STRIDE, 0.32, GALLOP, 0.14, 0.12, 8.0, 0.012, pitch_amp=6.0, head=head, head_amp=5.0)


def standing(t):
    PO.reset(rig)
    b = math.sin(2 * math.pi * t / 2.0)
    body(spine_pitch=-0.8 * b, head_pitch=1.5 * b, head_yaw=6 * math.sin(math.pi * t / 2.0))
    tail_wave(4, 3, t / 2.0)
    stand_legs()


def fidget(t):
    PO.reset(rig)
    u = t / 2.0
    up = -14 * math.sin(math.pi * min(1.0, u * 1.4))
    look = 30 * math.sin(2 * math.pi * u) * math.sin(math.pi * u)
    shake = 6 * math.sin(2 * math.pi * 7 * u) * max(0.0, math.sin(math.pi * (u - 0.7) / 0.3)) if u > 0.7 else 0.0
    body(head_pitch=up, neck_pitch=up * 0.8, head_yaw=look + shake)
    tail_wave(14 * math.sin(math.pi * u), 4, u * 3, lift=10 * math.sin(math.pi * u))
    stand_legs()


def keyed(keys, t):
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t <= t1:
            u = ss((t - t0) / max(t1 - t0, 1e-6))
            out = {}
            for k in set(a) | set(b):
                va, vb = a.get(k, 0.0), b.get(k, 0.0)
                if isinstance(va, Vector) or isinstance(vb, Vector):
                    va = va if isinstance(va, Vector) else V()
                    vb = vb if isinstance(vb, Vector) else V()
                    out[k] = va.lerp(vb, u)
                else:
                    out[k] = va + (vb - va) * u
            return out
    return keys[-1][1]


def generic(params, legs_free=False):
    PO.reset(rig)
    body(hips_d=params.get('hips', V()), hips_pitch=params.get('hips_pitch', 0.0), hips_roll=params.get('roll', 0.0),
         spine_pitch=params.get('spine', 0.0), spine_yaw=params.get('yaw', 0.0),
         head_pitch=params.get('head', 0.0), head_yaw=params.get('head_yaw', 0.0),
         neck_pitch=params.get('neck', None) if 'neck' in params else None)
    tail_wave(params.get('tail_sway', 0.0), 0, params.get('tail_phase', 0.0), lift=params.get('tail_lift', 0.0))
    for side in 'LR':
        if legs_free:
            place_leg('front', side, None, free=(params.get('fu', 0.0), params.get('fl', 0.0), params.get('fs', 0.0)))
            place_leg('hind', side, None, free=(params.get('hu', 0.0), params.get('hl', 0.0), params.get('hs', 0.0)))
        else:
            place_leg('front', side, CARPUS[side] + params.get('front_' + side, V()), params.get('fpitch', 0.0))
            place_leg('hind', side, HOCK[side] + params.get('hind_' + side, V()), params.get('hpitch', 0.0))


# Attack: rear back and raise the head, then drive the antlers down and forward (impact 0.42 s), recover.
ATTACK = [
    (0.00, {}),
    (0.22, {'hips': V((0, 0.05, 0.01)), 'hips_pitch': -8, 'head': -18, 'neck': -14, 'tail_lift': 12,
            'front_L': V((0, 0.03, 0.03)), 'front_R': V((0, 0.03, 0.03))}),
    (0.42, {'hips': V((0, -0.08, -0.03)), 'hips_pitch': 10, 'spine': 4, 'head': 48, 'neck': 26, 'tail_lift': 4,
            'front_L': V((0, -0.06, 0.0)), 'front_R': V((0, -0.04, 0.0)), 'hind_L': V((0, 0.03, 0.0))}),
    (0.50, {'hips': V((0, -0.07, -0.025)), 'hips_pitch': 8, 'head': 40, 'neck': 22,
            'front_L': V((0, -0.06, 0.0)), 'front_R': V((0, -0.04, 0.0)), 'hind_L': V((0, 0.03, 0.0))}),
    (0.667, {}),
]
HIT = [
    (0.00, {}),
    (0.12, {'hips': V((0, 0.05, -0.02)), 'hips_pitch': -4, 'spine': -6, 'head': -20, 'neck': -12, 'head_yaw': 12,
            'tail_lift': 30, 'front_L': V((0.03, 0.02, 0.0)), 'front_R': V((-0.03, 0.02, 0.0))}),
    (0.30, {'hips': V((0, 0.03, -0.012)), 'spine': -3, 'head': -10, 'neck': -6, 'head_yaw': 6, 'tail_lift': 16}),
    (0.50, {}),
]
# Death: the front knees buckle, the hindquarters follow, it rolls onto its side; legs folded, then stretched.
DEATH = [
    (0.00, {}),
    (0.30, {'hips': V((0, -0.02, -0.08)), 'hips_pitch': 22, 'spine': 6, 'head': 20, 'neck': 10,
            'fu': -20, 'fl': 70, 'hu': 0, 'hl': 0}),
    (0.65, {'hips': V((0, 0.0, -0.24)), 'hips_pitch': 6, 'roll': 30, 'spine': 4, 'head': 30, 'neck': 18,
            'fu': -10, 'fl': 80, 'fs': 10, 'hu': -40, 'hl': 70, 'hs': 10, 'tail_lift': -8}),
    (1.00, {'hips': V((0, 0.0, -0.31)), 'hips_pitch': 0, 'roll': 86, 'spine': 2, 'head': 10, 'neck': 4,
            'head_yaw': -10, 'fu': 20, 'fl': 30, 'fs': 20, 'hu': 10, 'hl': 30, 'hs': 18, 'tail_lift': -6}),
    (1.30, {'hips': V((0, 0.0, -0.31)), 'hips_pitch': 0, 'roll': 90, 'spine': 0, 'head': 6, 'neck': 2,
            'head_yaw': -14, 'fu': 24, 'fl': 24, 'fs': 22, 'hu': 14, 'hl': 26, 'hs': 20, 'tail_lift': -6}),
]


def run_attack(t):
    """The charge strike: the clip starts at the contact (antlers in), tosses the head up, settles into the gallop."""
    u = t / 0.6
    head = 42 * (1 - ss(u / 0.25)) - 22 * math.sin(math.pi * min(1.0, max(0.0, (u - 0.1) / 0.5))) \
        + 4 * ss((u - 0.6) / 0.4)
    running(t, head=head)


CLIPS = {
    'Standing': (2.0, True, standing),
    'Walking': (0.6, True, walking),
    'Running': (0.5, True, running),
    'Attack': (0.667, False, lambda t: generic(keyed(ATTACK, t))),
    'RunAttack': (0.6, False, run_attack),
    'Hit': (0.5, False, lambda t: generic(keyed(HIT, t))),
    'Death': (1.3, False, lambda t: generic(keyed(DEATH, t), legs_free=True)),
    'Fidget': (2.0, False, fidget),
}


def settle_offset():
    """How far the last Death pose floats over the floor once the floor rules ran: the corpse is lowered by it."""
    generic(keyed(DEATH, 1.3), legs_free=True)
    floor_fit()
    clamp_limbs()
    return max(0.0, float(mesh_co()[:, 2].min()))


def lower(amount):
    if amount > 1e-5:
        root = rig.pose.bones['Spine1']
        root.matrix = Matrix.Translation(V((0, 0, -amount))) @ root.matrix
        bpy.context.view_layer.update()


SETTLE = settle_offset()


def key_action(name, seconds, loop, fn):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    if rig.animation_data is None:
        rig.animation_data_create()
    frames = int(round(seconds * FPS))
    poses, lows = [], []
    rig.animation_data.action = None
    for f in range(frames + 1):
        t = (f % frames) / FPS if loop else f / FPS
        fn(t)
        floor_fit(lift_core=name in ('Attack', 'Hit', 'Death', 'Dead', 'RunAttack'))
        if name in ('Death', 'Dead'):
            # The corpse rests on the floor: the lying pose is lowered by its float, eased in from 0.65 s.
            lower(SETTLE * (1.0 if name == 'Dead' else ss((t - 0.65) / 0.35)))
            floor_fit()
            clamp_limbs()
        lows.append(float(mesh_co()[:, 2].min()))
        poses.append({b.name: (b.rotation_quaternion.copy(), b.location.copy()) for b in rig.pose.bones})
    rig.animation_data.action = action
    previous = {}
    for f, pose in enumerate(poses):
        for b in rig.pose.bones:
            q, loc = pose[b.name]
            if b.name in previous and previous[b.name].dot(q) < 0:
                q = -q
            previous[b.name] = q
            b.rotation_quaternion = q
            b.location = loc
            b.keyframe_insert('rotation_quaternion', frame=f + 1)
            b.keyframe_insert('location', frame=f + 1)
    rig.animation_data.action = None
    return min(lows)


info = {'fps': FPS, 'walk_stride': WALK_STRIDE, 'run_stride': RUN_STRIDE, 'clips': {}}
for name, (seconds, loop, fn) in CLIPS.items():
    info['clips'][name] = {'seconds': seconds, 'lowest_m': round(key_action(name, seconds, loop, fn), 4)}
    print('CLIP', name, info['clips'][name], flush=True)
info['clips']['Dead'] = {'seconds': 1.0, 'lowest_m': round(
    key_action('Dead', 1.0, False, lambda t: generic(keyed(DEATH, 1.3), legs_free=True)), 4)}
height = float(mesh_co()[:, 2].max())
PO.reset(rig)
info['height_m'] = round(float(np.array([v.co[2] for v in mesh.data.vertices]).max()), 4)
json.dump(info, open(os.path.join(WORK, 'info.json'), 'w'), indent=1)
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, 'rigged.blend'))
for o in bpy.data.objects:
    o.select_set(o in (mesh, rig, socket))
bpy.context.view_layer.objects.active = rig
out = os.path.join(WORK, 'kr_bloomstag_rig.glb')
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_reset_pose_bones=True,
                          export_anim_slide_to_zero=True, export_texcoords=False, export_materials='EXPORT')
print('EXPORTED', out, info, flush=True)
