"""The Hive Queen: Meshy body + 8 instanced scythe limbs -> game size, rig, ownership weights, procedural clips (30 fps).

Args: <queen st glb> [body tris]. Needs work/limb_uv.blend (limb_prep.py). Writes work/queen_rig.blend (mesh 'Queen' with
materials Queen / QueenHead / QueenLimb, armature 'Queen_Rig', no clips) and work/queen_rig.json; queen_uv.py lays out
the body and head, queen_clips.py keys the clips.

Size (D14 room 53: platform r 1100, ceiling 2048 over it, root mass rect 576 x 1472): 15 m to the horn tips at scale
100; the throne's roots behind the sac compressed x0.75 in depth (the mass sits against the east wall). Origin under
the egg sac's centre, the face toward -Y (binding yaw_offset -pi/2, as every Hesper creature).
Rig: Root; Throne (static); Sac (pulse) -> SacDead (the dark death shell, scaled in at death); Spine1 -> Spine2 -> Neck
-> Head -> Jaw, Socket_Mouth on Head; per side UpperArm -> ForeArm -> Hand (parent Spine2); eight scythe limbs
L<R|L><1-4>_1..3 (parent Spine2): root ball + upper segment, fore segment, bone blade.
Posing: every bone's rotation is given about WORLD axes of the rest pose and conjugated into its rest frame, so the
clips read as "bend forward about X", "swing forward about Z" whatever a bone's roll is.
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree
from common import HERE, args, out, reset, import_glb, mesh_objects, components, verts, set_verts, tri_count

FPS = 30
HEIGHT = 15.0
BACK_DEPTH = 0.75
# Measured on the normalised Smart Topology return (scripts/measure.py): Blender axes, face toward -Y, z -0.5..0.5.
SAC_C, SAC_R = np.array([-0.005, -0.09, -0.204]), 0.23
SPINE = [(0, -0.085, 0.03), (0, -0.09, 0.14), (0, -0.07, 0.245), (0, -0.075, 0.295), (0, -0.09, 0.43)]
JAW = [(0, -0.095, 0.305), (0, -0.16, 0.282)]
MOUTH = (0, -0.172, 0.297)
ARM = {1: [(0.105, -0.055, 0.22), (0.176, -0.04, 0.045), (0.143, -0.16, -0.035), (0.135, -0.262, -0.13)],
       -1: [(-0.112, -0.045, 0.22), (-0.181, -0.04, 0.05), (-0.145, -0.15, -0.035), (-0.15, -0.262, -0.13)]}
ARM_R = [0.034, 0.03, 0.03, 0.026]
# Scythe limbs: socket (|x|, z) on the upper back, direction (out, up, forward), length (normalised to the body).
LIMBS = {1: (0.07, 0.222, (0.72, 0.58, 0.30), 0.42), 2: (0.075, 0.178, (0.90, 0.17, 0.36), 0.48),
         3: (0.075, 0.134, (0.86, -0.22, 0.42), 0.48), 4: (0.07, 0.09, (0.72, -0.52, 0.42), 0.44)}
LIMB_JOINTS = (0.045, 0.46, 0.73)        # root-ball centre, knuckle, blade collar along the limb (fraction of length)
LIMB_TIP = (1.0, -0.17)                  # blade tip: along, down (fraction of length)
F = Vector((0, -1, 0))
UP = Vector((0, 0, 1))

reset()
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
a = args()
import_glb(a[0])
body = mesh_objects()[0]
for o in list(bpy.data.objects):
    if o is not body:
        bpy.data.objects.remove(o)
body.parent = None
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
body_target = int(a[1]) if len(a) > 1 else 13000
if len(body.data.polygons) > body_target * 1.03:
    mod = body.modifiers.new('dec', 'DECIMATE')
    mod.ratio = body_target / len(body.data.polygons)
    bpy.ops.object.modifier_apply(modifier='dec')
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(body.data)
    bm.free()
co = verts(body)
comps = components(body)
main = max(comps[:4], key=lambda c: co[c][:, 2].max())     # the body with the head (not the root mass)
others = [c for c in comps if c is not main]
throne_comps = [c for c in others if co[c][:, 2].mean() < -0.08 and len(c) > 60]
loose = [c for c in others if not any(c is t for t in throne_comps)]
out('body tris', tri_count(body), 'comps', len(comps), 'throne pieces', len(throne_comps), 'loose', len(loose))

Z0 = float(co[:, 2].min())


def T(p):
    """Normalised Meshy coordinates -> game metres (origin under the sac centre, the back compressed)."""
    p = np.array(p, np.float64).reshape(-1, 3).copy()
    p[:, 1] -= SAC_C[1]
    p[:, 0] -= SAC_C[0]
    p[:, 2] -= Z0
    back = p[:, 1] > 0.12
    p[back, 1] = 0.12 + (p[back, 1] - 0.12) * BACK_DEPTH
    return p * HEIGHT


def T1(p):
    return Vector(T(p)[0])


co_n = co.copy()                  # normalised copy for classification
co = T(co)
set_verts(body, co)
body.name = body.data.name = 'Queen'
sac_c = T1(SAC_C)
sac_r = SAC_R * HEIGHT
out('bounds', co.min(0).round(2), co.max(0).round(2), 'sac centre', np.round(sac_c, 2), 'r', round(sac_r, 2))

# --- limbs: the prepared limb (limb_prep.py: local frame, UVs, groups Seg1..3), 8 instances ------------------
with bpy.data.libraries.load(os.path.join(HERE, 'work', 'limb_uv.blend')) as (src, dst):
    dst.objects = ['Limb']
limb_src = dst.objects[0]
bpy.context.scene.collection.objects.link(limb_src)
local = verts(limb_src)
out('limb verts', len(local), 'tris', tri_count(limb_src))


def _sm(x, lo, hi):
    u = np.clip((x - lo) / (hi - lo), 0, 1)
    return u * u * (3 - 2 * u)


_t = local[:, 0]
_b12 = _sm(_t, LIMB_JOINTS[1] - 0.05, LIMB_JOINTS[1] + 0.05)
_b23 = _sm(_t, LIMB_JOINTS[2] - 0.05, LIMB_JOINTS[2] + 0.05)
LIMB_W = np.stack([1 - _b12, _b12 * (1 - _b23), _b23], 1)
for _c in components(limb_src)[1:]:
    LIMB_W[_c] = LIMB_W[_c].mean(0)

limbs = {}
limb_objs = []
for side in (1, -1):
    for k, (sx, sz, d, length) in LIMBS.items():
        name = f'L{"R" if side > 0 else "L"}{k}'
        L = length * HEIGHT
        root = T1((side * sx, 0.035, sz))
        dvec = Vector((side * d[0], -d[2], d[1])).normalized()
        upv = (UP - dvec * UP.dot(dvec)).normalized()
        yv = upv.cross(dvec)
        R = Matrix((dvec, yv, upv)).transposed()
        ob = limb_src.copy()
        ob.data = limb_src.data.copy()
        bpy.context.scene.collection.objects.link(ob)
        # limb_prep's local frame mirrors x; flipping y as well makes it a rotation (winding kept)
        p = (local * np.array([1.0, -1.0, 1.0]) - np.array([LIMB_JOINTS[0], 0, 0])) * L
        Rn = np.array(R)
        set_verts(ob, p @ Rn.T + np.array(root))
        J = [Vector(root) + R @ Vector(((t - LIMB_JOINTS[0]) * L, 0, 0)) for t in LIMB_JOINTS[1:]]
        tip = Vector(root) + R @ Vector(((LIMB_TIP[0] - LIMB_JOINTS[0]) * L, 0, LIMB_TIP[1] * L))
        limbs[name] = dict(side=side, k=k, root=root, joints=[root] + J + [tip], dir=dvec, L=L)
        for i in range(3):
            ob.vertex_groups[f'Seg{i + 1}'].name = f'{name}_{i + 1}'
        for vi in range(len(local)):          # wider joint blends than limb_prep's (no blade-collar shear)
            for i in range(3):
                ob.vertex_groups[f'{name}_{i + 1}'].add([vi], float(LIMB_W[vi, i]), 'REPLACE')
        ob.name = name
        limb_objs.append(ob)
bpy.data.objects.remove(limb_src)

# --- armature ---------------------------------------------------------------------------------------------------
arm = bpy.data.armatures.new('Queen_Rig')
rig = bpy.data.objects.new('Queen_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None, roll_to=None, connect=False):
    b = eb.new(name)
    b.head, b.tail = Vector(head), Vector(tail)
    if roll_to is not None:
        b.align_roll(Vector(roll_to))
    if parent:
        b.parent = eb[parent]
        b.use_connect = connect
    return b


S = [T1(p) for p in SPINE]
bone('Root', (0, 0, 0), (0, 0, 1.0))
bone('Throne', (0, 1.5, 0), (0, 1.5, 1.5), 'Root')
bone('Sac', sac_c, sac_c + Vector((0, 0, 1.5)), 'Root', roll_to=F)
bone('SacDead', sac_c, sac_c + Vector((0, 0, 1.2)), 'Sac', roll_to=F)
bone('Spine1', S[0], S[1], 'Root', roll_to=F)
bone('Spine2', S[1], S[2], 'Spine1', roll_to=F, connect=True)
bone('Neck', S[2], S[3], 'Spine2', roll_to=F, connect=True)
bone('Head', S[3], S[4], 'Neck', roll_to=F, connect=True)
bone('Jaw', T1(JAW[0]), T1(JAW[1]), 'Head', roll_to=UP)
m = T1(MOUTH)
bone('Socket_Mouth', m, m + Vector((0, -0.8, 0)), 'Head', roll_to=UP)
for side, pts in ARM.items():
    s = 'R' if side > 0 else 'L'
    P = [T1(p) for p in pts]
    bone(f'UpperArm_{s}', P[0], P[1], 'Spine2', roll_to=F)
    bone(f'ForeArm_{s}', P[1], P[2], f'UpperArm_{s}', roll_to=F, connect=True)
    bone(f'Hand_{s}', P[2], P[3], f'ForeArm_{s}', roll_to=F, connect=True)
for name, L in limbs.items():
    J = L['joints']
    parent = 'Spine2'
    for i in range(3):
        bone(f'{name}_{i + 1}', J[i], J[i + 1], parent, roll_to=UP, connect=i > 0)
        parent = f'{name}_{i + 1}'
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones:
    b.use_deform = not b.name.startswith('Socket')
names = [b.name for b in arm.bones]
col = {n: i for i, n in enumerate(names)}


def smooth(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# --- body weights (on normalised coordinates) -------------------------------------------------------------------
W = np.zeros((len(co), len(names)))
n = co_n
is_main = np.zeros(len(co), bool)
is_main[main] = True


def seg_dist(p, a, b):
    a, b = np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t


d_sac = np.linalg.norm(n - SAC_C, axis=1)
arm_owner = np.zeros(len(co), int)
arm_seg = np.zeros(len(co), int)
arm_t = np.zeros(len(co))
arm_best = np.full(len(co), np.inf)
for side, pts in ARM.items():
    for i in range(3):
        d, t = seg_dist(n, pts[i], pts[i + 1])
        r = ARM_R[i] + (ARM_R[i + 1] - ARM_R[i]) * t
        ok = is_main & (d < r) & (d < arm_best) & (side * n[:, 0] > 0.07) & (d_sac > SAC_R + 0.004)
        if i == 0:
            ok &= ~((np.abs(n[:, 0]) < 0.12) & (n[:, 1] > -0.02))
        arm_best[ok] = d[ok]
        arm_owner[ok] = side
        arm_seg[ok] = i
        arm_t[ok] = t[ok]
z = n[:, 2]
arm_near = np.zeros(len(co))
for side, pts in ARM.items():
    for i in range(2):
        d, t = seg_dist(n, pts[i], pts[i + 1])
        r = ARM_R[i] + (ARM_R[i + 1] - ARM_R[i]) * t
        arm_near = np.maximum(arm_near, (1 - smooth(d, r, 2.4 * r)) * (1 - smooth(t, 0.7, 1.0) * i))
spine_z = [0.03, 0.14, 0.245, 0.295]
for v in np.nonzero(is_main)[0]:
    if arm_owner[v] != 0:
        s = 'R' if arm_owner[v] > 0 else 'L'
        bones_ = [f'UpperArm_{s}', f'ForeArm_{s}', f'Hand_{s}']
        i, t = arm_seg[v], arm_t[v]
        w_next = smooth(t, 0.8, 1.0) * 0.5 if i < 2 else 0.0
        w_prev = (1 - smooth(t, 0.0, 0.2)) * 0.5 if i > 0 else 0.0
        own = 1 - w_next - w_prev
        if i == 0:                       # the shoulder blends into the chest
            root_share = 1 - smooth(t, 0.0, 0.35)
            W[v, col['Spine2']] += own * root_share
            own *= 1 - root_share
        W[v, col[bones_[i]]] += own
        if w_next:
            W[v, col[bones_[i + 1]]] += w_next
        if w_prev:
            W[v, col[bones_[i - 1]]] += w_prev
        # the hands lie on the egg sac (one connected surface with it): hands and the lower forearm ride the Sac,
        # so a chest motion bends the forearm instead of tearing the palms off the membrane
        w_sac = (0.0, smooth(t, 0.35, 1.0), 1.0)[i]
        if w_sac:
            W[v] *= 1 - w_sac
            W[v, col['Sac']] += w_sac
        continue
    zv = z[v]
    if zv < 0.06 and d_sac[v] < SAC_R * 1.12:
        top = smooth(zv, -0.01, 0.06) * smooth(SAC_R * 1.12 - d_sac[v], -0.02, 0.02)
        top = smooth(zv, 0.0, 0.06)
        W[v, col['Spine1']] += top
        W[v, col['Sac']] += 1 - top
        continue
    if zv < 0.0:
        st = smooth(zv, -0.06, 0.0)
        W[v, col['Spine1']] += st
        W[v, col['Throne']] += 1 - st
        continue
    # torso chain by height with blends around each joint; horns and crown ride the head
    chain = ['Spine1', 'Spine2', 'Neck', 'Head']
    if zv > 0.27 and abs(n[v, 0]) > 0.07:
        W[v, col['Head']] += 1
        continue
    weights = []
    for j, b in enumerate(chain):
        lo = spine_z[j]
        hi = spine_z[j + 1] if j + 1 < len(spine_z) else 9
        bw = 0.025 if j < 2 else 0.015
        weights.append(smooth(zv, lo - bw, lo + bw) * (1 - smooth(zv, hi - bw, hi + bw)) if j else
                       1 - smooth(zv, hi - bw, hi + bw))
    tot = sum(weights) or 1
    for b, w in zip(chain, weights):
        W[v, col[b]] += w / tot
    # flesh beside the arms (armpits, the waist under the elbows) leans toward the chest the arms follow
    near = min(arm_near[v], 1.0)
    if near > 0:
        W[v] *= 1 - near
        W[v, col['Spine2']] += near
    # the lower jaw
    if 0.255 < zv < 0.312 and n[v, 1] < -0.115 and abs(n[v, 0]) < 0.055:
        jw = smooth(-n[v, 1], 0.115, 0.14) * (1 - smooth(zv, 0.297, 0.312)) * (1 - smooth(abs(n[v, 0]), 0.04, 0.055))
        W[v] *= 1 - jw
        W[v, col['Jaw']] += jw
for c in throne_comps:
    W[c] = 0
    W[c, col['Throne']] = 1
kd = KDTree(len(main))
for i, v in enumerate(main):
    kd.insert(Vector(co[v]), i)
kd.balance()
for c in loose:
    _, i, _ = kd.find(Vector(co[c].mean(0)))
    W[c] = W[main[i]]
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
for nm in names:
    sel = W[:, col[nm]] > 0.5
    if nm.startswith(('UpperArm', 'ForeArm', 'Hand')) and sel.any():
        out('arm bbox', nm, n[sel].min(0).round(3), n[sel].max(0).round(3), int(sel.sum()))
out('body unweighted', int((W.sum(1) < 0.99).sum()),
    'owned', {nm: int((W[:, col[nm]] > 0.5).sum()) for nm in names if (W[:, col[nm]] > 0.5).sum()})
for nm in names:
    body.vertex_groups.new(name=nm)
for j, nm in enumerate(names):
    idx = np.nonzero(W[:, j] > 1e-4)[0]
    vg = body.vertex_groups[nm]
    for v in idx:
        vg.add([int(v)], float(W[v, j]), 'REPLACE')
sac_verts = np.nonzero(W[:, col['Sac']] > 0.995)[0]

# materials: body, head (its own texture set), limbs (one shared limb texture set)
is_head = (n[:, 2] > 0.262) & (np.abs(n[:, 0]) < 0.072)
for nm in ('Queen', 'QueenHead', 'QueenLimb'):
    body.data.materials.append(bpy.data.materials.get(nm) or bpy.data.materials.new(nm))
for p in body.data.polygons:
    p.material_index = 1 if all(is_head[i] for i in p.vertices) else 0
for ob in limb_objs:
    ob.data.materials.clear()
    ob.data.materials.append(bpy.data.materials['QueenLimb'])
out('head faces', sum(1 for p in body.data.polygons if p.material_index == 1))
# join the limbs into the body (one skinned mesh)
bpy.ops.object.select_all(action='DESELECT')
for ob in limb_objs:
    ob.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
n_body = len(body.data.vertices)
bpy.ops.object.join()
body = bpy.data.objects['Queen']
mod = body.modifiers.new('Armature', 'ARMATURE')
mod.object = rig
body.parent = rig
out('joined tris', tri_count(body), 'verts', len(body.data.vertices))
np.save(os.path.join(HERE, 'work', 'queen_sac_verts.npy'), sac_verts)

info = {'sac_centre': list(sac_c), 'sac_r': sac_r, 'mouth': list(T1(MOUTH)), 'limbs': {
    nm: {'joints': [list(j) for j in L['joints']], 'length': L['L'], 'side': L['side'], 'k': L['k'],
         'dir': list(L['dir'])} for nm, L in limbs.items()}, 'height': HEIGHT, 'bones': names, 'body_verts': n_body}
json.dump(info, open(os.path.join(HERE, 'work', 'queen_rig.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'queen_rig.blend'))
out('saved work/queen_rig.blend')
