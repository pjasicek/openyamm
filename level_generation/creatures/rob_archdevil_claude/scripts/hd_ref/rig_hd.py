"""Horned Demon step 3 (after mm9_gezzampt_claude/scripts/rig_gezz.py): MM9 GEZZAMPT skeleton with the fit's translated
joints plus our own tail chain (Tail1..TailN under Bip01 Pelvis along the measured tail centreline). Bone heat on the
two closed shells (parts 1, 2) with a heat armature of straight segments, then rules: head rigid above a plane through
the chin and nape, hooves on Foot below the fetlock, pauldron plates (part 3) copy the nearest shoulder skin, at most
four influences. Face attribute `fpart` (0 skin, 8 plate) for graft_hands.py.
Args: <fit blend> <out blend> <report json>"""
import bpy, sys, json
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
rep = {}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = bpy.data.objects['MM9_Rig']; me = body.data
B = 'Bip01 '
TAIL_PTS = np.array([[0, 0.27, 0.10], [0, 0.42, 0.0], [0, 0.55, -0.15], [0, 0.70, -0.35], [0, 0.79, -0.50],
                     [0, 0.88, -0.68], [0, 0.98, -0.90], [0, 1.05, -1.10], [0, 1.115, -1.27]])
NT = 7
seg = np.linalg.norm(np.diff(TAIL_PTS, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
TJ = np.array([np.interp(np.linspace(0, s[-1], NT + 1), s, TAIL_PTS[:, k]) for k in range(3)]).T
rep['tail_joints'] = TJ.round(3).tolist(); rep['tail_len'] = round(float(s[-1]), 3)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones; Mi = rig.matrix_world.inverted()
par = eb[B + 'Pelvis']
for i in range(NT):
    e = eb.new(f'Tail{i + 1}')
    e.head = Mi @ Vector(TJ[i]); e.tail = Mi @ Vector(TJ[i + 1]); e.align_roll(Mi.to_3x3() @ Vector((1, 0, 0)))
    e.parent = par; e.use_connect = False; e.use_deform = True
    par = e
bpy.ops.object.mode_set(mode='OBJECT')
J = {b.name: np.array(rig.matrix_world @ b.head_local) for b in rig.data.bones}
bones = [b.name for b in rig.data.bones]; bid = {b: i for i, b in enumerate(bones)}
n = len(me.vertices)
P = np.array([v.co[:] for v in me.vertices])
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
pa = np.zeros(n, int)
for p in me.polygons:
    for v in p.vertices: pa[v] = fp[p.index]
SEG = []


def chain(names, tip=None):
    for a, b in zip(names[:-1], names[1:]): SEG.append((a, J[a], J[b]))
    if tip is not None: SEG.append((names[-1], J[names[-1]], tip))


chain([B + 'Pelvis', B + 'Spine', B + 'Spine1', B + 'Spine2', B + 'Neck', B + 'Head'], J[B + 'Head'] + np.array([0, -0.05, 0.3]))
for sd in 'LR':
    SEG.append((B + f'{sd} Clavicle', J[B + f'{sd} Clavicle'], J[B + f'{sd} UpperArm']))
    chain([B + f'{sd} UpperArm', B + f'{sd} Forearm', B + f'{sd} Hand'], J[B + f'{sd} Finger0'])
    toe = J[B + f'{sd} Foot'] + np.array([0, -0.17, -0.12])
    chain([B + f'{sd} Thigh', B + f'{sd} Calf', B + f'{sd} HorseLink', B + f'{sd} Foot'], toe)
for i in range(NT):
    SEG.append((f'Tail{i + 1}', TJ[i], TJ[i + 1]))
ad = bpy.data.armatures.new('heat'); hr = bpy.data.objects.new('heat', ad); bpy.context.scene.collection.objects.link(hr)
bpy.context.view_layer.objects.active = hr
for o in bpy.data.objects: o.select_set(o is hr)
bpy.ops.object.mode_set(mode='EDIT')
for nm, a, b in SEG:
    e = ad.edit_bones.new(nm); e.head = Vector(a); e.tail = Vector(b)
bpy.ops.object.mode_set(mode='OBJECT')
W = np.zeros((n, len(bones)))
# bone heat fails on the Meshy shells (open hem, overlaps): solve it on a closed voxel proxy of the two shells and
# carry the weights back by the nearest proxy vertices
import bmesh
skin = body.copy(); skin.data = me.copy(); skin.name = 'skin'; bpy.context.scene.collection.objects.link(skin)
skin.vertex_groups.clear(); skin.parent = None
for m_ in list(skin.modifiers): skin.modifiers.remove(m_)
bm = bmesh.new(); bm.from_mesh(skin.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if pa[v.index] not in (1, 2)], context='VERTS')
bm.to_mesh(skin.data); bm.free()
rm = skin.modifiers.new('R', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.012
bpy.context.view_layer.objects.active = skin
for o in bpy.data.objects: o.select_set(o is skin)
bpy.ops.object.modifier_apply(modifier='R')
rep['proxy_verts'] = len(skin.data.vertices)
for o in bpy.data.objects: o.select_set(False)
skin.select_set(True); hr.select_set(True); bpy.context.view_layer.objects.active = hr
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
PQ = np.array([v.co[:] for v in skin.data.vertices])
WQ = np.zeros((len(PQ), len(bones)))
for v in skin.data.vertices:
    for g in v.groups:
        WQ[v.index, bid[skin.vertex_groups[g.group].name]] = g.weight
rep['proxy_unweighted'] = int((WQ.sum(1) == 0).sum())
okq = np.nonzero(WQ.sum(1) > 0)[0]
kdq = KDTree(len(okq))
for k, i in enumerate(okq): kdq.insert(PQ[i], k)
kdq.balance()
for i in range(n):
    if pa[i] not in (1, 2): continue
    w = np.zeros(len(bones)); tot = 0
    for _, k, d in kdq.find_n(P[i], 4):
        ww = 1.0 / max(d, 2e-3); w += ww * WQ[okq[k]]; tot += ww
    W[i] = w / tot
bpy.data.objects.remove(skin)
bpy.data.objects.remove(hr)
sk = (pa == 1) | (pa == 2)
rep['heat_unweighted'] = int(((W.sum(1) == 0) & sk).sum())


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# legs never carry tail or arm weight, the tail carries no leg weight (heat leaks across the gap at the buttocks)
tailb = [bid[f'Tail{i + 1}'] for i in range(NT)]
def polyline_dist(Q, L):
    best = np.full(len(Q), 1e9); par = np.zeros(len(Q)); acc = 0.0
    for a, b in zip(L[:-1], L[1:]):
        ab = b - a; l2 = ab @ ab
        t = np.clip((Q - a) @ ab / l2, 0, 1)
        d = np.linalg.norm(Q - a - np.outer(t, ab), axis=1)
        m = d < best; best[m] = d[m]; par[m] = acc + t[m] * np.sqrt(l2)
        acc += np.sqrt(l2)
    return best, par


tdist, tpar = polyline_dist(P, TJ)
istail = (pa == 2) & (np.abs(P[:, 0]) < 0.09) & (tdist < 0.085) & (tpar > 0.05)
legmask = (pa == 2) & ~istail
W[legmask][:, tailb] = 0
for c in tailb: W[legmask, c] = 0
legb = [bid[B + f'{sd} {k}'] for sd in 'LR' for k in ('Thigh', 'Calf', 'HorseLink', 'Foot')]
for c in legb: W[istail, c] = 0
# the tail by arc length: each vertex between the two nearest joint midpoints, the root shared with the pelvis
L_t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(TJ, axis=0), axis=1))]
mids = 0.5 * (L_t[:-1] + L_t[1:])
for i in np.nonzero(istail)[0]:
    s_ = tpar[i]; W[i] = 0
    k = int(np.clip(np.searchsorted(mids, s_) - 1, -1, NT - 1))
    if k < 0:
        W[i, tailb[0]] = 1.0
    elif k >= NT - 1:
        W[i, tailb[-1]] = 1.0
    else:
        t = (s_ - mids[k]) / (mids[k + 1] - mids[k]); W[i, tailb[k]] = 1 - t; W[i, tailb[k + 1]] = t
    wp = 1 - sstep(s_, 0.20, 0.36)          # the root lies in the buttock cleft: it rides the pelvis
    W[i] *= (1 - wp); W[i, bid[B + 'Pelvis']] += wp
