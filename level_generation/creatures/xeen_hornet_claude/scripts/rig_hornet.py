"""Hell Hornet exoskeleton rig (quadruped playbook: flyers, segmented creatures, floating heads).

Smart Topology returned 47 closed pieces: head (0), thorax (1), abdomen (10), eyes (11, 12), mandibles (16, 17),
proboscis (15), the two wings (13, 14, flat in the frontal plane), 28 antenna beads, and EIGHT legs (2-9) with a
separate claw each. Darkside image 20 has six legs (three a side), so the innermost hanging pair (pieces 4 and 9, with
their claws 34 and 24) is deleted. Each leg is one bulbous piece: two bones (Femur, Tibia) with a short weight blend at
the constriction nearest the middle, and the claw on its own bone (Tarsus). Every other piece binds 100 % to one bone.

Bones (forward -Y, L = +X): Body (hover root, thorax) > Head > Proboscis, AntL1-3, AntR1-3; Body > Abdomen;
Body > WingL, WingR (hinge at the root); Body > Femur_k > Tibia_k > Tarsus_k (k = L1 front raised, L2 middle,
L3 hind; R mirrored).

Then collapse decimation per piece class (weights follow), triangulation, uv_atlas.unwrap (head pieces 1.5x denser,
cut_closed) and the static Meshy upload texturing/hornet_upload.glb. Writes work/hornet_rig.blend and
work/hornet_rig.json. `tree` argument: rig only (no reduction, UVs or upload). Refuses to overwrite an existing
upload (a paint belongs to it)."""
import bpy, os, sys, json, math, bmesh
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
DRY = 'tree' in sys.argv
UPLOAD = os.path.join(HERE, 'texturing', 'hornet_upload.glb')
if not DRY and os.path.exists(UPLOAD):
    raise SystemExit('texturing/hornet_upload.glb exists')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'hornet_clean.blend'))
m = bpy.data.objects['Hornet']
d = np.load(os.path.join(HERE, 'work', 'hornet_pieces.npz')); co0, lab0 = d['co'], d['label']
DROP = [4, 9, 24, 34]
# delete the dropped pieces
bm = bmesh.new(); bm.from_mesh(m.data); bm.verts.ensure_lookup_table()
kill = [v for v in bm.verts if int(lab0[v.index]) in DROP]
bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.to_mesh(m.data); bm.free()
keep = ~np.isin(lab0, DROP)
lab = lab0[keep]
co = np.array([v.co[:] for v in m.data.vertices])
assert len(co) == len(lab), (len(co), len(lab))
P = {i: co[lab == i] for i in np.unique(lab)}

HEAD, THORAX, ABDOMEN, EYES, MANDIBLES, PROB, WINGS = 0, 1, 10, (11, 12), (16, 17), 15, {'L': 14, 'R': 13}
LEGS = {'L1': 2, 'R1': 3, 'L2': 6, 'R2': 7, 'L3': 5, 'R3': 8}
CORE = (HEAD, THORAX, ABDOMEN)
for k, p in LEGS.items():   # L = +X
    assert (P[p][:, 0].mean() > 0) == (k[0] == 'L'), k
for s, p in WINGS.items():
    assert (P[p][:, 0].mean() > 0) == (s == 'L'), s


def closest(a, b):
    best = (1e9, None, None)
    for k in range(0, len(a), 300):
        A = a[k:k + 300]
        dd = ((A[:, None, :] - b[None, :, :]) ** 2).sum(-1)
        j = np.unravel_index(dd.argmin(), dd.shape)
        if dd[j] < best[0]:
            best = (float(dd[j]), A[j[0]], b[j[1]])
    return math.sqrt(best[0]), (best[1] + best[2]) / 2


used = set(CORE) | set(EYES) | set(MANDIBLES) | {PROB} | set(WINGS.values()) | set(LEGS.values())
small = [i for i in P if i not in used]
claws, beads = {}, []
for i in small:
    c = P[i].mean(0)
    if c[2] > 0.65 and c[1] < -0.2:
        beads.append(i)
        continue
    g, k = min((closest(P[i], P[p])[0], k) for k, p in LEGS.items())
    assert k not in claws, (k, i)
    claws[k] = i
assert len(claws) == 6, claws
print('CLAWS', claws, 'BEADS', len(beads))
# antennae: beads per side ordered by their distance from the head piece
ant = {}
for s, sign in (('L', 1), ('R', -1)):
    bs = [i for i in beads if P[i].mean(0)[0] * sign > 0]
    bs.sort(key=lambda i: closest(P[i], P[HEAD])[0])
    ant[s] = bs
print('ANTENNA', {s: len(v) for s, v in ant.items()})

