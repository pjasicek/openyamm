"""Baa devil step 3 (after rob_horned_demon_claude rig_hd.py): MM9 STAGE1DEMON skeleton with the fit's translated joints
(its tail chain Xtail* stays unweighted: room for the Magog King's tail; jaw and tongue unweighted). Bone heat on a
closed voxel proxy of the skin (part 1) with a heat armature of straight segments, carried back by nearest proxy
vertices; then rules:
- head rigid on Xhead above a plane through the chin and the nape; small head pieces (part 8) rigid on Xhead;
- toes: the forefoot ahead of the ball line on the middle toe chain (Toe11), blended over 3 cm;
- skull ornament and belt (2, 3): nearest pelvis-band skin weights with every thigh share moved to the pelvis;
- necklace cord and fangs (4, 5): nearest chest/neck skin, no arm or clavicle share;
- loincloth panels (6 front, 7 back): one strip each, pelvis at the belt -> both thighs below (ONE left/right mix per
  strip: the front panel 0.5/0.5, each back half 0.6 own side / 0.4 other), by height;
- at most four influences. Face attribute `fpart` (0 skin, 8 accessory) for graft_hands.py.
Args: <fit blend> <out blend> <report json>"""
import bpy, sys, json, bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
rep = {}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = bpy.data.objects['MM9_Rig']; me = body.data
B = 'Bip01 '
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


HEADB = 'Xhead'
chain([B + 'Pelvis', B + 'Spine', B + 'Spine1', B + 'Spine2', B + 'Neck', 'Xneckbase', 'Xneckpiv', 'XneckA', 'Xheadpiv', HEADB],
      J[HEADB] + np.array([0, -0.03, 0.25]))
for sd in 'LR':
    SEG.append((B + f'{sd} Clavicle', J[B + f'{sd} Clavicle'], J[B + f'{sd} UpperArm']))
    chain([B + f'{sd} UpperArm', B + f'{sd} Forearm', B + f'{sd} Hand'], J[B + f'{sd} Finger2'])
    chain([B + f'{sd} Thigh', B + f'{sd} Calf', B + f'{sd} Foot'], J[B + f'{sd} Toe11'])
    SEG.append((B + f'{sd} Toe11', J[B + f'{sd} Toe11'], J[B + f'{sd} Toe12']))
ad = bpy.data.armatures.new('heat'); hr = bpy.data.objects.new('heat', ad); bpy.context.scene.collection.objects.link(hr)
bpy.context.view_layer.objects.active = hr
for o in bpy.data.objects: o.select_set(o is hr)
bpy.ops.object.mode_set(mode='EDIT')
for nm, a, b in SEG:
    e = ad.edit_bones.new(nm); e.head = Vector(a); e.tail = Vector(b)
bpy.ops.object.mode_set(mode='OBJECT')
W = np.zeros((n, len(bones)))
skin = body.copy(); skin.data = me.copy(); skin.name = 'skin'; bpy.context.scene.collection.objects.link(skin)
skin.vertex_groups.clear(); skin.parent = None
for m_ in list(skin.modifiers): skin.modifiers.remove(m_)
bm = bmesh.new(); bm.from_mesh(skin.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if pa[v.index] != 1], context='VERTS')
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
sk = pa == 1
for i in np.nonzero(sk)[0]:
    w = np.zeros(len(bones)); tot = 0
    for _, k, d in kdq.find_n(P[i], 4):
        ww = 1.0 / max(d, 2e-3); w += ww * WQ[okq[k]]; tot += ww
    W[i] = w / tot
