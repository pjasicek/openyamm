"""Bile Bloat: Smart Topology mesh -> game size, floating rig, burst split, weights and procedural clips (30 fps).

Args: <meshy glb> <analyse.json>. Writes work/bloat_rig.blend (mesh 'Bloat', armature 'Bloat_Rig', actions with fake
users), work/bloat_rig.json (joints, groups, clip report) and work/bloat_preview.glb.

Size and frame (analyse.py): total height 1.90 m from the claw tips (z = 0) to the spike tips, front -Y; sac sphere
centre C, radius R; eight tentacles traced from hand-picked claw tips.
Rig (bones):
  Root (floor) > Hover (sac centre; bob, lean, drift; rigid) > Body (sac centre; breathing scale) > Husk (bowl bottom),
  Shard_1..8 (the upper sac in eight sectors), Plate_1..n (each loose chitin plate / bone spike), Socket_Spit (core).
  T<k>_1..4 tentacle chains under Hover (rigid; their roots follow the Body/Husk surface each frame, so no chain bone
  inherits a non-uniform scale and the glTF TRS export stays exact).
Burst split: faces of the upper sac (above C.z - 0.4 R, not on a tentacle) belong to the sector shards, the rest
(bowl and tentacles) to the husk; edges between groups are split (custom normals keep the smooth shading), so the
Death clip can throw the shards and plates apart and shrink them to 1 mm while the husk falls and flattens.
Weights: shards / plates rigid; tentacle k owns vertices near its chain (radius per joint), blending into Husk over
the first 45 % of the chain; other bowl vertices Husk. 0 unweighted.
Clips: Standing 3.0 (bob, breathing, tentacle curl waves), Walking 2.0 / Running 1.2 (drift lean, tentacles trail),
Lash 1.2 (melee: the two long front tentacles wind up and lash ahead, impact 0.55), Squirt 1.1 (ranged: the sac
clenches and squirts from Socket_Spit, release 0.50), Hit 0.6, Fidget 2.4, Death 1.6 (swells, bursts at 0.30 s:
shards and plates fly and shrink away, the husk drops to the floor and flattens, tentacles go limp), Dead 1.0.
Floor rule per tentacle joint every frame (tip >= 0, inner joints >= their radius).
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
from common import HERE, args, out, reset, import_glb, mesh_objects, components, verts, set_verts

FPS = 30
NB = 4
NSHARD = 8
glb, ajson = args()[:2]
A = json.load(open(ajson))
C = np.array(A['sac_centre'])
R = A['sac_radius']
CUT = C[2] - 0.4 * R
UP = Vector((0, 0, 1))
F = Vector((0, -1, 0))

reset()
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
import_glb(glb)
obj = mesh_objects()[0]
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)
obj.parent = None
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = obj.data.name = 'Bloat'
co = verts(obj)
s = A['scale']
co = co * s
co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
co[:, 1] -= (co[:, 1].max() + co[:, 1].min()) / 2
co[:, 2] -= co[:, 2].min()
set_verts(obj, co)
comps = components(obj)
main = comps[0]
is_main = np.zeros(len(co), bool)
is_main[main] = True
chains = {f'T{k + 1}': np.array(ch['joints']) for k, ch in enumerate(A['chains'])}
TN = list(chains)


def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t


dist = {}
for n_, J in chains.items():
    best = np.full(len(co), np.inf)
    param = np.zeros(len(co))
    for i in range(NB):
        d, t = seg_dist(co, J[i], J[i + 1])
        b = d < best
        best[b] = d[b]
        param[b] = (i + t[b]) / NB
    dist[n_] = (best, param)
dsac = np.linalg.norm(co - C, axis=1)
radius = {}
for n_, J in chains.items():
    d, t = dist[n_]
    rr = []
    for i in range(NB + 1):
        sel = is_main & (d < 0.16) & (np.abs(t * NB - i) < 0.5) & (dsac > 1.04 * R)
        rr.append(float(np.clip(np.percentile(d[sel], 90), 0.025, 0.09)) if sel.sum() > 5 else 0.05)
    radius[n_] = rr
owner = np.full(len(co), '', object)
best_d = np.full(len(co), np.inf)
for n_ in TN:
    d, t = dist[n_]
    lim = np.interp(t * NB, np.arange(NB + 1), radius[n_]) * 1.35 + 0.03
    ok = is_main & (d < lim) & (d < best_d) & ((dsac > 0.98 * R) | (t > 0.2))
    owner[ok] = n_
    best_d[ok] = d[ok]
out('owned', {n_: int((owner == n_).sum()) for n_ in TN}, 'radius', {n_: np.round(radius[n_], 3).tolist() for n_ in TN})

# --- burst split ---------------------------------------------------------------------------------------------------
me = obj.data
me.update()
vnorm = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get('normal', vnorm)
vnorm = vnorm.reshape(-1, 3)
front_az = -90.0
bm = bmesh.new()
bm.from_mesh(me)
orig = bm.verts.layers.int.new('orig')
bm.verts.ensure_lookup_table()
for v in bm.verts:
    v[orig] = v.index
group = {}
for f in bm.faces:
    idx = [v.index for v in f.verts]
    if not is_main[idx[0]]:
        group[f.index] = -1                                   # loose plate / spike: its own bone, no split
        continue
    cen = co[idx].mean(0)
    if cen[2] < CUT or any(owner[i] for i in idx):
        group[f.index] = 0
    else:
        az = math.degrees(math.atan2(cen[1] - C[1], cen[0] - C[0]))
        group[f.index] = 1 + int(((az - front_az + 360 + 180 / NSHARD) % 360) // (360 / NSHARD))
gl = bm.faces.layers.int.new('grp')
for f in bm.faces:
    f[gl] = group[f.index]
cut_edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0][gl] != e.link_faces[1][gl]]
bmesh.ops.split_edges(bm, edges=cut_edges)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
vgroup = np.full(len(bm.verts), -2)
for f in bm.faces:
    for v in f.verts:
        vgroup[v.index] = f[gl]
vorig = np.array([v[orig] for v in bm.verts])
bm.to_mesh(me)
me.update()
bm.free()
co = verts(obj)
me.normals_split_custom_set_from_vertices([tuple(vnorm[o]) for o in vorig])
out('split edges', len(cut_edges), 'verts', len(co), 'groups', {int(g): int((vgroup == g).sum()) for g in np.unique(vgroup)})
owner = owner[vorig]
is_main = is_main[vorig]
for n_ in TN:
    dist[n_] = (dist[n_][0][vorig], dist[n_][1][vorig])
# Loose pieces after the split (plates, spikes): components of the non-main vertices.
loose_comps = [np.array(c) for c in components(obj) if not is_main[c[0]]]
out('loose pieces', len(loose_comps))

# --- armature ------------------------------------------------------------------------------------------------------
arm = bpy.data.armatures.new('Bloat_Rig')
rig = bpy.data.objects.new('Bloat_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None):
    b = eb.new(name)
    b.head, b.tail = Vector(head), Vector(tail)
    b.roll = 0.0
    if parent:
        b.parent = eb[parent]
    return b


Cv = Vector(C)
bone('Root', (0, 0, 0), (0, 0, 0.4))
bone('Hover', Cv, Cv + Vector((0, 0, 0.4)), 'Root')
bone('Body', Cv, Cv + Vector((0, 0, 0.35)), 'Hover')
BOWL = Cv - Vector((0, 0, R))
bone('Husk', BOWL, BOWL + Vector((0, 0, 0.3)), 'Body')
shard_centres = {}
for k in range(1, NSHARD + 1):
    sel = vgroup == k
    p = Vector(co[sel].mean(0)) if sel.any() else Cv
    shard_centres[k] = np.array(p)
    bone(f'Shard_{k}', p, p + (p - Cv).normalized() * 0.15, 'Body')
plate_centres = []
for k, c in enumerate(loose_comps):
    p = Vector(co[c].mean(0))
    plate_centres.append(np.array(p))
    bone(f'Plate_{k + 1}', p, p + (p - Cv).normalized() * 0.1, 'Body')
SPIT = Cv + Vector((0, -R * 1.02, -0.1 * R))
bone('Socket_Spit', SPIT, SPIT + Vector((0, -0.2, 0)), 'Body')
for n_, J in chains.items():
    parent = 'Hover'
    for i in range(NB):
        b = bone(f'{n_}_{i + 1}', J[i], J[i + 1], parent)
        b.align_roll(Vector((0, -1, 0)))
        if i:
            b.use_connect = True
        parent = b.name
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones:
    b.use_deform = b.name not in ('Root', 'Hover', 'Socket_Spit')

# --- weights -------------------------------------------------------------------------------------------------------
names = [b.name for b in arm.bones]
col = {n_: i for i, n_ in enumerate(names)}
W = np.zeros((len(co), len(names)))


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


for v in range(len(co)):
    g = vgroup[v]
    if g >= 1:
        W[v, col[f'Shard_{g}']] = 1
    elif g == 0:
        o = owner[v]
        if o:
            d, t = dist[o]
            u = t[v] * NB
            i = min(int(u), NB - 1)
            f = u - i
            wn = smooth(f, 0.5, 1.0) if i < NB - 1 else 0.0
            root_share = 1 - smooth(u, 0.0, 0.8)
            tw = 1 - root_share
            W[v, col[f'{o}_{i + 1}']] += tw * (1 - wn)
            if wn:
                W[v, col[f'{o}_{i + 2}']] += tw * wn
            W[v, col['Husk']] += root_share
        else:
            W[v, col['Husk']] = 1
for k, c in enumerate(loose_comps):
    W[c] = 0
    W[c, col[f'Plate_{k + 1}']] = 1
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
unweighted = int((W.sum(1) < 0.99).sum())
for n_ in names:
    obj.vertex_groups.new(name=n_)
for j, n_ in enumerate(names):
    vg = obj.vertex_groups[n_]
    for v in np.nonzero(W[:, j] > 1e-4)[0]:
        vg.add([int(v)], float(W[v, j]), 'REPLACE')
mod = obj.modifiers.new('Armature', 'ARMATURE')
mod.object = rig
obj.parent = rig
out('unweighted', unweighted, 'bones', len(names))

# --- posing helpers ------------------------------------------------------------------------------------------------
pb = rig.pose.bones
for b in pb:
    b.rotation_mode = 'QUATERNION'
rest = {b.name: b.matrix_local.copy() for b in arm.bones}
chain_dirs = {n_: [Vector(J[i + 1] - J[i]) for i in range(NB)] for n_, J in chains.items()}
OUTW = {}
for n_, J in chains.items():
    o = Vector((J[NB][0] - C[0], J[NB][1] - C[1], 0))
    OUTW[n_] = o.normalized() if o.length > 1e-6 else Vector((1, 0, 0))
LONG = sorted(TN, key=lambda n_: chains[n_][NB][2])[:2]          # the two floor-length tentacles
FRONT = sorted(TN, key=lambda n_: chains[n_][NB][1])[:2]     # the lash tentacles (most forward tips)


def qrot(axis, angle):
    a = Vector(axis)
    if a.length < 1e-6 or abs(angle) < 1e-9:
        return Quaternion()
    return Quaternion(a.normalized(), angle)


def world_of(name):
    """Armature-space matrix of a bone from the current bases (parents first)."""
    chain = []
    b = arm.bones[name]
    while b:
        chain.append(b)
        b = b.parent
    m = Matrix.Identity(4)
    for b in reversed(chain):
        local_rest = (rest[b.parent.name].inverted() @ rest[b.name]) if b.parent else rest[b.name]
        m = m @ local_rest @ pb[b.name].matrix_basis
    return m


def chain_pose(n_, rots, root_m, tip_floor=0.0):
    """rots[i]: world quaternion applied at joint i (cumulative). The root follows root_m (Husk's posed matrix)."""
    J = chains[n_]
    p = root_m @ (rest['Husk'].inverted() @ Vector(J[0]))
    R0 = Quaternion()
    mats, pts = [], [p.copy()]
    for i in range(NB):
        Rn = rots[i] @ R0
        d = chain_dirs[n_][i]
        end = p + Rn @ d
        need = (tip_floor if i == NB - 1 else radius[n_][i + 1] * 0.9 + 0.01)
        tries = 0
        while end.z < need and tries < 60:
            dd = Rn @ d
            axis = dd.cross(UP)
            if axis.length < 1e-6:
                axis = Vector((1, 0, 0))
            Rn = qrot(axis, 0.04) @ Rn
            end = p + Rn @ d
            tries += 1
        rr = rest[f'{n_}_{i + 1}']
        m = Rn.to_matrix().to_4x4() @ rr.to_3x3().to_4x4()
        m.translation = p
        mats.append(m)
        R0 = Rn
        p = end
        pts.append(p.copy())
    return mats, pts


def set_chains(P):
    world = {}
    for b in arm.bones:
        par = b.parent
        local_rest = (rest[par.name].inverted() @ rest[b.name]) if par else rest[b.name]
        parent_m = world[par.name] if par else Matrix.Identity(4)
        if b.name in P:
            m = P[b.name]
            pb[b.name].matrix_basis = local_rest.inverted() @ parent_m.inverted() @ m
        else:
            m = parent_m @ local_rest @ pb[b.name].matrix_basis
        world[b.name] = m


def trs(loc=(0, 0, 0), rot=None, scale=(1, 1, 1)):
    q = rot if rot is not None else Quaternion()
    return Matrix.Translation(Vector(loc)) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))