arm = bpy.data.armatures.new('Hornet_Rig'); rig = bpy.data.objects.new('Hornet_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
V = lambda a: Vector([float(x) for x in a])


def bone(name, head, tail, parent=None):
    b = eb.new(name); b.head = V(head); b.tail = V(tail)
    if (b.tail - b.head).length < 0.005:
        b.tail = b.head + Vector((0, 0, 0.02))
    if parent: b.parent = eb[parent]
    return b


th = P[THORAX]
body_c = th.mean(0)
bone('Body', body_c + [0, 0.08, 0], body_c - [0, 0.08, 0])
j_head = closest(P[HEAD], th)[1]
hd = P[HEAD]
bone('Head', j_head, hd[np.argmin(hd[:, 1])], 'Body')
pr = P[PROB]
bone('Proboscis', pr[np.argmax(pr[:, 2])], pr[np.argmin(pr[:, 2])], 'Head')
j_abd = closest(P[ABDOMEN], th)[1]
ab = P[ABDOMEN]
bone('Abdomen', j_abd, ab[np.argmax(np.linalg.norm(ab - j_abd, axis=1))], 'Body')
wing_root = {}
for s, p in WINGS.items():
    w = P[p]
    root = w[np.argsort(np.abs(w[:, 0]))[:16]].mean(0)
    tip = w[np.argmax(np.abs(w[:, 0]))]
    wing_root[s] = root
    bone(f'Wing{s}', root, [tip[0], root[1], root[2]], 'Body')
ant_bones = {}
for s, bs in ant.items():
    cs = [P[i].mean(0) for i in bs]
    n = len(cs); cuts = [0, n // 3, 2 * n // 3, n - 1]
    start = closest(P[bs[0]], P[HEAD])[1]
    pts = [start, cs[cuts[1]], cs[cuts[2]], cs[-1]]
    par = 'Head'
    for k in range(3):
        name = f'Ant{s}{k + 1}'
        bone(name, pts[k], pts[k + 1], par); par = name
    ant_bones[s] = [(name_k, bs[cuts[k]:cuts[k + 1] + (1 if k == 2 else 0)]) for k, name_k in
                    enumerate([f'Ant{s}{k + 1}' for k in range(3)])]

legs_info = {}
knee_t = {}
for k, p in LEGS.items():
    L = P[p]
    hip = closest(L, np.vstack([P[c] for c in CORE]))[1]
    ankle = closest(L, P[claws[k]])[1]
    ax = ankle - hip; ln = np.linalg.norm(ax); ax /= ln
    t = ((L - hip) @ ax) / ln
    # the constriction nearest the middle: smallest mean radius per bin over t 0.3..0.7
    radial = np.linalg.norm((L - hip) - np.outer((L - hip) @ ax, ax), axis=1)
    bins = np.linspace(0.3, 0.7, 17)
    rad = [radial[(t >= a) & (t < b)].mean() if ((t >= a) & (t < b)).sum() > 3 else 1e9 for a, b in zip(bins, bins[1:])]
    kb = int(np.argmin(rad)); tk = float((bins[kb] + bins[kb + 1]) / 2)
    near = (np.abs(t - tk) < 0.04)
    knee = L[near].mean(0) if near.sum() > 3 else hip + ax * ln * tk
    knee_t[k] = (tk, hip, ax, ln)
    cl = P[claws[k]]
    tip = cl[np.argmax(np.linalg.norm(cl - ankle, axis=1))]
    bone(f'Femur_{k}', hip, knee, 'Body')
    bone(f'Tibia_{k}', knee, ankle, f'Femur_{k}')
    bone(f'Tarsus_{k}', ankle, tip, f'Tibia_{k}')
    legs_info[k] = {'chain': [f'Femur_{k}', f'Tibia_{k}', f'Tarsus_{k}'], 'hip': hip.tolist(), 'knee': knee.tolist(),
                    'ankle': ankle.tolist(), 'tip': tip.tolist(), 'knee_t': tk}
    print('LEG', k, 'hip', hip.round(3), 'knee', knee.round(3), 'ankle', ankle.round(3), 'knee_t', round(tk, 2))
bpy.ops.object.mode_set(mode='OBJECT')

# weights
for g in list(m.vertex_groups): m.vertex_groups.remove(g)
G = {}


def add(name, idx, w=1.0):
    if name not in G: G[name] = m.vertex_groups.new(name=name)
    idx = [int(i) for i in idx]
    if np.isscalar(w):
        if idx: G[name].add(idx, float(w), 'REPLACE')
    else:
        for i, x in zip(idx, w):
            if x > 1e-3: G[name].add([i], float(x), 'REPLACE')


where = lambda p: np.where(lab == p)[0]
add('Body', where(THORAX))
for p in (HEAD, *EYES, *MANDIBLES): add('Head', where(p))
add('Proboscis', where(PROB))
add('Abdomen', where(ABDOMEN))
for s, p in WINGS.items(): add(f'Wing{s}', where(p))
for s, groups in ant_bones.items():
    for name, bs in groups:
        for i in bs: add(name, where(i))
for k, p in LEGS.items():
    idx = where(p)
    tk, hip, ax, ln = knee_t[k]
    t = ((co[idx] - hip) @ ax) / ln
    w_tib = np.clip((t - (tk - 0.04)) / 0.08, 0, 1)
    add(f'Femur_{k}', idx, 1 - w_tib); add(f'Tibia_{k}', idx, w_tib)
    add(f'Tarsus_{k}', where(claws[k]))
m.parent = rig
mod = m.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
unweighted = sum(1 for v in m.data.vertices if not v.groups)
print('UNWEIGHTED', unweighted)
assert unweighted == 0
# piece label per vertex as an integer attribute (masks, classes)
attr = m.data.attributes.new('piece', 'INT', 'POINT')
attr.data.foreach_set('value', lab.astype(np.int32))
info = {'legs': legs_info, 'claws': {k: int(v) for k, v in claws.items()}, 'antennae': {s: [int(i) for i in v] for s, v in ant.items()},
        'wing_root': {s: v.tolist() for s, v in wing_root.items()}, 'dropped': DROP,
        'pieces': {'head': HEAD, 'thorax': THORAX, 'abdomen': ABDOMEN, 'eyes': list(EYES), 'mandibles': list(MANDIBLES),
                   'proboscis': PROB, 'wings': WINGS, 'legs': LEGS}}
json.dump(info, open(os.path.join(HERE, 'work', 'hornet_rig.json'), 'w'), indent=1)
if DRY:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'hornet_rig_tree.blend'))
    raise SystemExit(0)