# the cleft around the tail root: towards the pelvis, so cheeks and tail part smoothly
cl = (pa == 2) & ~istail & (tdist < 0.16) & (tpar < 0.45)
f = (1 - sstep(tdist, 0.085, 0.16)) * (1 - sstep(tpar, 0.30, 0.45))
W[cl] = W[cl] * (1 - f[cl, None]); W[cl, bid[B + 'Pelvis']] += f[cl]
rep['cleft_verts'] = int(cl.sum())
# head rigid above the chin-nape plane
C = np.array([0.0, -0.02, 0.74]); Nk = np.array([0.0, -0.35, 0.937]); Nk /= np.linalg.norm(Nk)
hh = (P - C) @ Nk
wh = sstep(hh, -0.04, 0.05)
hv = sk & (hh > -0.04) & (P[:, 2] > 0.6)
W[hv] = W[hv] * (1 - wh[hv, None]); W[hv, bid[B + 'Head']] += wh[hv]
# hooves on Foot
for sd in 'LR':
    f = J[B + f'{sd} Foot']
    m = sk & (np.sign(P[:, 0]) == (1 if sd == 'L' else -1)) & (P[:, 2] < f[2] + 0.06) & ~istail
    t = 1 - sstep(P[:, 2], f[2] - 0.03, f[2] + 0.04)
    W[m] = W[m] * (1 - t[m, None]); W[m, bid[B + f'{sd} Foot']] += t[m]
