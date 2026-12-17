"""Plate woman weights on the fitted EBORA skeleton (copy of rob_witch_claude/scripts/rig_wi.py: by structure, not by
distance). EBORA's own wing chains (Bone*) are removed. Parts: 1 and 19 skin (head, neck, torso bands, arm bands,
legs by segment: thigh, calf, foot, toe; the fused hair takes the bands it lies on), 3 eyes, 9 helmet A (rigid head),
21 C's helm and face (head, its neck piece eased into the Neck), 4 / 14 / 22 pauldrons of A / B / C (rigid: the mean
of the skin under each side), 5, 16, 18 accessories and B's belt (copy the skin under them), 6 A's tasset skirt and
23 C's mail skirt (pelvis plus a capped share of the thigh and calf on their side, so the hem sways with the gait),
7 A's front flap (pelvis plus a small share of both thighs), 15 B's thigh tassets (pelvis at the belt, mostly the
thigh of their side below), 8 the old hands (Hand; graft_hands.py replaces them).
Args: <fit blend> <out blend> <report json>"""
import bpy, sys, json
import numpy as np
from mathutils import Vector
FIT, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=FIT)
arm = bpy.data.objects['MM9_Rig']; body = bpy.data.objects['Body']; me = body.data
J = {b.name: np.array(tuple(arm.matrix_world @ b.head_local)) for b in arm.data.bones}
P = np.array([tuple(v.co) for v in me.vertices]); n = len(P)
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
vp = np.zeros(n, int)
for p in me.polygons:
    for v in p.vertices: vp[v] = fp[p.index]
bpy.context.view_layer.objects.active = arm
for o in bpy.data.objects: o.select_set(o is arm)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for b in [b for b in eb if b.name.startswith('Bone')]:
    eb.remove(b)
bpy.ops.object.mode_set(mode='OBJECT')
bones = [b.name for b in arm.data.bones]; bidx = {b: i for i, b in enumerate(bones)}
J = {b.name: np.array(tuple(arm.matrix_world @ b.head_local)) for b in arm.data.bones}
nbr = [[] for _ in range(n)]
for e in me.edges:
    a, b = e.vertices; nbr[a].append(b); nbr[b].append(a)
W = np.zeros((n, len(bones)))


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def add(ids, name, w):
    W[ids, bidx[name]] += w


def poly_param(Q, pts):
    best = np.full(len(Q), 1e9); s = np.zeros(len(Q)); L0 = 0.0
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        ab = b - a; L = np.linalg.norm(ab); t = (Q - a) @ ab / (L * L); tc = np.clip(t, 0, 1)
        if k == 0: tc = np.minimum(t, 1)
        if k == len(pts) - 2: tc = np.maximum(t, 0) if k else t
        d = np.linalg.norm(Q - a - np.outer(tc, ab), axis=1); m = d < best
        best[m] = d[m]; s[m] = L0 + tc[m] * L; L0 += L
    return s, best