import uv_atlas
# reduction per piece class: split the mesh by class, collapse each part, join again (weights and the piece
# attribute follow); beads hard (round balls), legs medium, wings and small face parts light
bpy.context.view_layer.objects.active = m
for o in bpy.data.objects: o.select_set(o == m)
t0 = len(m.data.polygons)
RATIO = {'bead': 0.35, 'leg': 0.5, 'claw': 0.6, 'core': 0.55, 'wing': 0.6, 'small': 0.7}
cls = np.full(len(lab), 'core', dtype=object)
cls[np.isin(lab, beads)] = 'bead'
cls[np.isin(lab, list(LEGS.values()))] = 'leg'
cls[np.isin(lab, list(claws.values()))] = 'claw'
cls[np.isin(lab, list(WINGS.values()))] = 'wing'
cls[np.isin(lab, [*EYES, *MANDIBLES, PROB])] = 'small'
parts = []
for name, r in RATIO.items():
    if name == 'core':
        continue
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for v in m.data.vertices: v.select = bool(cls[v.index] == name)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    part = [o for o in bpy.context.selected_objects if o is not m][0]
    parts.append((part, r))
    # the remaining vertices of m lost the separated ones: rebuild cls from the piece attribute
    pv = np.empty(len(m.data.vertices), np.int32); m.data.attributes['piece'].data.foreach_get('value', pv)
    cls = np.full(len(pv), 'core', dtype=object)
    cls[np.isin(pv, beads)] = 'bead'; cls[np.isin(pv, list(LEGS.values()))] = 'leg'
    cls[np.isin(pv, list(claws.values()))] = 'claw'; cls[np.isin(pv, list(WINGS.values()))] = 'wing'
    cls[np.isin(pv, [*EYES, *MANDIBLES, PROB])] = 'small'
    for o in bpy.data.objects: o.select_set(o == m)
    bpy.context.view_layer.objects.active = m
parts.append((m, RATIO['core']))
for o, r in parts:
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    dec = o.modifiers.new('dec', 'DECIMATE'); dec.decimate_type = 'COLLAPSE'; dec.ratio = r
    dec.use_collapse_triangulate = True
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0); bpy.ops.object.modifier_apply(modifier='dec')
for x in bpy.data.objects: x.select_set(any(x is o for o, _ in parts))
bpy.context.view_layer.objects.active = m
bpy.ops.object.join()
tri = m.modifiers.new('tri', 'TRIANGULATE')
bpy.ops.object.modifier_move_to_index(modifier='tri', index=0); bpy.ops.object.modifier_apply(modifier='tri')
print('REDUCED', t0, '->', len(m.data.polygons))
head_groups = ('Head', 'Proboscis', 'AntL1', 'AntR1')
report = uv_atlas.unwrap(m, head_groups=head_groups, head_factor=1.5, cut_closed=True)
print('UV', report.get('use'), report.get('charts_used'), report.get('packer_used'), report.get('fallbacks'))
info['uv'] = {k: report.get(k) for k in ('use', 'charts_used', 'packer_used', 'fallbacks')}
info['triangles'] = len(m.data.polygons)
json.dump(info, open(os.path.join(HERE, 'work', 'hornet_rig.json'), 'w'), indent=1, default=str)
json.dump(report, open(os.path.join(HERE, 'work', 'uv_report.json'), 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'hornet_rig.blend'))
up = m.copy(); up.data = m.data.copy(); up.name = 'HornetUpload'; bpy.context.scene.collection.objects.link(up)
up.modifiers.clear(); up.parent = None; up.matrix_world = m.matrix_world.copy()
for o in bpy.data.objects: o.select_set(o == up)
bpy.context.view_layer.objects.active = up
os.makedirs(os.path.join(HERE, 'texturing'), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=UPLOAD, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE', export_attributes=False)
print('UPLOAD hornet', len(up.data.polygons))
