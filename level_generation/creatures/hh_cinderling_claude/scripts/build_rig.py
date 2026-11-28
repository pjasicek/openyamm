"""G3: the Cinderling rig -> work/rig_v1.blend (objects 'Body', 'Rig').
Bones: B_* body chain (Mixamo mapping, see retarget.py), no finger bones (claws stay in their spread rest pose: the
humanoid fist curls do not suit claws), B_{L,R}_Toe0 for the toes, Tail01..TailN along the measured tail centreline,
per wing Wing_{s}_Arm (shoulder blade -> wrist/thumb hook) and Wing_{s}_F{i}a/b (wrist -> finger-strut tip, two
segments), Socket_Back (crucible attachment, on B_Spine2), Socket_Mouth (head).
Weights: Blender heat weights for body + tail bones with the wing bones non-deforming; wing-mask vertices (joints.py,
grown by connectivity from the tips) then get inverse-distance weights to the wing segments, blended into B_Spine2
over the first wing_root_blend_m from the root; teeth and other loose pieces rigid on their nearest bone's dominant
weight. Stores per-bone rest frames in scene['rig_rest'].  Args: none"""
import bpy, os, json, math
import numpy as np
from mathutils import Vector, Matrix
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(P, 'scripts', 'rig_config.json')))
D = json.load(open(os.path.join(P, 'work', 'joints.json')))
J = {k: Vector(v) for k, v in D['joints'].items()}
for k, v in C['spine_override'].items(): J[k] = Vector(v)
for s in 'LR': J[s + '_Clavicle'].y = C['clavicle_y']
bpy.ops.wm.open_mainfile(filepath=os.path.join(P, 'work', 'step1.blend'))
body = bpy.data.objects['Body']; me = body.data
co = np.array([v.co[:] for v in me.vertices]); lab = np.zeros(len(co), int); me.attributes['part'].data.foreach_get('value', lab)
wing = np.zeros(len(co)); me.attributes['wing'].data.foreach_get('value', wing); wing = wing > 0.5
# ------------------------------------------------------------- bone list: name, head, tail, parent, deform
B = []
def add(n, h, t, par, deform=True): B.append((n, Vector(h), Vector(t), par, deform))
add('B_Pelvis', J['Pelvis'], J['Spine'], None)
add('B_Spine', J['Spine'], J['Spine1'], 'B_Pelvis'); add('B_Spine1', J['Spine1'], J['Spine2'], 'B_Spine')
add('B_Spine2', J['Spine2'], J['Neck'], 'B_Spine1'); add('B_Neck', J['Neck'], J['Head'], 'B_Spine2')
add('B_Head', J['Head'], J['Head_tip'], 'B_Neck')
for s in 'LR':
    p = s + '_'
    add(f'B_{s}_Clavicle', J[p + 'Clavicle'], J[p + 'UpperArm'], 'B_Spine2')
    add(f'B_{s}_UpperArm', J[p + 'UpperArm'], J[p + 'Forearm'], f'B_{s}_Clavicle')
    add(f'B_{s}_Forearm', J[p + 'Forearm'], J[p + 'Hand'], f'B_{s}_UpperArm')
    add(f'B_{s}_Hand', J[p + 'Hand'], J[p + 'Hand_tip'], f'B_{s}_Forearm')
    add(f'B_{s}_Thigh', J[p + 'Thigh'], J[p + 'Calf'], 'B_Pelvis')
    add(f'B_{s}_Calf', J[p + 'Calf'], J[p + 'Foot'], f'B_{s}_Thigh')
    add(f'B_{s}_Foot', J[p + 'Foot'], J[p + 'Toe0'], f'B_{s}_Calf')
    add(f'B_{s}_Toe0', J[p + 'Toe0'], J[p + 'Toe0_tip'], f'B_{s}_Foot')
