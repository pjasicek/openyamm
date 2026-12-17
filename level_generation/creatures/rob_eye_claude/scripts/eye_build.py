"""Eye step 1 (Blender): the base mm9_eye LOD0 (rest pose) loses its eight thin spider legs (faces whose vertices carry
more than half their weight on the leg chains) and gains eight thick hanging tentacles (ORCHESTRATOR.md section 5,
TIERS.md): tapered tubes from a ring under the brain, hanging down with an outward splay and an outward curl at the
tip, sized from the masters (length ~1.45 x the brain's height). Each tentacle gets a chain of NB bones along its
centreline (Tent<k>_1.. under Box01) with weights blended along the chain (the root ring partly on Box01). The body
and tentacles are one mesh 'Body' with one atlas (uv_atlas). Saves the blend, the static upload and the skinned GLB.
Blender coordinates: +X the figure's left, -Y front, +Z up (glTF (x, y, z) = Blender (x, z, -y)).
Usage: run_creature_blender.sh ... eye_build.py <base glb> <out blend> <upload glb> <skinned glb> <report json>
       [key=value: length, splay, r0, sides, rings, bones, ring_rx, ring_ry]"""
import bpy
import bmesh
import sys
import os
import json
import math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas

args = sys.argv[sys.argv.index('--') + 1:]
BASE, OUT, UPLOAD, SKINNED, REPORT = args[:5]
opt = dict(a.split('=', 1) for a in args[5:])
LENGTH = float(opt.get('length', 1.2))      # metres, mean tentacle length (masters: ~1.75 x the brain's height)
SPLAY = float(opt.get('splay', 0.40))       # outward offset of the tip (m)
CURL = float(opt.get('curl', 0.12))         # extra outward curl over the last fifth (m)
R0 = float(opt.get('r0', 0.055))            # root radius (m)
SIDES = int(opt.get('sides', 10))
RINGS = int(opt.get('rings', 18))
NB = int(opt.get('bones', 5))
RING_RX = float(opt.get('ring_rx', 0.19))   # root ring half-width (x)
RING_RY = float(opt.get('ring_ry', 0.21))   # root ring half-depth (Blender y)
LEGS = [['Box15', 'Box22', 'Box23', 'Box24'], ['Box28', 'Box25', 'Box26', 'Box27'],
        ['Box29', 'Box30', 'Box31', 'Box32'], ['Box33', 'Box34', 'Box35', 'Box36'],
        ['Box37', 'Box38', 'Box39', 'Box40', 'Box41'], ['Box42', 'Box43', 'Box44', 'Box45', 'Box46'],
        ['Box48', 'Box49', 'Box50', 'Box51'], ['Box52', 'Box53', 'Box54', 'Box55']]
LEG_BONES = {b for chain in LEGS for b in chain}
report = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=BASE)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
body = next(o for o in meshes if o.data.name == 'Eye')
for o in meshes:
    if o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'
body.data.name = 'Body'
assert np.allclose(np.array(body.matrix_world), np.eye(4), atol=1e-6)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
legw = np.zeros(len(me.vertices))
brainw = np.zeros(len(me.vertices))
for v in me.vertices:
    for e in v.groups:
        if gname[e.group] in LEG_BONES:
            legw[v.index] += e.weight
        if gname[e.group] == 'Box01':
            brainw[v.index] += e.weight
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
# whole islands that are mostly leg (the legs are separate pieces with roots partly on the brain), plus any face fully
# on the legs elsewhere
bm.faces.index_update()
seen = set()
kill = []
for f0 in bm.faces:
    if f0.index in seen:
        continue
    isl, stack = [], [f0]
    seen.add(f0.index)
    while stack:
        f = stack.pop()
        isl.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.index not in seen:
                    seen.add(g.index)
                    stack.append(g)
    vs = {v.index for f in isl for v in f.verts}
    share = float(np.mean([legw[i] for i in vs]))
    if share > 0.3:
        kill.extend(isl)
        print('LEGS island', len(isl), 'faces, leg share', round(share, 2))
    else:
        kill.extend(f for f in isl if all(legw[v.index] > 0.5 for v in f.verts))
