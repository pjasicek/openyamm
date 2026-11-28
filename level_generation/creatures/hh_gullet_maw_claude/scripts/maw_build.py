"""Gullet Maw: Meshy Smart Topology mesh -> game size, rig, ownership weights and procedural clips (30 fps).

Args: <meshy glb>. Writes work/maw_rig.blend (mesh 'Maw', armature 'Maw_Rig', actions with fake users) and
work/maw_rig.json (joints, chain radii, clip lengths, floor report).

Size: 8 m across the tentacle tips, depth x0.8 (the mass sits half in the Stomach's north wall), body base on the
floor (z = 0), mouth facing -Y, front plane 2.8 m ahead of the origin before grounding.
Rig: Root; Body (heart pulse, sag); Mouth (iris dilate: x/z scale), Throat (swallow heave), GlowOn/GlowOff (throat glow
swap at death; the dark copy is added at export), Socket_Mouth (acid spit); six tentacle chains T<k>_1..5.
Weights by ownership: tentacle k owns the vertices near its chain (radius per joint) outside the mouth; the mouth
annulus is Mouth, the throat cone GlowOn, the rest Body blending into Root at the base; loose pieces (teeth, spikes)
copy the nearest main vertex.
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from common import HERE, args, out, reset, import_glb, mesh_objects, components, verts, set_verts, tri_count

FPS = 30
WIDTH, DEPTH_SCALE, FRONT_Y = 8.0, 0.8, -2.8
MOUTH_XZ = (0.05, 2.84)        # read from the front-plane render (before grounding)
# Tentacle control points (x, z) from the front-plane render, root at the lip ring -> claw tip (before grounding).
TENTACLES = {
    'UL': [(-1.30, 3.64), (-1.75, 4.39), (-2.50, 4.99), (-3.20, 5.09), (-3.55, 4.49)],
    'UR': [(1.10, 3.64), (1.70, 4.19), (2.60, 4.69), (3.30, 4.59), (3.65, 3.89)],
    'ML': [(-1.15, 2.80), (-1.90, 2.89), (-2.80, 3.09), (-3.60, 2.99), (-3.95, 2.39)],
    'MR': [(1.15, 2.59), (2.10, 2.54), (3.10, 2.59), (3.80, 2.39), (3.98, 1.79)],
    'LL': [(-0.85, 1.79), (-1.70, 1.59), (-2.40, 1.19), (-2.70, 0.79), (-2.70, 0.19)],
    'LR': [(1.00, 1.74), (1.70, 1.39), (2.30, 0.99), (2.70, 0.59), (2.60, 0.04)],
}
NB = 5                          # bones per tentacle (6 joints: root, 4 inner, tip)
F = Vector((0, -1, 0))
UP = Vector((0, 0, 1))

reset()
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
import_glb(args()[0])
obj = mesh_objects()[0]
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)
obj.parent = None
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = obj.data.name = 'Maw'
co = verts(obj)
s = WIDTH / np.ptp(co[:, 0])
co = co * s
co[:, 1] *= DEPTH_SCALE
co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
co[:, 2] -= co[:, 2].min()
co[:, 1] += FRONT_Y - co[:, 1].min()
comps = components(obj)
main = comps[0]
is_main = np.zeros(len(co), bool)
is_main[main] = True
throat_piece = comps[1]          # the toothed inner cone of the mouth (118 vertices), the glowing throat
out('scale', round(s, 4), 'components', len(comps), 'throat piece', len(throat_piece))

# --- mouth centre and axis -------------------------------------------------------------------------------------
mx, mz = MOUTH_XZ
rxz = np.hypot(co[:, 0] - mx, co[:, 2] - mz)
ring = is_main & (rxz > 0.95) & (rxz < 1.3) & (co[:, 1] < -0.9)
my = float(np.median(co[ring, 1]))
M = np.array([mx, my, mz])
out('mouth centre', M.round(3), 'ring verts', int(ring.sum()))


# --- tentacle chains: refine control points to local centroids of the front-plane surface --------------------------
def refine(x, z, rad=0.32):
    sel = is_main & (co[:, 1] < -0.85) & (np.hypot(co[:, 0] - x, co[:, 2] - z) < rad)
    if sel.sum() < 6:
        sel = is_main & (np.hypot(co[:, 0] - x, co[:, 2] - z) < rad * 1.6) & (co[:, 1] < -0.5)
    # The front-most cluster only: behind a lower tentacle lie the base's roots.
    sel &= co[:, 1] < co[sel, 1].min() + 0.45
    p = co[sel]
    return np.array([p[:, 0].mean(), p[:, 1].mean(), p[:, 2].mean()]), sel


chains = {}
for name, pts in TENTACLES.items():
    ctrl = []
    for i, (x, z) in enumerate(pts):
        p, sel = refine(x, z)
        if i == len(pts) - 1:   # tip: the farthest front-plane vertex near the control point along the chain
            d = co[sel] - ctrl[-1]
            p = co[sel][np.argmax(np.linalg.norm(d, axis=1))] * 0.6 + p * 0.4
        ctrl.append(p)
    ctrl = np.array(ctrl)
    # Resample to NB + 1 joints at equal arc length.
    seg = np.linalg.norm(np.diff(ctrl, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    tq = np.linspace(0, cum[-1], NB + 1)
    joints = np.array([[np.interp(t, cum, ctrl[:, k]) for k in range(3)] for t in tq])
    chains[name] = joints
    out('chain', name, 'length', round(cum[-1], 2), 'joints', joints.round(2).tolist())


def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t


# Distance to each chain and the param along it.
dist = {}
for name, J in chains.items():
    best = np.full(len(co), np.inf)
    param = np.zeros(len(co))
    for i in range(NB):
        d, t = seg_dist(co, J[i], J[i + 1])
        better = d < best
        best[better] = d[better]
        param[better] = (i + t[better]) / NB
    dist[name] = (best, param)

# Chain radius per joint (vertices nearest that chain within 0.6 m, outside the mouth).
radius = {}
for name, J in chains.items():
    d, t = dist[name]
    rr = []
    for i in range(NB + 1):
        sel = is_main & (d < 0.6) & (np.abs(t * NB - i) < 0.5) & (rxz > 1.2)
        rr.append(min(float(np.percentile(d[sel], 90)) if sel.sum() > 5 else 0.15, 0.6 - 0.085 * i))
    radius[name] = rr
    out('radius', name, np.round(rr, 2).tolist())

# --- ground: the body's base on the floor -----------------------------------------------------------------------
tent_any = np.zeros(len(co), bool)
for name in chains:
    d, t = dist[name]
    lim = np.interp(t * NB, np.arange(NB + 1), radius[name]) * 1.35 + 0.05
    tent_any |= d < lim
base = is_main & ~tent_any & (co[:, 2] < 1.0)
z0 = float(np.percentile(co[base, 2], 0.5))
co[:, 2] -= z0
M[2] -= z0
for name in chains:
    chains[name][:, 2] -= z0
set_verts(obj, co)
out('grounded by', round(z0, 3), 'bounds', co.min(0).round(2), co.max(0).round(2), 'tris', tri_count(obj))

# --- armature ---------------------------------------------------------------------------------------------------
arm = bpy.data.armatures.new('Maw_Rig')
rig = bpy.data.objects.new('Maw_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None, roll=0.0):
    b = eb.new(name)
    b.head, b.tail = Vector(head), Vector(tail)
    b.roll = roll
    if parent:
        b.parent = eb[parent]
    return b


Mv = Vector(M)
BODY = Vector((0, 0.45, 2.1))
bone('Root', (0, 0, 0), (0, 0, 0.6))
bone('Body', BODY, BODY + Vector((0, 0, 1.0)), 'Root')
bone('Mouth', Mv, Mv + Vector((0, -0.6, 0)), 'Root')
bone('Throat', Mv + Vector((0, 0.45, 0)), Mv + Vector((0, -0.05, 0)), 'Root')
bone('GlowOn', Mv + Vector((0, 0.25, 0)), Mv + Vector((0, -0.05, 0)), 'Throat')
bone('GlowOff', Mv + Vector((0, 0.25, 0)), Mv + Vector((0, -0.05, 0)), 'Throat')
bone('Socket_Mouth', Mv + Vector((0, -0.25, 0)), Mv + Vector((0, -0.55, 0)), 'Root')
for name, J in chains.items():
    parent = 'Root'
    for i in range(NB):
        b = bone(f'T{name}_{i + 1}', J[i], J[i + 1], parent)
        b.align_roll(Vector((0, -1, 0)))
        if i:
            b.use_connect = True
        parent = b.name
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones:
    b.use_deform = b.name not in ('Socket_Mouth',)

# --- weights ----------------------------------------------------------------------------------------------------
names = [b.name for b in arm.bones]
W = np.zeros((len(co), len(names)))
col = {n: i for i, n in enumerate(names)}


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


owner = np.full(len(co), '', object)
best_d = np.full(len(co), np.inf)
for name in chains:
    d, t = dist[name]
    lim = np.interp(t * NB, np.arange(NB + 1), radius[name]) * 1.3 + 0.06
    ok = is_main & (d < lim) & (d < best_d) & ((rxz > 1.25) | (t > 0.12)) & (co[:, 1] < -0.6 + 0.0 * t)
    owner[ok] = name
    best_d[ok] = d[ok]
mouth_w = is_main & (owner == '') & (rxz < 1.75) & (co[:, 1] < -0.55)
for v in np.nonzero(is_main)[0]:
    o = owner[v]
    if o:
        d, t = dist[o]
        u = t[v] * NB
        i = min(int(u), NB - 1)
        f = u - i
        # Blend toward the next bone over the outer half of each segment, and from the mouth/body at the root.
        wn = smooth(f, 0.5, 1.0) if i < NB - 1 else 0.0
        root_share = 1 - smooth(u, 0.0, 0.45)
        tw = 1 - root_share
        W[v, col[f'T{o}_{i + 1}']] += tw * (1 - wn)
        if wn:
            W[v, col[f'T{o}_{i + 2}']] += tw * wn
        W[v, col['Mouth']] += root_share
    elif mouth_w[v]:
        m = 1 - smooth(rxz[v], 1.35, 1.75)
        W[v, col['Mouth']] += m
        W[v, col['Body']] += 1 - m
    else:
        b = smooth(co[v, 2], 0.25, 1.4)
        W[v, col['Body']] += b
        W[v, col['Root']] += 1 - b
W[throat_piece] = 0
W[throat_piece, col['GlowOn']] = 1
# Loose pieces (teeth, spikes): rigid copy of the nearest main vertex.
from mathutils.kdtree import KDTree
kd = KDTree(len(main))
for i, v in enumerate(main):
    kd.insert(Vector(co[v]), i)
kd.balance()
for c in comps[2:]:
    centre = co[c].mean(0)
    _, i, _ = kd.find(Vector(centre))
    W[c] = W[main[i]]
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
unweighted = int((W.sum(1) < 0.99).sum())
for n in names:
    obj.vertex_groups.new(name=n)
for j, n in enumerate(names):
    vg = obj.vertex_groups[n]
    idx = np.nonzero(W[:, j] > 1e-4)[0]
    for v in idx:
        vg.add([int(v)], float(W[v, j]), 'REPLACE')
mod = obj.modifiers.new('Armature', 'ARMATURE')
mod.object = rig
obj.parent = rig
counts = {n: int((W[:, col[n]] > 0.5).sum()) for n in names if (W[:, col[n]] > 0.5).sum()}
out('unweighted', unweighted, 'owned', counts)
np.save(os.path.join(HERE, 'work', 'maw_owner.npy'), np.array([o or '-' for o in owner]))

# --- clips ------------------------------------------------------------------------------------------------------
pb = rig.pose.bones
rest = {b.name: b.matrix_local.copy() for b in arm.bones}
chain_dirs = {}
for name, J in chains.items():
    chain_dirs[name] = [Vector(J[i + 1] - J[i]) for i in range(NB)]


def qrot(axis, angle):
    a = Vector(axis)
    if a.length < 1e-6 or abs(angle) < 1e-9:
        return Quaternion()
    return Quaternion(a.normalized(), angle)


def chain_pose(name, curl, sweep, droop, floor=True):
    """World joints and armature matrices for one tentacle. curl/sweep/droop: per bone angles (radians).
    curl bends toward the party (-Y), sweep swings about the forward axis (in the wall plane), droop toward the floor."""
    J = chains[name]
    R = Quaternion()
    p = Vector(J[0])
    mats, pts = [], [p.copy()]
    lift = 0.0
    for i in range(NB):
        d = R @ chain_dirs[name][i]
        q = qrot(d.cross(F), curl[i]) @ qrot(F, sweep[i])
        d2 = q @ d
        q = qrot(d2.cross(Vector((0, 0, -1))), droop[i]) @ q
        Rn = q @ R
        end = p + Rn @ chain_dirs[name][i]
        if floor:
            need = radius[name][i + 1] * 0.9 + 0.04 + (0.22 if i == NB - 1 else 0.0)   # the claw hooks below
            tries = 0
            while end.z < need and tries < 40:
                dd = Rn @ chain_dirs[name][i]
                axis = dd.cross(UP)
                if axis.length < 1e-6:
                    break
                Rn = qrot(axis, 0.05) @ Rn
                end = p + Rn @ chain_dirs[name][i]
                tries += 1
                lift += 0.05
        rr = rest[f'T{name}_{i + 1}']
        m = (Rn.to_matrix().to_4x4() @ rr.to_3x3().to_4x4())
        m.translation = p
        mats.append(m)
        R = Rn
        p = end
        pts.append(p.copy())
    return mats, pts, lift


def set_pose(P):
    """P: dict of bone -> armature-space matrix (bones not given stay at rest relative to their parent)."""
    world = {}
    for b in arm.bones:          # parents come first
        par = b.parent
        local_rest = (rest[par.name].inverted() @ rest[b.name]) if par else rest[b.name]
        if b.name in P:
            m = P[b.name]
            parent_m = world[par.name] if par else Matrix.Identity(4)
            basis = local_rest.inverted() @ parent_m.inverted() @ m
        else:
            basis = pb[b.name].matrix_basis.copy()
            parent_m = world[par.name] if par else Matrix.Identity(4)
            m = parent_m @ local_rest @ basis
        world[b.name] = m
        pb[b.name].matrix_basis = basis


def scl(name, sx, sy, sz, loc=(0, 0, 0)):
    pb[name].matrix_basis = Matrix.Translation(loc) @ Matrix.Diagonal((sx, sy, sz, 1))


def ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keyed(keys, t):
    """keys: [(time, value)], smoothstep between keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / (t1 - t0))
            if isinstance(v0, (tuple, list)):
                return [a + (b - a) * u for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * u
    return keys[-1][1]


TNAMES = list(chains)
PHASE = {n: i * 1.05 for i, n in enumerate(TNAMES)}
SIDE = {n: (1 if chains[n][-1][0] > 0 else -1) for n in TNAMES}
LOW = {n: n.startswith('L') for n in TNAMES}


def heartbeat(t, period=1.5):
    ph = t % period
    return 0.035 * math.exp(-((ph - 0.12) / 0.07) ** 2) + 0.022 * math.exp(-((ph - 0.36) / 0.07) ** 2)


def base_sway(t, T, amp=1.0):
    """Idle tentacle motion: curl/sweep waves travelling to the tip; periodic in T."""
    res = {}
    for n in TNAMES:
        ph = PHASE[n]
        curl = [amp * 0.09 * math.sin(2 * math.pi * t / T + ph - 0.7 * i) * (0.5 + 0.5 * i / NB) for i in range(NB)]
        sweep = [amp * 0.07 * math.sin(2 * math.pi * 2 * t / T + ph * 1.3 - 0.6 * i) * (0.4 + 0.6 * i / NB)
                 for i in range(NB)]
        res[n] = (curl, sweep, [0.0] * NB)
    return res


def pose_frame(body=(1, 1, 1), body_loc=(0, 0, 0), mouth=1.0, throat=(1, 1, 1), throat_loc=(0, 0, 0),
               glow=1.0, tent=None):
    P = {}
    lifts = 0.0
    pts_all = {}
    for n in TNAMES:
        curl, sweep, droop = tent[n]
        mats, pts, lift = chain_pose(n, curl, sweep, droop)
        lifts += lift
        pts_all[n] = pts
        for i, m in enumerate(mats):
            P[f'T{n}_{i + 1}'] = m
    for b in arm.bones:
        pb[b.name].matrix_basis = Matrix.Identity(4)
    scl('Body', body[0], body[1], body[2], body_loc)
    # Mouth bone axis: Y along -world Y; local X ~ world X, local Z ~ world Z: dilate in x/z.
    scl('Mouth', mouth, 1.0, mouth)
    scl('Throat', throat[0], throat[1], throat[2], throat_loc)
    g = max(glow, 0.001)
    scl('GlowOn', g, g, g)
    h = max(1 - glow, 0.001)
    scl('GlowOff', h, h, h)
    set_pose(P)
    return pts_all, lifts


report = {}


def key_action(name, seconds, fn, loop=False):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    frames = int(round(seconds * FPS))
    minz, lift_total = 9.0, 0.0
    for f in range(frames + 1):
        t = f / FPS
        if loop and f == frames:
            t = 0.0
        pts, lift = fn(t)
        lift_total += lift
        minz = min(minz, min(p.z for ps in pts.values() for p in ps))
        for b in pb:
            b.rotation_mode = 'QUATERNION'
            b.keyframe_insert('location', frame=f)
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('scale', frame=f)
    report[name] = {'seconds': frames / FPS, 'frames': frames + 1, 'min_joint_z': round(minz, 3),
                    'floor_lift_rad': round(lift_total, 2)}
    out('clip', name, report[name])
    rig.animation_data.action = None


T_STAND = 3.0


def standing(t):
    hb = heartbeat(t)
    return pose_frame(body=(1 + hb, 1 + hb, 1 + hb * 1.2), mouth=1 + 0.06 * math.sin(2 * math.pi * t / T_STAND),
                      throat=(1, 1 + 0.08 * math.sin(2 * math.pi * t / T_STAND * 2), 1),
                      tent=base_sway(t, T_STAND))


def attack(t):
    # Wind-up (tentacles rear back), lash toward the party at 0.70 s, recover.
    sw = base_sway(t, T_STAND, amp=keyed([(0, 1), (0.3, 0.3), (1.2, 0.3), (1.6, 1)], t))
    curl_amt = keyed([(0, 0), (0.45, -0.32), (0.62, 0.20), (0.72, 0.42), (0.95, 0.30), (1.6, 0)], t)
    tent = {}
    for n in TNAMES:
        c, s_, d = sw[n]
        k = 1.25 if LOW[n] else 1.0
        tent[n] = ([c[i] + curl_amt * k * (0.6 + 0.5 * i / NB) for i in range(NB)], s_,
                   [d[i] + (0.25 * max(curl_amt, 0) if not LOW[n] else 0) for i in range(NB)])
    hb = heartbeat(t)
    lurch = keyed([(0, 0), (0.45, 0.04), (0.72, -0.10), (1.0, -0.05), (1.6, 0)], t)
    return pose_frame(body=(1 + hb, 1 + hb, 1 + hb), body_loc=(0, 0, 0), mouth=keyed(
        [(0, 1), (0.45, 1.1), (0.72, 0.9), (1.6, 1)], t), tent=tent,
        throat_loc=(0, 0, lurch))


def spit(t):
    sw = base_sway(t, T_STAND, amp=0.6)
    back = keyed([(0, 0), (0.4, -0.22), (0.8, -0.12), (1.4, 0)], t)
    tent = {n: ([c + back * (0.5 + 0.5 * i / NB) for i, c in enumerate(sw[n][0])], sw[n][1], sw[n][2])
            for n in TNAMES}
    gape = keyed([(0, 1), (0.45, 1.28), (0.72, 1.22), (0.85, 0.92), (1.4, 1)], t)
    heave = keyed([(0, 0), (0.45, 0.18), (0.72, -0.12), (0.9, 0.0), (1.4, 0)], t)
    b = keyed([(0, 0), (0.5, 0.05), (0.75, -0.04), (1.4, 0)], t)
    return pose_frame(body=(1 + b, 1 - b * 0.5, 1 + b), mouth=gape,
                      throat=(1 + abs(heave), 1 + 2 * abs(heave), 1 + abs(heave)), throat_loc=(0, 0, heave * 1.2),
                      tent=tent)


def hit(t):
    sw = base_sway(t, T_STAND, amp=0.5)
    k = keyed([(0, 0), (0.12, 1), (0.7, 0)], t)
    tent = {n: ([c - 0.22 * k * (0.5 + 0.5 * i / NB) for i, c in enumerate(sw[n][0])],
                [s_ + 0.12 * k * SIDE[n] * math.sin(PHASE[n] + i) for i, s_ in enumerate(sw[n][1])], sw[n][2])
            for n in TNAMES}
    return pose_frame(body=(1 - 0.03 * k, 1 + 0.02 * k, 1 - 0.05 * k), mouth=1 - 0.15 * k, tent=tent)


def fidget(t):
    T = 2.4
    sw = base_sway(t, T_STAND, amp=0.7)
    tent = {}
    for j, n in enumerate(TNAMES):
        w = keyed([(0, 0), (0.25 + 0.25 * j, 0), (0.55 + 0.25 * j, 1), (0.9 + 0.25 * j, 0), (T, 0)], t)
        tent[n] = ([c + 0.35 * w * (0.3 + 0.7 * i / NB) for i, c in enumerate(sw[n][0])], sw[n][1], sw[n][2])
    chew = 1 + 0.08 * math.sin(2 * math.pi * 3 * t / T) * keyed([(0, 0), (0.3, 1), (2.0, 1), (T, 0)], t)
    hb = heartbeat(t, 1.2)
    return pose_frame(body=(1 + hb, 1 + hb, 1 + hb), mouth=chew, tent=tent)


def swallow(t):
    sw = base_sway(t, T_STAND, amp=0.4)
    clench = keyed([(0, 1), (0.3, 0.62), (0.9, 0.6), (1.3, 1.08), (2.0, 1)], t)
    pull = keyed([(0, 0), (0.35, 0.0), (0.7, 0.55), (1.1, 0.2), (2.0, 0)], t)
    squeeze = keyed([(0, 0), (0.6, -0.07), (1.0, 0.06), (1.4, -0.02), (2.0, 0)], t)
    inward = keyed([(0, 0), (0.45, 0.32), (0.9, 0.38), (1.4, 0.05), (2.0, 0)], t)
    tent = {}
    for n in TNAMES:
        c, s_, d = sw[n]
        # Toward the mouth: sweep each tentacle so its tip turns toward the centre (sign by side and height).
        sgn = -SIDE[n] * (1 if chains[n][-1][2] > M[2] else -1)
        tent[n] = ([c[i] + 0.25 * inward * (0.5 + 0.5 * i / NB) for i in range(NB)],
                   [s_[i] + sgn * inward * 0.25 * (0.3 + 0.7 * i / NB) for i in range(NB)], d)
    return pose_frame(body=(1 - squeeze * 0.5, 1 - squeeze * 0.5, 1 + squeeze), mouth=clench,
                      throat=(1 - 0.3 * pull, 1 + 0.4 * pull, 1 - 0.3 * pull), throat_loc=(0, 0, pull * 0.9),
                      tent=tent)


def death_state(t):
    spasm = keyed([(0, 0), (0.15, 1), (0.45, 0.6), (0.8, 0)], t)
    sag = keyed([(0, 0), (0.5, 0.0), (2.2, 1.0), (2.6, 1.0)], t)
    gape = keyed([(0, 1), (0.3, 0.7), (0.9, 1.15), (2.2, 1.32), (2.6, 1.32)], t)
    glow = keyed([(0, 1), (0.5, 1), (1.6, 0.0), (2.6, 0.0)], t)
    tent = {}
    for n in TNAMES:
        f = math.sin(17 * t + PHASE[n] * 2)
        curl = [(-0.3 * spasm + 0.1 * f * spasm) * (0.5 + 0.5 * i / NB) + 0.1 * sag for i in range(NB)]
        sweep = [0.15 * spasm * f * SIDE[n] for i in range(NB)]
        droop = [sag * (0.55 if i == 0 else 0.32) * (1.25 if not LOW[n] else 0.8) for i in range(NB)]
        tent[n] = (curl, sweep, droop)
    return dict(body=(1 + 0.05 * sag + 0.03 * spasm, 1 + 0.03 * sag, 1 - 0.18 * sag + 0.04 * spasm),
                body_loc=(0, 0, 0), mouth=gape, throat=(1, 1 - 0.3 * sag, 1), glow=glow, tent=tent)


def death(t):
    return pose_frame(**death_state(t))


def dead(t):
    return pose_frame(**death_state(2.6))


key_action('Standing', T_STAND, standing, loop=True)
key_action('Attack', 1.6, attack)
key_action('Spit', 1.4, spit)
key_action('Hit', 0.7, hit)
key_action('Fidget', 2.4, fidget)
key_action('Swallow', 2.0, swallow)
key_action('Death', 2.6, death)
key_action('Dead', 1.0, dead)
for b in pb:
    b.matrix_basis = Matrix.Identity(4)
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.render.fps = FPS
info = {'mouth': M.tolist(), 'chains': {n: J.tolist() for n, J in chains.items()}, 'radius': radius,
        'clips': report, 'grounded_by': z0, 'scale': s, 'bones': names}
json.dump(info, open(os.path.join(HERE, 'work', 'maw_rig.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'maw_rig.blend'))
out('saved work/maw_rig.blend')
# Untextured preview GLB with every clip (posed with claude_shared/floor/glb_pose.py outside Blender).
for o in bpy.data.objects:
    o.select_set(o in (obj, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'work', 'maw_preview.glb'), use_selection=True,
                          export_format='GLB', export_yup=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1,
                          export_skins=True, export_all_influences=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
out('preview exported')