tl = [Vector(p) for p in D['tail']]
# resample the tail centreline into N equal segments, first point = root on the pelvis
pts = np.array([J['Pelvis'] + Vector((0, 0.08, -0.02))] + [tuple(p) for p in tl[1:]])
seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
N = C['tail_bones']; tp = [Vector(np.array([np.interp(t, cum, pts[:, k]) for k in range(3)])) for t in np.linspace(0, cum[-1], N + 1)]
for i in range(N):
    add(f'Tail{i + 1:02d}', tp[i], tp[i + 1], 'B_Pelvis' if i == 0 else f'Tail{i:02d}')
WB = {}
for s, pre in (('L', 'L_'), ('R', 'R_')):
    w = D['wings'][pre]; root, wrist = Vector(w['root']), Vector(w['wrist'])
    add(f'Wing_{s}_Arm', root, wrist, 'B_Spine2', False)
    WB[s] = [f'Wing_{s}_Arm']
    for i, tip in enumerate(w['tips']):
        tip = Vector(tip); mid = wrist.lerp(tip, 0.5)
        add(f'Wing_{s}_F{i}a', wrist, mid, f'Wing_{s}_Arm', False); add(f'Wing_{s}_F{i}b', mid, tip, f'Wing_{s}_F{i}a', False)
        WB[s] += [f'Wing_{s}_F{i}a', f'Wing_{s}_F{i}b']
add('Socket_Mouth', J['Head_tip'] + Vector((0, 0.01, -0.03)), J['Head_tip'] + Vector((0, -0.05, -0.03)), 'B_Head', False)
back = Vector((0, J['Spine2'].y + 0.13, J['Spine2'].z + 0.02))
add('Socket_Back', back, back + Vector((0, 0, 0.1)), 'B_Spine2', False)
ad = bpy.data.armatures.new('Rig'); rig = bpy.data.objects.new('Rig', ad); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for n, h, t, par, dfm in B:
    eb = ad.edit_bones.new(n); eb.head = h; eb.tail = t if (t - h).length > 1e-3 else h + Vector((0, 0, 0.03))
    eb.use_deform = dfm
    # roll: z axis toward the creature's front (-y) where possible, so left/right frames mirror
    eb.align_roll(Vector((0, -1, 0)) if abs((t - h).normalized().y) < 0.9 else Vector((0, 0, 1)))
for n, h, t, par, dfm in B:
    if par: ad.edit_bones[n].parent = ad.edit_bones[par]; ad.edit_bones[n].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
print('RIG bones', len(B), 'deforming', sum(1 for b in B if b[4]))
# ------------------------------------------------------------- heat weights (body + tail; wing bones off)
body.parent = rig
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names = [b[0] for b in B]
vg = {g.index: g.name for g in body.vertex_groups}
Wt = np.zeros((len(co), len(names)))
idx = {n: i for i, n in enumerate(names)}
for v in me.vertices:
    for g in v.groups:
        if vg[g.group] in idx: Wt[v.index, idx[vg[g.group]]] = g.weight