# pauldron plates: nearest shoulder skin (upper body shell above the armpit)
src = np.nonzero((pa == 1) & (P[:, 2] > 0.45) & (W.sum(1) > 0))[0]
kd = KDTree(len(src))
for k, i in enumerate(src): kd.insert(P[i], k)
kd.balance()
for i in np.nonzero(pa == 3)[0]:
    near = kd.find_n(P[i], 6)
    w = np.zeros(len(bones)); tot = 0
    for _, k, d in near:
        ww = 1.0 / max(d, 1e-3); w += ww * W[src[k]]; tot += ww
    W[i] = w / tot
# plates: no forearm/hand share, upper arm at most 0.35
for sd in 'LR':
    for k in ('Forearm', 'Hand'):
        W[pa == 3, bid[B + f'{sd} {k}']] = 0
    ua = bid[B + f'{sd} UpperArm']
    m = pa == 3
    over = np.clip(W[m, ua] - 0.35, 0, None); W[m, ua] -= over; W[m, bid[B + f'{sd} Clavicle']] += over
order = np.argsort(-W, axis=1)
for i in range(n):
    keep = order[i, :4]; row = np.zeros(len(bones)); row[keep] = W[i, keep]; row[row < 0.015] = 0
    W[i] = row / max(row.sum(), 1e-9)
rep['zero_weight'] = int((W.sum(1) < 0.5).sum())
body.vertex_groups.clear()
for b in bones: body.vertex_groups.new(name=b)
for j, b in enumerate(bones):
    g = body.vertex_groups[b]
    for i in np.nonzero(W[:, j])[0]: g.add([int(i)], float(W[i, j]), 'REPLACE')
for g in list(body.vertex_groups):
    if not np.any(W[:, bid[g.name]] > 0): body.vertex_groups.remove(g)
body.parent = rig; body.matrix_parent_inverse = rig.matrix_world.inverted()
for m_ in list(body.modifiers): body.modifiers.remove(m_)
mod = body.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
fa = me.attributes.new('fpart', 'INT', 'FACE')
fa.data.foreach_set('value', [0 if x in (1, 2, 4) else 8 for x in fp])
va = me.attributes.new('vpart', 'INT', 'POINT'); va.data.foreach_set('value', pa.tolist())
rep['tail_verts'] = int(istail.sum())
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIGGED ' + json.dumps(rep))
