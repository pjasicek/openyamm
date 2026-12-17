"""Archpriest weights on the fitted EBORA skeleton (rules of mm6_gua_rebuild_claude/scripts/rig_gua.py: by structure, not by
distance). EBORA's own wing chains (Bone*) are removed: the feathered wings get their own three-bone chains `Wing_{S}1-3`
(children of Bip01 Spine3) at the shoulder blade, the armour peak and the wing wrist, weighted by span, keyed later by
wing_keys.py. Parts: 1 skin+gown (head, neck, torso bands, arm bands, gown below the hips), 2 hair (head, then the back
by height), 3 eyes and 4 halo (rigid head), 5 pendant (copies the gown under it), 6 wings.
Gown below the hips: pelvis plus a capped share of the thigh and calf on its side (the legs inside are never seen), so
the hem sways with the gait. The old hand faces get part 7 (graft_hands.py replaces them).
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
# ---- wing chains (L at -x, as the donor's raw space)
WING = {}
for S, sx in (('L', -1), ('R', 1)):
    wv = P[(vp == 6) & (np.sign(P[:, 0]) == sx)]
    ax = np.abs(wv[:, 0])
    inner = wv[ax < ax.min() + 0.05]
    root = np.array([sx * 0.11, inner[:, 1].min() - 0.02, 0.73])
    def ridge(x0, x1):
        q = wv[(ax > x0) & (ax < x1)]
        top = q[q[:, 2] > np.percentile(q[:, 2], 80)]
        return np.array([sx * (x0 + x1) / 2, np.median(top[:, 1]), np.median(top[:, 2]) - 0.12])
    elbow = ridge(0.38, 0.48); wrist = ridge(0.78, 0.9)
    tip = wv[np.argmax(ax)]
    WING[S] = [root, elbow, wrist, tip]
bpy.context.view_layer.objects.active = arm
for o in bpy.data.objects: o.select_set(o is arm)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for b in [b for b in eb if b.name.startswith('Bone')]:
    eb.remove(b)
Mi = arm.matrix_world.inverted()
sp3 = eb['Bip01 Spine3']
for S in ('L', 'R'):
    pts = WING[S]; par = sp3
    for k in range(3):
        b = eb.new(f'Wing_{S}{k + 1}')
        b.head = Mi @ Vector(pts[k]); b.tail = Mi @ Vector(pts[k + 1])
        b.roll = 0; b.parent = par; b.use_connect = False; b.use_deform = True
        par = b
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
skin = np.nonzero(vp == 1)[0]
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
hand_faces = np.zeros(len(me.polygons), bool)
for S, sx in (('L', -1), ('R', 1)):
    ua, fa, hn = [J[f'Bip01 {S} {x}'] for x in ('UpperArm', 'Forearm', 'Hand')]
    q = skin[(np.sign(P[skin, 0]) == sx)]
    t, d = poly_param(P[q], [ua, fa, hn])
    Lu = np.linalg.norm(fa - ua); Lf = Lu + np.linalg.norm(hn - fa)
    wa = sstep(t, -0.06, 0.05) * sstep(np.abs(P[q, 0]), np.abs(ua[0]) - 0.05, np.abs(ua[0]) + 0.01) * (d < 0.09)
    we = sstep(t, Lu - 0.04, Lu + 0.04); wh = sstep(t, Lf - 0.005, Lf + 0.02)
    W[q] *= (1 - wa)[:, None]
    add(q, f'Bip01 {S} UpperArm', wa * (1 - we)); add(q, f'Bip01 {S} Forearm', wa * we * (1 - wh)); add(q, f'Bip01 {S} Hand', wa * wh)
    hv_ = q[(t > Lf + 0.012) & (d < 0.12)]
    hs = set(hv_.tolist())
    for p in me.polygons:
        if fp[p.index] == 1 and all(v in hs for v in p.vertices): hand_faces[p.index] = True
# gown below the hips: pelvis + capped side share of the thigh and calf
g = skin[P[skin, 2] < HIP + 0.02]
z = P[g, 2]; x = P[g, 0]
hz = 1 - sstep(z, J['Bip01 L Calf'][2], HIP)
share = 0.5 * hz
kz = J['Bip01 L Calf'][2]
calf = sstep(-z, -kz - 0.05, -kz + 0.15)          # below the knee the calf takes over
W[g] *= sstep(z, HIP - 0.06, HIP + 0.02)[:, None]
keep = W[g].sum(1)
for S, sx in (('L', -1), ('R', 1)):
    side = sstep(sx * x, -0.10, 0.10)
    add(g, f'Bip01 {S} Thigh', (1 - keep) * share * side * (1 - calf))
    add(g, f'Bip01 {S} Calf', (1 - keep) * share * side * calf)
add(g, 'Bip01 Pelvis', (1 - keep) * (1 - share))
# hair: head above the neck, then down the back by height
h = np.nonzero(vp == 2)[0]; z = P[h, 2]
wh = sstep(z, Z['Neck'] - 0.03, Z['Head'] + 0.02)
w3 = (1 - wh) * sstep(z, Z['Spine2'] + 0.05, Z['Neck'] - 0.03)
add(h, 'Bip01 Head', wh); add(h, 'Bip01 Neck', w3 * 0.4); add(h, 'Bip01 Spine3', w3 * 0.6)
add(h, 'Bip01 Spine2', 1 - wh - w3)
# eyes, halo: rigid head
q = np.nonzero(np.isin(vp, [3, 4]))[0]; add(q, 'Bip01 Head', 1.0)
# wings: by span along the chain
for S, sx in (('L', -1), ('R', 1)):
    q = np.nonzero((vp == 6) & (np.sign(P[:, 0]) == sx))[0]
    ax_ = np.abs(P[q, 0])
    r, e, w_, tp = WING[S]
    w2 = sstep(ax_, abs(e[0]) - 0.08, abs(e[0]) + 0.04); w3_ = sstep(ax_, abs(w_[0]) - 0.1, abs(w_[0]) + 0.06)
    add(q, f'Wing_{S}1', 1 - w2); add(q, f'Wing_{S}2', w2 * (1 - w3_)); add(q, f'Wing_{S}3', w3_)
# soften inside the skin/gown (2 passes), wings and hair 1 pass among themselves
for it in range(2):
    avg = np.array([W[nb].mean(0) if nb else W[i] for i, nb in enumerate(nbr)])
    new = 0.6 * W + 0.4 * avg
    keepm = np.isin(vp, [3, 4, 5])
    new[keepm] = W[keepm]
    W = new
# pendant: copy the gown under it
host = np.nonzero(vp == 1)[0]
for i in np.nonzero(vp == 5)[0]:
    k = host[np.argsort(np.linalg.norm(P[host] - P[i], axis=1))[:6]]
    W[i] = W[k].mean(0)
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
fp2 = fp.copy(); fp2[hand_faces] = 7
me.attributes['part'].data.foreach_set('value', fp2.tolist())
if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
body.parent = arm; body.matrix_parent_inverse = arm.matrix_world.inverted()
mod = body.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
rep.update(verts=n, tris=len(me.polygons), hand_faces=int(hand_faces.sum()),
           wing_joints={S: [np.round(p, 3).tolist() for p in v] for S, v in WING.items()},
           usage={bones[j]: int((W[:, j] > 0.5).sum()) for j in range(len(bones)) if (W[:, j] > 0.5).any()})
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIG ' + json.dumps(rep)[:1500])
