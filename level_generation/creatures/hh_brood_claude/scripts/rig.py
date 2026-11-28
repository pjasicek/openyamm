"""Brood rig: decimate to the LOD0 budget, build the skeleton from the measured joints (work/step1_points.npz
numbers, README "Rig"), weight it and save work/rig.blend.

Skeleton (forward -Y, +X = the creature's left, metres, ground z 0):
  Body (hips, root) -> Abd1..Abd5 (segmented abdomen), Chest -> Neck -> Head -> Mandible_L/R, Socket_Mouth,
  Chest -> Shoulder_L/R -> Forearm_L/R -> Blade_L/R (scythes),
  Body -> Thigh_{FL,FR,RL,RR} -> Shin_* -> Foot_* (digitigrade legs; the lower leg is one rigid Meshy piece),
  Body -> Socket_Sac (the Brood Mother's egg sac, on the abdomen).
Weights: Blender heat weights on the main piece, then the rigid Meshy pieces: lower legs 100 % Shin (Foot near the
claw), mandibles 100 % Mandible, every other loose piece copies its nearest main-piece vertex. Crest -> Head.
Usage: blender -b --factory-startup --python rig.py"""
import os, bpy, bmesh
import numpy as np
from mathutils import Vector
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_TRIS = 8600
bpy.ops.wm.open_mainfile(filepath=os.path.join(P, 'work/step1.blend'))
body = bpy.data.objects['Body']; me = body.data
d = np.load(os.path.join(P, 'work/step1_points.npz'))
piece0 = d['piece']
# ---- decimate the main piece only (loose pieces are small); keep piece ids by re-deriving after
if len(me.polygons) > TARGET_TRIS * 1.05:
    vg = body.vertex_groups.new(name='dec')
    vg.add([int(i) for i in np.where(piece0 == 0)[0]], 1.0, 'REPLACE')
    small = int((piece0 != 0).sum())
    mod = body.modifiers.new('dec', 'DECIMATE'); mod.vertex_group = 'dec'
    main_tris = sum(1 for p in me.polygons if piece0[p.vertices[0]] == 0)
    mod.ratio = (TARGET_TRIS - (len(me.polygons) - main_tris)) / main_tris
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier='dec')
    body.vertex_groups.remove(body.vertex_groups['dec'])
print('TRIS', len(me.polygons))
co = np.array([v.co for v in me.vertices])
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
piece = -np.ones(len(co), int); k = 0
for v in bm.verts:
    if piece[v.index] >= 0: continue
    st = [v]; piece[v.index] = k
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if piece[y.index] < 0: piece[y.index] = k; st.append(y)
    k += 1
bm.free()
sizes = np.bincount(piece); main_id = int(sizes.argmax())

J = {}
def mirror(name, head, tail, parent, side):
    for s, sx in (('L', 1), ('R', -1)):
        n = name.replace('*', s) if '*' in name else f'{name}_{s}'
        J[n] = ((head[0] * sx, head[1], head[2]), (tail[0] * sx, tail[1], tail[2]),
                parent.replace('*', s) if parent else None)
J['Body'] = ((0, -0.45, 0.64), (0, -0.27, 0.62), None)
abd = [(-0.27, 0.62), (0.0, 0.64), (0.25, 0.62), (0.5, 0.60), (0.72, 0.55), (0.98, 0.47)]
for i in range(5):
    J[f'Abd{i+1}'] = ((0, abd[i][0], abd[i][1]), (0, abd[i+1][0], abd[i+1][1]), 'Body' if i == 0 else f'Abd{i}')
J['Chest'] = ((0, -0.45, 0.64), (0, -0.72, 0.98), 'Body')
J['Neck'] = ((0, -0.72, 0.98), (0, -0.92, 1.04), 'Chest')
J['Head'] = ((0, -0.92, 1.04), (0, -1.25, 0.98), 'Neck')
mirror('Mandible', (0.035, -1.15, 0.93), (0.075, -1.25, 0.79), 'Head', 1)
J['Socket_Mouth'] = ((0, -1.2, 0.88), (0, -1.3, 0.88), 'Head')
J['Socket_Sac'] = ((0, 0.25, 0.70), (0, 0.45, 0.70), 'Abd2')
mirror('Shoulder', (0.15, -0.73, 0.98), (0.45, -0.76, 0.83), 'Chest', 1)
mirror('Forearm', (0.45, -0.76, 0.83), (0.60, -0.78, 1.06), 'Shoulder_*', 1)
mirror('Blade', (0.60, -0.78, 1.06), (0.97, -0.88, 0.43), 'Forearm_*', 1)
legs = {'F': ((0.12, -0.58, 0.70), (0.41, -0.81, 0.44)), 'R': ((0.11, -0.28, 0.56), (0.42, -0.19, 0.39))}
# lower leg axis from its piece: top (knee) -> bottom (claw)
for fr, (hip, knee) in legs.items():
    for s, sx in (('L', 1), ('R', -1)):
        kn = np.array([knee[0] * sx, knee[1], knee[2]])
        cand = [p for p in range(k) if p != main_id and sizes[p] > 120]
        pid = min(cand, key=lambda p: np.linalg.norm(co[piece == p].mean(0) - (kn + np.array([0.15 * sx, -0.15 if fr == 'F' else 0.1, -0.25]))))
        c = co[piece == pid]
        bot = c[c[:, 2].argmin()]; top = c[np.argmax(c[:, 2])]
        ax = (bot - kn); L = np.linalg.norm(ax)
        ankle = kn + ax * 0.84
        toe = np.array([bot[0], bot[1], 0.0])
        n = f'{fr}{s}'
        J[f'Thigh_{n}'] = ((hip[0] * sx, hip[1], hip[2]), tuple(kn), 'Body')
        J[f'Shin_{n}'] = (tuple(kn), tuple(ankle), f'Thigh_{n}')
        J[f'Foot_{n}'] = (tuple(ankle), tuple(toe), f'Shin_{n}')
        J[f'_piece_{n}'] = pid