bpy.data.objects.remove(skin)
bpy.data.objects.remove(hr)
rep['heat_unweighted'] = int(((W.sum(1) == 0) & sk).sum())


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# arms never on the legs and the other way round (the hanging hands are near the thighs in the scan pose; the fit raised
# the arms, but heat can still leak along the hip)
armb = [bid[B + f'{sd} {k}'] for sd in 'LR' for k in ('UpperArm', 'Forearm', 'Hand')]
legb = [bid[B + f'{sd} {k}'] for sd in 'LR' for k in ('Thigh', 'Calf', 'Foot', 'Toe11')]
low = sk & (P[:, 2] < -0.15)
for c in armb: W[low & (np.abs(P[:, 0]) < 0.35), c] = 0
for c in legb: W[sk & (P[:, 2] > -0.05), c] = 0
# head rigid above the chin-nape plane
C = np.array([0.0, -0.015, 0.565]); Nk = np.array([0.0, -0.316, 0.949]); Nk /= np.linalg.norm(Nk)
hh = (P - C) @ Nk
wh = sstep(hh, -0.03, 0.04)
hv = sk & (hh > -0.03) & (P[:, 2] > 0.45)
W[hv] = W[hv] * (1 - wh[hv, None]); W[hv, bid[HEADB]] += wh[hv]
W[pa == 8] = 0; W[pa == 8, bid[HEADB]] = 1.0
# toes: ahead of the ball line (Toe11 joint y) onto Toe11
for sd, sx in (('L', 1), ('R', -1)):
    t = J[B + f'{sd} Toe11']
    m = sk & (np.sign(P[:, 0]) == sx) & (P[:, 2] < J[B + f'{sd} Foot'][2])
    f = sstep(t[1] - P[:, 1], -0.015, 0.015)
    W[m] = W[m] * (1 - f[m, None]); W[m, bid[B + f'{sd} Toe11']] += f[m]


def copy_from(dst_mask, src_mask):
    src = np.nonzero(src_mask & (W.sum(1) > 0))[0]
    kd = KDTree(len(src))
    for k, i in enumerate(src): kd.insert(P[i], k)
    kd.balance()
    for i in np.nonzero(dst_mask)[0]:
        w = np.zeros(len(bones)); tot = 0
        for _, k, d in kd.find_n(P[i], 6):
            ww = 1.0 / max(d, 1e-3); w += ww * W[src[k]]; tot += ww
        W[i] = w / tot


# skull and belt: the pelvis band, thigh share moved to the pelvis
copy_from(np.isin(pa, (2, 3)), sk & (P[:, 2] > -0.45) & (P[:, 2] < 0.0))
m = np.isin(pa, (2, 3))
for c in legb:
    W[m, bid[B + 'Pelvis']] += W[m, c]; W[m, c] = 0
# necklace: chest and neck skin, no arm/clavicle
copy_from(np.isin(pa, (4, 5)), sk & (P[:, 2] > 0.1) & (P[:, 2] < 0.6) & (np.abs(P[:, 0]) < 0.2))
m = np.isin(pa, (4, 5))
for c in armb + [bid[B + 'L Clavicle'], bid[B + 'R Clavicle']]:
    W[m, bid[B + 'Spine2']] += W[m, c]; W[m, c] = 0
# loincloth panels
z0 = J[B + 'Pelvis'][2] + 0.03; z1 = J[B + 'Pelvis'][2] - 0.30
s = sstep(z0 - P[:, 2], 0.0, z0 - z1) * 0.85
for part, own in ((6, 0.5), (7, 0.6)):
    m = pa == part
    W[m] = 0
    W[m, bid[B + 'Pelvis']] = 1 - s[m]
    side_l = P[m, 0] >= 0
    wl = np.where(side_l, own, 1 - own)
    W[m, bid[B + 'L Thigh']] = s[m] * wl
    W[m, bid[B + 'R Thigh']] = s[m] * (1 - wl)
# back halves: one mix per half (decided by the half's centroid, not per vertex)
m7 = np.nonzero(pa == 7)[0]
if len(m7):
    nb = [[] for _ in range(n)]
    for e in me.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    seen = set()
    for i in m7:
        if i in seen: continue
        st = [i]; seen.add(i); comp = [i]
        while st:
            x = st.pop()
            for y in nb[x]:
                if y not in seen: seen.add(y); st.append(y); comp.append(y)
        comp = np.array(comp)
        own_l = P[comp, 0].mean() >= 0
        wl = 0.6 if own_l else 0.4
        W[comp, bid[B + 'L Thigh']] = s[comp] * wl
        W[comp, bid[B + 'R Thigh']] = s[comp] * (1 - wl)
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
fa.data.foreach_set('value', [0 if x in (1, 8) else 8 for x in fp])
va = me.attributes.new('vpart', 'INT', 'POINT'); va.data.foreach_set('value', pa.tolist())
rep['groups'] = [g.name for g in body.vertex_groups]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIGGED ' + json.dumps(rep))