unw = np.where(Wt.sum(1) < 1e-6)[0]
print('WEIGHTS heat: unweighted verts', len(unw), 'of', len(co))
# unweighted: nearest bone segment among deforming body bones
def segdist(p, h, t):
    d = t - h; u = np.clip(((p - h) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - (h + np.outer(u, d)), axis=1)
H = {b[0]: (np.array(b[1]), np.array(b[2])) for b in B}
defo = [b[0] for b in B if b[4]]
if len(unw):
    dd = np.stack([segdist(co[unw], *H[n]) for n in defo], 1)
    for k, vi in enumerate(unw): Wt[vi] = 0; Wt[vi, idx[defo[int(np.argmin(dd[k]))]]] = 1
# wings: inverse distance to the wing segments (power 4), root blend into Spine2
for s, sg in (('L', 1), ('R', -1)):
    m = np.where(wing & (np.sign(co[:, 0]) == sg))[0]
    dd = np.stack([segdist(co[m], *H[n]) for n in WB[s]], 1) + 0.004
    w = 1 / dd ** 4; w /= w.sum(1, keepdims=True)
    root = H[f'Wing_{s}_Arm'][0]
    r = np.linalg.norm(co[m] - root, axis=1); f = np.clip(r / C['wing_root_blend_m'], 0, 1); f = f * f * (3 - 2 * f)
    Wt[m] = 0
    for j, n in enumerate(WB[s]): Wt[m, idx[n]] = w[:, j] * f
    Wt[m, idx['B_Spine2']] += 1 - f
    for n in WB[s]: rig.data.bones[n].use_deform = True
# back skin around each wing root follows B_Spine2 (no clavicle/arm pull on the seam)
for s, sg in (('L', 1), ('R', -1)):
    root = H[f'Wing_{s}_Arm'][0]
    m = np.where(~wing & (co[:, 1] > 0.06) & (np.linalg.norm(co - root, axis=1) < C['back_seam_m']))[0]
    f = np.clip(np.linalg.norm(co[m] - root, axis=1) / C['back_seam_m'], 0, 1); f = f * f * (3 - 2 * f)
    Wt[m] *= f[:, None]; Wt[m, idx['B_Spine2']] += 1 - f
    print('WEIGHTS back seam', s, len(m), 'verts')
# ring band across the wing/body seam: both sides lean on B_Spine2 (Spine2 share 0.8, 0.6, .. by edge rings)
nbr = [[] for _ in co]
for e in me.edges:
    a_, b_ = e.vertices; nbr[a_].append(b_); nbr[b_].append(a_)
def rings(src_mask, allowed, N):
    r = np.full(len(co), 99); fr = list(np.where(src_mask)[0]); r[fr] = 0
    for k in range(1, N + 1):
        nx = []
        for i in fr:
            for j in nbr[i]:
                if r[j] == 99 and allowed[j]: r[j] = k; nx.append(j)
        fr = nx
    return r
rb = rings(wing, ~wing & (lab == 0), 3)          # body verts by ring distance from the wing
wc = co[wing & (lab == 0)]
near = np.array([np.min(np.linalg.norm(wc - p_, axis=1)) for p_ in co])
rb[near > 0.04] = 99                               # Euclidean cap: the ring growth must not run down the arms
rw = rings(~wing & (lab == 0), wing, 3)          # wing verts by ring distance from the body
for m, share in ((~wing & (rb <= 3), 1 - rb / 4.0), ((rw >= 1) & (rw <= 3), 1 - (rw - 1) / 3.0)):
    ii = np.where(m)[0]; sh = np.clip(share[ii], 0, 1)
    Wt[ii] *= (1 - sh)[:, None]; Wt[ii, idx['B_Spine2']] += sh
print('WEIGHTS seam band body', int((rb <= 3).sum()), 'wing', int(((rw >= 1) & (rw <= 3)).sum()))
# loose pieces (teeth, barb) rigid on the dominant bone of their summed weight
for r in set(lab) - {0}:
    m = (lab == r) & ~wing
    if m.any():
        b = int(np.argmax(Wt[m].sum(0))); Wt[m] = 0; Wt[m, b] = 1
# barb -> last tail bone
Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-9)
# glTF/runtime: at most 4 influences, renormalised
o = np.argsort(-Wt, 1); keep = np.zeros_like(Wt, bool); np.put_along_axis(keep, o[:, :4], True, 1)
Wt = np.where(keep, Wt, 0); Wt = Wt / np.maximum(Wt.sum(1, keepdims=True), 1e-9)
body.vertex_groups.clear()
G = {n: body.vertex_groups.new(name=n) for n in names}
for vi in range(len(co)):
    nz = np.nonzero(Wt[vi] > 1e-4)[0]
    for j in nz: G[names[j]].add([vi], float(Wt[vi, j]), 'REPLACE')
for n in ('Socket_Mouth', 'Socket_Back'): rig.data.bones[n].use_deform = False
cnt = (Wt > 1e-4).sum(1); print('WEIGHTS influences max', cnt.max(), 'mean', round(cnt.mean(), 2), 'wing verts', int(wing.sum()))
bpy.context.scene['rig_rest'] = json.dumps({b.name: [list(r) for r in b.matrix_local] for b in rig.data.bones})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work', 'rig_v1.blend'))