pieces_leg = {n[7:]: J.pop(n) for n in list(J) if n.startswith('_piece_')}

arm = bpy.data.armatures.new('Rig'); rig = bpy.data.objects.new('Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for n, (h, t, par) in J.items():
    b = arm.edit_bones.new(n); b.head = h; b.tail = t
for n, (h, t, par) in J.items():
    if par: arm.edit_bones[n].parent = arm.edit_bones[par]
    arm.edit_bones[n].use_connect = False
    arm.edit_bones[n].use_deform = not n.startswith('Socket')
# consistent rolls: z axis up-ish
for b in arm.edit_bones:
    b.align_roll(Vector((0, 0, 1)) if abs((b.tail - b.head).normalized().z) < 0.9 else Vector((0, -1, 0)))
bpy.ops.object.mode_set(mode='OBJECT')
# ---- heat weights
for o in bpy.context.scene.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names = [g.name for g in body.vertex_groups]
W = np.zeros((len(co), len(names)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
gi = {n: i for i, n in enumerate(names)}
def setrow(i, d):
    W[i] = 0
    for n, w in d.items(): W[i, gi[n]] = w
# crest and skull top: Head only (it sweeps back over the chest)
crest = (piece == main_id) & (co[:, 2] > 1.12) & (co[:, 1] < -0.35) & (np.abs(co[:, 0]) < 0.2)
for i in np.where(crest)[0]: setrow(i, {'Head': 1.0})
# lower legs
for n, pid in pieces_leg.items():
    kn = np.array(J[f'Shin_{n}'][0]); an = np.array(J[f'Shin_{n}'][1])
    ax = an - kn; L2 = ax @ ax
    for i in np.where(piece == pid)[0]:
        t = (co[i] - kn) @ ax / L2
        f = float(np.clip((t - 0.9) / 0.15, 0, 1))
        setrow(i, {f'Shin_{n}': 1 - f, f'Foot_{n}': f} if f > 0 else {f'Shin_{n}': 1.0})
# mandibles (the two largest pieces near the mouth) and the rest of the loose pieces
mouth = [p for p in range(k) if p != main_id and np.linalg.norm(co[piece == p].mean(0) - np.array([0, -1.18, 0.87])) < 0.15]
mouth.sort(key=lambda p: -sizes[p])
for p in mouth[:2]:
    side = 'L' if co[piece == p, 0].mean() > 0 else 'R'
    for i in np.where(piece == p)[0]: setrow(i, {f'Mandible_{side}': 1.0})
done = set(pieces_leg.values()) | set(mouth[:2]) | {main_id}
mainidx = np.where(piece == main_id)[0]
for p in range(k):
    if p in done: continue
    idx = np.where(piece == p)[0]
    if p in mouth:
        for i in idx: setrow(i, {'Head': 1.0}); continue
    c = co[idx]
    dist = ((co[mainidx][:, None, :] - c[None]) ** 2).sum(-1)
    j = mainidx[np.unravel_index(dist.argmin(), dist.shape)[0]]
    for i in idx: W[i] = W[j]
unweighted = int((W.sum(1) < 1e-6).sum())
for v in me.vertices:
    for g in list(v.groups): pass
for g in body.vertex_groups:
    g.remove(list(range(len(co))))
for i in range(len(co)):
    s = W[i].sum()
    for j in np.nonzero(W[i])[0]:
        body.vertex_groups[int(j)].add([i], float(W[i, j] / s), 'REPLACE')
print('UNWEIGHTED', unweighted, 'PIECES', k, 'legs', pieces_leg, 'mouth', mouth[:2])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work/rig.blend'))
print('RIG_DONE bones', len(J))