Z = {k: J['Bip01 ' + k][2] for k in ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Spine3', 'Neck', 'Head')}
HIP = Z['Pelvis'] + 0.03
rep = {'joints_z': {k: round(float(v), 3) for k, v in Z.items()}}
skin = np.nonzero(np.isin(vp, [1, 19]))[0]
# head and neck: above a plane through the chin and the nape
hv = skin[P[skin, 2] > Z['Neck'] - 0.05]
front = hv[(np.abs(P[hv, 0]) < 0.03) & (P[hv, 2] > Z['Head'] - 0.04) & (P[hv, 2] < Z['Head'] + 0.02)]
chin = P[front[np.argmin(P[front, 1])]] if len(front) else np.array([0, J['Bip01 Head'][1] - 0.08, Z['Head']])
a_ = np.array([0, chin[1], chin[2] - 0.01]); b_ = np.array([0, chin[1] + 0.22, chin[2] + 0.04])
tv = (b_ - a_) / np.linalg.norm(b_ - a_); nrm = np.cross(tv, [1, 0, 0]); nrm *= np.sign(nrm[2])
rep['chin'] = chin.round(3).tolist()
hd = sstep((P[skin] - a_) @ nrm, -0.012, 0.012)
neck_w = (1 - hd) * sstep(P[skin, 2], Z['Spine3'] + 0.02, Z['Neck'] + 0.01)
add(skin, 'Bip01 Head', hd)
add(skin, 'Bip01 Neck', neck_w)
rest = 1 - hd - neck_w
# torso bands (upper body above the hips)
z = P[skin, 2]; ax = np.abs(P[skin, 0])
bands = [('Bip01 Pelvis', -9, HIP), ('Bip01 Spine', HIP, Z['Spine1']), ('Bip01 Spine1', Z['Spine1'], Z['Spine2']),
         ('Bip01 Spine2', Z['Spine2'], Z['Spine3']), ('Bip01 Spine3', Z['Spine3'], 9)]
tw = np.zeros((len(skin), len(bands)))
for i, (nm, lo, hi) in enumerate(bands):
    c = 0.035
    tw[:, i] = sstep(z, lo - c, lo + c) * (1 - sstep(z, hi - c, hi + c))
tw /= np.maximum(tw.sum(1, keepdims=True), 1e-9)
# clavicles take the shoulder tops
wc = sstep(ax, 0.07, 0.15) * sstep(z, Z['Spine3'] - 0.02, Z['Spine3'] + 0.05)
for i, (nm, lo, hi) in enumerate(bands):
    add(skin, nm, rest * tw[:, i] * (1 - wc))
for S, sx in (('L', -1), ('R', 1)):
    m = np.sign(P[skin, 0]) == sx
    W[skin[m], bidx[f'Bip01 {S} Clavicle']] += (rest * wc)[m]
# arms: bands along the fitted arm
hand_faces = fp == 8
for S, sx in (('L', -1), ('R', 1)):
    ua, fa, hn = [J[f'Bip01 {S} {x}'] for x in ('UpperArm', 'Forearm', 'Hand')]
    q = skin[(np.sign(P[skin, 0]) == sx)]
    t, d = poly_param(P[q], [ua, fa, hn])
    Lu = np.linalg.norm(fa - ua); Lf = Lu + np.linalg.norm(hn - fa)
    wa = sstep(t, -0.06, 0.05) * sstep(np.abs(P[q, 0]), np.abs(ua[0]) - 0.05, np.abs(ua[0]) + 0.01) * (d < 0.09)
    we = sstep(t, Lu - 0.04, Lu + 0.04); wh = sstep(t, Lf - 0.005, Lf + 0.02)
    W[q] *= (1 - wa)[:, None]
    add(q, f'Bip01 {S} UpperArm', wa * (1 - we)); add(q, f'Bip01 {S} Forearm', wa * we * (1 - wh)); add(q, f'Bip01 {S} Hand', wa * wh)
    hq = np.nonzero((vp == 8) & (np.sign(P[:, 0]) == sx))[0]
    add(hq, f'Bip01 {S} Hand', 1.0)
# legs: skin below the hips by segment along thigh -> calf -> foot -> toe, eased into the pelvis band at the hip
leg = skin[P[skin, 2] < HIP + 0.05]
z = P[leg, 2]; x = P[leg, 0]
legw = 1 - sstep(z, J['Bip01 L Thigh'][2] - 0.09, HIP + 0.03)
W[leg] *= (1 - legw)[:, None]
for S, sx in (('L', -1), ('R', 1)):
    side = sstep(sx * x, -0.015, 0.015)
    th, ca, ft, to = [J[f'Bip01 {S} {k}'] for k in ('Thigh', 'Calf', 'Foot', 'Toe0')]
    t, d = poly_param(P[leg], [th, ca, ft, to])
    L1 = np.linalg.norm(ca - th); L2 = L1 + np.linalg.norm(ft - ca); L3 = L2 + np.linalg.norm(to - ft)
    wk = sstep(t, L1 - 0.045, L1 + 0.045); wa = sstep(t, L2 - 0.03, L2 + 0.03); wt = sstep(t, L3 - 0.03, L3 + 0.02)
    base = legw * side
    add(leg, f'Bip01 {S} Thigh', base * (1 - wk)); add(leg, f'Bip01 {S} Calf', base * wk * (1 - wa))
    add(leg, f'Bip01 {S} Foot', base * wa * (1 - wt)); add(leg, f'Bip01 {S} Toe0', base * wa * wt)
# skirt panels: pelvis + capped side share of the thigh and calf
g = np.nonzero(np.isin(vp, [6, 23]))[0]
z = P[g, 2]; x = P[g, 0]
kz = J['Bip01 L Calf'][2]
hz = 1 - sstep(z, kz, HIP)
share = 0.5 * hz
calf = sstep(-z, -kz - 0.05, -kz + 0.15)          # below the knee the calf takes over
for S, sx in (('L', -1), ('R', 1)):
    side = sstep(sx * x, -0.10, 0.10)
    add(g, f'Bip01 {S} Thigh', share * side * (1 - calf))
    add(g, f'Bip01 {S} Calf', share * side * calf)
up = sstep(z, HIP - 0.02, HIP + 0.06)           # the waistband top follows the spine band
add(g, 'Bip01 Pelvis', (1 - share) * (1 - up)); add(g, 'Bip01 Spine', (1 - share) * up)
# front flap: pelvis, a small share of both thighs growing toward its tip
f7 = np.nonzero(vp == 7)[0]
sh = 0.3 * (1 - sstep(P[f7, 2], kz, HIP))
add(f7, 'Bip01 Pelvis', 1 - sh); add(f7, 'Bip01 L Thigh', sh / 2); add(f7, 'Bip01 R Thigh', sh / 2)
# B's thigh tassets: pelvis at the belt, the thigh of their side taking over 0.6 -> 0.95 down the strip
g = np.nonzero(vp == 15)[0]
z = P[g, 2]; top = P[g, 2].max()
th = 0.6 + 0.35 * sstep(-z, -top, -(top - 0.2))
for S, sx in (('L', -1), ('R', 1)):
    m = np.sign(P[g, 0]) == sx
    add(g[m], f'Bip01 {S} Thigh', th[m]); add(g[m], 'Bip01 Pelvis', 1 - th[m])
# C's helm and face: the head, its neck piece eased into the Neck below the chin
g = np.nonzero(vp == 21)[0]
hw = sstep(P[g, 2], Z['Neck'] + 0.01, Z['Head'] - 0.01)
add(g, 'Bip01 Head', hw); add(g, 'Bip01 Neck', 1 - hw)
# eyes: rigid head
q = np.nonzero(np.isin(vp, [3, 9]))[0]; add(q, 'Bip01 Head', 1.0)
# soften inside the skin/gown (2 passes), wings and hair 1 pass among themselves
for it in range(2):
    avg = np.array([W[nb].mean(0) if nb else W[i] for i, nb in enumerate(nbr)])
    new = 0.6 * W + 0.4 * avg
    keepm = np.isin(vp, [3, 4, 5, 7, 8, 9, 14, 15, 16, 18, 21, 22])
    new[keepm] = W[keepm]
    W = new
# accessories: copy the skin under them; pauldrons rigid: each piece takes the mean of the skin under it
host = np.nonzero(vp == 1)[0]
for i in np.nonzero(np.isin(vp, [5, 16, 18]))[0]:
    k = host[np.argsort(np.linalg.norm(P[host] - P[i], axis=1))[:6]]
    W[i] = W[k].mean(0)
for pl in (4, 14, 22):
    pv = np.nonzero(vp == pl)[0]
    for S, sx in (('L', -1), ('R', 1)):
        q = pv[np.sign(P[pv, 0]) == sx]
        near = np.unique(np.concatenate([host[np.argsort(np.linalg.norm(P[host] - P[i], axis=1))[:4]] for i in q]))
        W[q] = W[near].mean(0)
order = np.argsort(-W, axis=1)
for i in range(n):
    kk = order[i, :4]; row = np.zeros(len(bones)); row[kk] = W[i, kk]; row[row < 0.02] = 0
    s = row.sum()
    if s <= 0: row[bidx['Bip01 Spine2']] = 1; s = 1
    W[i] = row / s
for b in bones: body.vertex_groups.new(name=b)
for i in range(n):
    for j in np.nonzero(W[i])[0]:
        body.vertex_groups[bones[j]].add([i], float(W[i, j]), 'REPLACE')
for gq in list(body.vertex_groups):
    if not np.any(W[:, bidx[gq.name]] > 0): body.vertex_groups.remove(gq)
if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
body.parent = arm; body.matrix_parent_inverse = arm.matrix_world.inverted()
mod = body.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
rep.update(verts=n, tris=len(me.polygons), hand_faces=int(hand_faces.sum()),
           usage={bones[j]: int((W[:, j] > 0.5).sum()) for j in range(len(bones)) if (W[:, j] > 0.5).any()})
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIG ' + json.dumps(rep)[:1500])