def wb(name, M):
    """A world-axes delta about the bone's head -> the bone's basis (conjugated by its rest rotation)."""
    Rr = rest[name].to_3x3().to_4x4()
    return Rr.inverted() @ M @ Rr


def bend(n_, curl=0.0, side=0.0, fwd=0.0):
    """Per-joint world rotations: curl bends the chain outward (+) / inward (-) about its tangent axis, side about
    the outward axis, fwd swings toward the front (-Y, +) about world X."""
    out_ = OUTW[n_]
    tang = UP.cross(out_)
    return qrot(tang, -curl) @ qrot(out_, side) @ qrot(Vector((1, 0, 0)), -fwd)


def pose(hover_loc=(0, 0, 0), hover_rot=None, body=(1, 1, 1), husk=None, shards=None, plates=None,
         tent=None, spit=1.0):
    for b in pb:
        b.matrix_basis = Matrix.Identity(4)
    pb['Hover'].matrix_basis = wb('Hover', trs(hover_loc, hover_rot))
    pb['Body'].matrix_basis = wb('Body', trs(scale=body))
    if husk:
        pb['Husk'].matrix_basis = wb('Husk', trs(*husk))
    for k, m in (shards or {}).items():
        pb[f'Shard_{k}'].matrix_basis = wb(f'Shard_{k}', m)
    for k, m in (plates or {}).items():
        pb[f'Plate_{k}'].matrix_basis = wb(f'Plate_{k}', m)
    pb['Socket_Spit'].matrix_basis = trs(scale=(spit, spit, spit))
    root_m = world_of('Husk')
    P, pts_all = {}, {}
    for n_ in TN:
        rots, floor = tent[n_] if isinstance(tent[n_], tuple) else (tent[n_], 0.0)
        mats, pts = chain_pose(n_, rots, root_m, floor)
        pts_all[n_] = pts
        for i, m in enumerate(mats):
            P[f'{n_}_{i + 1}'] = m
    set_chains(P)
    return pts_all


def ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keyed(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / (t1 - t0))
            if isinstance(v0, (tuple, list)):
                return [a + (b - a) * u for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * u
    return keys[-1][1]


PH = {n_: k * 0.83 for k, n_ in enumerate(TN)}


def waves(t, T, amp=1.0, trail=0.0, extra=None):
    res = {}
    for n_ in TN:
        rots = []
        for i in range(NB):
            w = (0.4 + 0.6 * i / NB)
            curl = amp * 0.16 * math.sin(2 * math.pi * t / T + PH[n_] - 0.8 * i) * w
            side = amp * 0.10 * math.sin(2 * math.pi * 2 * t / T + PH[n_] * 1.3 - 0.7 * i) * w
            fwd = -trail * (0.10 + 0.08 * i)
            if extra and n_ in extra:
                c2, s2, f2 = extra[n_](i)
                curl, side, fwd = curl + c2, side + s2, fwd + f2
            rots.append(bend(n_, curl, side, fwd))
        res[n_] = rots
    return res


report = {}


def key_action(name, seconds, fn, loop=False, living=True):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = act
    frames = int(round(seconds * FPS))
    minz = 9.0
    for f in range(frames + 1):
        t = f / FPS
        if loop and f == frames:
            t = 0.0
        pts = fn(t)
        minz = min(minz, min(p.z for ps in pts.values() for p in ps))
        for b in pb:
            b.keyframe_insert('location', frame=f)
            b.keyframe_insert('rotation_quaternion', frame=f)
            b.keyframe_insert('scale', frame=f)
    report[name] = {'seconds': frames / FPS, 'frames': frames + 1, 'min_joint_z': round(minz, 3)}
    out('clip', name, report[name])
    rig.animation_data.action = None


def breath(t, T, amp=0.035):
    a = math.sin(2 * math.pi * t / T)
    b = math.sin(2 * math.pi * t / T - 0.9)
    return (1 + amp * a, 1 + amp * a, 1 + amp * 1.3 * b)


def bob(t, T, amp=0.045):
    return (0.0, 0.0, amp * (math.sin(2 * math.pi * t / T) - 1))      # never above the rest height


def standing(t):
    T = 3.0
    rot = qrot((1, 0, 0), 0.04 * math.sin(2 * math.pi * t / T + 0.6)) @ qrot((0, 1, 0), 0.035 * math.sin(2 * math.pi * t / T * 2))
    return pose(hover_loc=bob(t, T), hover_rot=rot, body=breath(t, T), tent=waves(t, T))


def drift(T, lean, amp):
    def fn(t):
        rot = qrot((1, 0, 0), -lean + 0.03 * math.sin(2 * math.pi * t / T)) @ qrot((0, 1, 0), 0.05 * math.sin(2 * math.pi * t / T))
        return pose(hover_loc=bob(t, T, 0.035), hover_rot=rot, body=breath(t, T, 0.03),
                    tent=waves(t, T, amp=amp, trail=1.0))
    return fn


def lash(t):
    # Wind up 0-0.40 (sac rears back, front tentacles curl up and back), lash 0.40-0.55 (impact), recover.
    rear = keyed([(0, 0), (0.35, 1), (0.48, -0.6), (0.62, -0.7), (1.2, 0)], t)
    hover = (0, 0.12 * rear, 0.03 * abs(rear) - 0.03)
    rot = qrot((1, 0, 0), 0.22 * rear)

    def front(i):
        w = (0.5 + 0.5 * i / NB)
        return (0.0, 0.0, -0.55 * rear * w * (1.6 if i > 1 else 1.0))
    extra = {n_: front for n_ in FRONT}
    return pose(hover_loc=hover, hover_rot=rot, body=breath(t, 1.2, 0.02), tent=waves(t, 1.2, amp=0.6, extra=extra))


def squirt(t):
    # Gather 0-0.40 (sac draws in, tilts the core up toward the party), clench and squirt at 0.50, relax.
    g = keyed([(0, 0), (0.40, 1), (0.50, -1), (0.70, -0.4), (1.1, 0)], t)
    body = (1 + 0.05 * g, 1 + 0.05 * g, 1 + 0.05 * g) if g > 0 else (1 + 0.06 * g, 1 - 0.09 * g, 1 + 0.05 * g)
    rot = qrot((1, 0, 0), 0.14 * keyed([(0, 0), (0.4, 1), (0.7, 1), (1.1, 0)], t))
    hover = (0, 0.06 * max(-g, 0), -0.02)
    curl = keyed([(0, 0), (0.45, -0.25), (0.52, 0.35), (1.1, 0)], t)
    extra = {n_: (lambda i, c=curl: (c * (0.5 + 0.5 * i / NB), 0.0, 0.0)) for n_ in TN}
    return pose(hover_loc=hover, hover_rot=rot, body=body, tent=waves(t, 1.1, amp=0.5, extra=extra),
                spit=1.0)


def hit(t):
    j = keyed([(0, 0), (0.08, 1), (0.3, -0.25), (0.6, 0)], t)
    rot = qrot((1, 0, 0), 0.20 * j) @ qrot((0, 1, 0), -0.08 * j)
    wob = 0.05 * j * math.sin(t * 40)
    extra = {n_: (lambda i, jj=j: (0.35 * jj * (0.5 + 0.5 * i / NB), 0.0, -0.25 * jj)) for n_ in TN}
    return pose(hover_loc=(0, 0.10 * j, -0.01 - 0.02 * abs(j)), hover_rot=rot,
                body=(1 + wob, 1 - wob, 1 - 0.04 * j), tent=waves(t, 0.6, amp=0.7, extra=extra))


def fidget(t):
    T = 2.4
    big = math.sin(math.pi * t / T) ** 2
    rot = qrot((0, 0, 1), 0.26 * math.sin(2 * math.pi * t / T)) @ qrot((1, 0, 0), 0.05 * big)
    seq = {n_: (lambda i, k=k: (-0.55 * math.exp(-((t - 0.3 - 0.22 * k) / 0.22) ** 2) * (0.4 + 0.6 * i / NB),
                                0.0, 0.0)) for k, n_ in enumerate(TN)}
    return pose(hover_loc=bob(t, T, 0.04), hover_rot=rot, body=(1 + 0.07 * big, 1 + 0.07 * big, 1 + 0.09 * big),
                tent=waves(t, T, amp=0.5, extra=seq))


BURST = 0.30
rng = np.random.default_rng(7)
shard_spin = {k: (Vector(rng.normal(size=3)).normalized(), rng.uniform(2.0, 4.0)) for k in range(1, NSHARD + 1)}
plate_spin = {k + 1: (Vector(rng.normal(size=3)).normalized(), rng.uniform(3.0, 6.0)) for k in range(len(plate_centres))}
plate_speed = {k + 1: rng.uniform(1.6, 2.6) for k in range(len(plate_centres))}


def fly(centre, t0, t, speed, up, axis, turns, shrink_end):
    """Basis of a piece thrown from the burst: out from the sac centre, up, gravity; spins; shrinks to 1 mm."""
    u = max(t - t0, 0.0)
    out_ = Vector(centre - C)
    out_.z = max(out_.z, 0.0)
    out_ = out_.normalized() if out_.length > 1e-6 else UP
    disp = out_ * speed * u + UP * (up * u - 4.9 * u * u)
    disp.z = max(disp.z, 0.04 - float(centre[2]))             # pieces land on the floor, never under it
    sc = max(1 - ss(u / max(shrink_end - t0, 1e-3)), 0.001)
    q = qrot(axis, turns * u)
    return Matrix.Translation(disp) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((sc, sc, sc, 1))


def death_pose(t):
    if t < BURST:
        sw = 1 + 0.28 * ss(t / BURST) + 0.02 * math.sin(t * 110) * ss(t / BURST)
        body = (sw, sw, sw)
        shards = plates = None
        splay = 0.5 * ss(t / BURST)
        extra = {n_: (lambda i, sp=splay: (sp * (0.5 + 0.5 * i / NB), 0.0, 0.0)) for n_ in TN}
        return pose(hover_loc=(0, 0, -0.02), body=body, tent=waves(t, 1.0, amp=0.8, extra=extra))
    u = t - BURST
    sw = 1.28 - 0.28 * ss(u / 0.15)
    body = (sw, sw, sw)
    shards = {k: fly(shard_centres[k], BURST, t, 1.5, 1.2, *shard_spin[k], BURST + 0.55) for k in shard_centres}
    plates = {k: fly(plate_centres[k - 1], BURST, t, plate_speed[k], 2.0, *plate_spin[k], BURST + 0.75)
              for k in plate_spin}
    # Husk: falls to the floor (bowl bottom at z 0.04) and flattens (z 0.35), with a small settle.
    fall = ss(u / 0.42)
    drop = -(BOWL.z - 0.04) * fall + 0.03 * math.sin(min(u / 0.42, 1.0) * math.pi) * (1 - fall)
    flat = 1 - 0.5 * fall
    wide = 1 + 0.12 * fall
    husk = ((0, 0, drop / sw), None, (wide, wide, flat))
    limp = ss(u / 0.6)
    extra = {n_: (lambda i, l=limp: (0.9 * l * (0.3 + 0.7 * i / NB), 0.0, 0.0)) for n_ in TN}
    tent = waves(t, 1.0, amp=0.8 * (1 - limp), extra=extra)
    tent = {n_: (r, 0.0) for n_, r in tent.items()}
    return pose(hover_loc=(0, 0, -0.02 * (1 - fall)), body=body, husk=husk, shards=shards, plates=plates, tent=tent,
                spit=0.001)


key_action('Standing', 3.0, standing, loop=True)
key_action('Walking', 2.0, drift(2.0, 0.20, 0.8), loop=True)
key_action('Running', 1.2, drift(1.2, 0.30, 1.0), loop=True)
key_action('Lash', 1.2, lash)
key_action('Squirt', 1.1, squirt)
key_action('Hit', 0.6, hit)
key_action('Fidget', 2.4, fidget)
key_action('Death', 1.6, death_pose, living=False)
key_action('Dead', 1.0, lambda t: death_pose(1.6), living=False)
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.render.fps = FPS
bpy.context.scene.frame_set(0)
info = {'scale': s, 'C': C.tolist(), 'R': R, 'cut': CUT, 'chains': {n_: chains[n_].tolist() for n_ in TN},
        'radius': radius, 'long': LONG, 'front': FRONT, 'plates': len(plate_centres), 'clips': report,
        'unweighted': unweighted, 'tris': sum(len(p.vertices) - 2 for p in me.polygons)}
json.dump(info, open(os.path.join(HERE, 'work', 'bloat_rig.json'), 'w'), indent=1, default=float)
np.save(os.path.join(HERE, 'work', 'bloat_vgroup.npy'), vgroup)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'bloat_rig.blend'))
for o in bpy.data.objects:
    o.select_set(o in (obj, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'work', 'bloat_preview.glb'), use_selection=True,
                          export_format='GLB', export_animations=True, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_skins=True, export_materials='NONE')
out('saved', 'tris', info['tris'], 'long', LONG, 'front', FRONT)