bmesh.ops.delete(bm, geom=kill, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(me)
bm.free()
print('LEGS deleted faces', len(kill), 'loose verts', len(loose), 'left verts', len(me.vertices))
report['legs_deleted_faces'] = len(kill)

# brain underside: vertices mostly on Box01
co = np.array([tuple(v.co) for v in me.vertices])
bw = np.zeros(len(me.vertices))
for v in me.vertices:
    for e in v.groups:
        if gname.get(e.group) == 'Box01':
            bw[v.index] += e.weight
brain = co[bw > 0.6]
cx, cy = 0.0, float(0.5 * (brain[:, 1].min() + brain[:, 1].max()))
bottom = float(brain[:, 2].min())
print('BRAIN y', brain[:, 1].min(), brain[:, 1].max(), 'z', bottom, brain[:, 2].max(), 'centre y', cy)
report['brain'] = dict(cy=cy, bottom=bottom, top=float(brain[:, 2].max()))


def underside(x, y):
    """Lowest brain vertex height near (x, y)."""
    d = np.hypot(brain[:, 0] - x, brain[:, 1] - y)
    near = brain[d < 0.06]
    if not len(near):
        near = brain[np.argsort(d)[:8]]
    return float(near[:, 2].min())


# ---- tentacles
rng = np.random.default_rng(7)
tent = bmesh.new()
groups = {}          # vertex index -> [(group name, weight)]
chains = []
for k in range(8):
    az = math.radians(22.5 + 45 * k)
    dx, dy = math.sin(az), -math.cos(az)            # k = 0 is front-left of centre (front = -y)
    rx, ry = cx + RING_RX * dx, cy + RING_RY * dy
    rz = underside(rx, ry) + 0.035                    # sunk into the underside
    L = LENGTH * (0.92 + 0.16 * rng.random())
    phase = rng.random() * 2 * math.pi

    def centre(t):
        s = t * L
        out = SPLAY * t ** 1.3 + CURL * max(0.0, (t - 0.8) / 0.2) ** 2
        wob = 0.03 * math.sin(2.2 * math.pi * t + phase)
        return np.array([rx + dx * out - dy * wob, ry + dy * out + dx * wob, rz - s * (1 - 0.15 * t ** 3)])
    ts = np.linspace(0, 1, RINGS + 1)
    C = np.array([centre(t) for t in ts])
    rings = []
    for i, t in enumerate(ts):
        tang = C[min(i + 1, RINGS)] - C[max(i - 1, 0)]
        tang /= np.linalg.norm(tang)
        ref = np.array([dx, dy, 0.0])
        n1 = np.cross(tang, ref)
        n1 /= np.linalg.norm(n1)
        n2 = np.cross(tang, n1)
        r = R0 * (1 - t) ** 0.85 + 0.004
        ring = []
        for j in range(SIDES):
            a = 2 * math.pi * j / SIDES
            p = C[i] + r * (math.cos(a) * n1 + math.sin(a) * n2)
            ring.append(tent.verts.new(Vector(p)))
        rings.append(ring)
    tip = tent.verts.new(Vector(C[-1] + (C[-1] - C[-2]) * 0.6))
    for i in range(RINGS):
        for j in range(SIDES):
            a, b = rings[i][j], rings[i][(j + 1) % SIDES]
            c, d = rings[i + 1][(j + 1) % SIDES], rings[i + 1][j]
            tent.faces.new((a, b, c, d))
    for j in range(SIDES):
        tent.faces.new((rings[-1][j], rings[-1][(j + 1) % SIDES], tip))
    # bones: NB segments along the centreline
    jt = np.linspace(0, 1, NB + 1)
    joints = [centre(t) for t in jt]
    chains.append(joints)
    names = [f'Tent{k + 1}_{b + 1}' for b in range(NB)]
    tent.verts.index_update()
    for i, t in enumerate(list(ts) + [1.0]):
        verts = rings[i] if i <= RINGS else [tip]
        # piecewise-linear blend between bone centres (bone b covers [jt[b], jt[b+1]])
        u = min(t, 0.9999) * NB
        b = int(u)
        f = u - b
        w = {}
        if f < 0.5 and b > 0:
            w[names[b]] = 0.5 + f
            w[names[b - 1]] = 0.5 - f
        elif f >= 0.5 and b < NB - 1:
            w[names[b]] = 1.5 - f
            w[names[b + 1]] = f - 0.5
        else:
            w[names[b]] = 1.0
        if t < 0.06:                                  # root ring partly on the brain
            s = t / 0.06
            w = {n: x * s for n, x in w.items()}
            w['Box01'] = 1 - s
        for v in verts:
            groups[v] = list(w.items())
bmesh.ops.recalc_face_normals(tent, faces=tent.faces)
tent.verts.index_update()
by_index = {v.index: groups[v] for v in tent.verts}
tobj_me = bpy.data.meshes.new('Tentacles')
tent.to_mesh(tobj_me)
tent.free()
tobj = bpy.data.objects.new('Tentacles', tobj_me)
bpy.context.scene.collection.objects.link(tobj)
allnames = {n for vals in by_index.values() for n, _ in vals}
for n in sorted(allnames):
    tobj.vertex_groups.new(name=n)
for idx, vals in by_index.items():
    for n, w in vals:
        tobj.vertex_groups[n].add([idx], float(w), 'REPLACE')
print('TENTACLES faces', len(tobj_me.polygons), 'verts', len(tobj_me.vertices))
report['tentacle_chains'] = [[list(map(float, p)) for p in c] for c in chains]

# ---- bones
bpy.context.view_layer.objects.active = arm
for o in bpy.data.objects:
    o.select_set(o == arm)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
inv = arm.matrix_world.inverted()
for k, joints in enumerate(chains):
    parent = eb['Box01']
    for b in range(NB):
        e = eb.new(f'Tent{k + 1}_{b + 1}')
        e.head = inv @ Vector(joints[b])
        e.tail = inv @ Vector(joints[b + 1])
        e.roll = 0.0
        e.parent = parent
        e.use_connect = b > 0
        e.use_deform = True
        parent = e
bpy.ops.object.mode_set(mode='OBJECT')

# ---- join into the body
for o in bpy.data.objects:
    o.select_set(o in (body, tobj))
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
me = body.data
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.normal_update()
bm.to_mesh(me)
bm.free()
print('JOINED tris', len(me.polygons), 'verts', len(me.vertices))
report['tris'] = len(me.polygons)
r = uv_atlas.unwrap(body)
report['uv'] = {k: v for k, v in r.items() if k != 'seam_log'}
print('UV', json.dumps(report['uv'], default=float)[:500])
json.dump(report, open(REPORT, 'w'), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=OUT)

dup = body.copy()
dup.data = body.data.copy()
dup.modifiers.clear()
dup.parent = None
dup.matrix_world = body.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for x in bpy.data.objects:
    x.select_set(x == dup)
bpy.context.view_layer.objects.active = dup
os.makedirs(os.path.dirname(UPLOAD), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=UPLOAD, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
bpy.data.objects.remove(dup, do_unlink=True)
for x in bpy.data.objects:
    x.select_set(x in (body, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=SKINNED, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True)
print('SAVED', OUT, UPLOAD, SKINNED)
