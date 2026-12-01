"""Ogre weight rules (the orc's), by garment (scripts/garments.py 'garment' attribute), adapted from the sorceress:
0 skin       Meshy weights + shoulder fade (upper arm -> clavicle over 7 cm medially) + jaw free of the shoulders (gob2);
             no arm weight on the torso/hips/thighs (inside |x| < 0.26 m, 10 cm below the shoulders and over 8.5 cm from
             the arm's joint polyline).
1 leotard    per-vertex copy of the skin under it, the upper-arm share capped at 0.5 (the rest to the clavicle) so the
             arm-hole rim does not tear when the arm rises.
2 head       helmet, tusks, eyes and teeth: rigid head.
3 boots      Meshy weights restricted to the boot's own leg (P02 right, P03 left; calf/foot/toe, the thigh share moved
             to the calf), renormalised.
Args: -- <in blend> <out blend>"""
import bpy, sys, os
import numpy as np
from mathutils.kdtree import KDTree
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices]); nv = len(co)
pv = np.zeros(nv, np.int32); me.attributes['piece'].data.foreach_get('value', pv)
gv = np.zeros(nv, np.int32); me.attributes['garment'].data.foreach_get('value', gv)
names = [g.name for g in body.vertex_groups]; gi = {n: i for i, n in enumerate(names)}
Wt = np.zeros((nv, len(names)))
for v in me.vertices:
    for e in v.groups:
        Wt[v.index, e.group] = e.weight
Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-9)
J = lambda n: np.array(rig.data.bones[n].head_local)
idx = lambda keys: [gi[n] for n in names if any(k in n for k in keys)]
ARM = {s: idx((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger')) for s in 'LR'}
ARMS = ARM['L'] + ARM['R']
LEG = {s: idx((f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe')) for s in 'LR'}
LEGS = LEG['L'] + LEG['R']
PEL = gi['B_Pelvis']
skin = np.where(gv == 0)[0]
kd = KDTree(len(skin))
for i, s in enumerate(skin):
    kd.insert(co[s], i)
kd.balance()


def copy(i):
    hits = kd.find_n(co[i], 4)
    w = np.array([1.0 / max(h[2], 1e-4) for h in hits])
    return (w[:, None] * Wt[[skin[h[1]] for h in hits]]).sum(0) / w.sum()


def norm(w):
    return w / max(w.sum(), 1e-9)


# skin rules first (the accessories copy the final skin) ------------------------------------------------------------
moved = 0
for s in ('L', 'R'):
    sh, cl = J(f'B_{s}_UpperArm'), J(f'B_{s}_Clavicle')
    d = (sh - cl) / np.linalg.norm(sh - cl)
    ua, cv = gi[f'B_{s}_UpperArm'], gi[f'B_{s}_Clavicle']
    for i in skin:
        m = (co[i] - sh) @ d
        if m < 0 and Wt[i, ua] > 0:
            keep = max(0.0, 1.0 + m / 0.07)
            dw = Wt[i, ua] * (1 - keep)
            Wt[i, ua] -= dw; Wt[i, cv] += dw; moved += dw > 1e-3
print('RULE skin shoulder fade: vertices changed', moved)
jz = J('B_Head')[2] - 0.02; ax_x = J('B_Neck')[0]
SH = [gi[n] for n in names if any(f'B_{s_}_{b}' == n for s_ in 'LR' for b in ('Clavicle', 'UpperArm', 'UpperArmTwist'))]
neck_moved = 0
for i in skin:
    fz = float(np.clip((co[i, 2] - (jz - 0.03)) / 0.03, 0, 1))
    if fz <= 0:
        continue
    r = fz * (1 - float(np.clip((abs(co[i, 0] - ax_x) - 0.07) / 0.07, 0, 1)))
    dw = Wt[i, SH].sum() * r
    if dw > 1e-4:
        Wt[i, SH] *= (1 - r); Wt[i, gi['B_Head'] if co[i, 2] > jz else gi['B_Neck']] += dw; neck_moved += 1
print('RULE skin jaw free of the shoulders: vertices changed', neck_moved)
# ogre: the huge head sits straight in the fur tunic's neck hole with no neck, and Meshy spread spine, clavicle and
# neck weight over its jaw and cheeks (the grin stretched in the hunched idle). The visible head skin is rigid on the
# head: a flood fill over skin edges from the scalp top that stops at skin covered by the tunic (behind it, or within
# 8 mm of it; tunic BVH within 3 cm), then RAMP edge rings of falling head weight into the covered skin below.
from mathutils.bvhtree import BVHTree as _BVH
from mathutils import Vector as _V
_tf = [list(p_.vertices) for p_ in me.polygons if gv[p_.vertices[0]] == 1]
_tree = _BVH.FromPolygons([tuple(c) for c in co], _tf)
covered = np.zeros(nv, bool)
for i in skin:
    loc, nrm, _, d = _tree.find_nearest(_V(co[i]), 0.03)
    if loc is not None and (d < 0.008 or (_V(co[i]) - loc).dot(nrm) < 0):
        covered[i] = True
_nb = [[] for _ in range(nv)]
for a_, b_ in (tuple(e_.vertices) for e_ in me.edges):
    if gv[a_] == 0 and gv[b_] == 0:
        _nb[a_].append(b_); _nb[b_].append(a_)
top = int(skin[np.argmax(co[skin, 2])])
head = np.zeros(nv, bool); st = [top]
while st:
    x = st.pop()
    if head[x] or covered[x]:
        continue
    head[x] = True; st.extend(_nb[x])
h = head.astype(float); ring = head.copy(); RAMP = int(__import__('os').environ.get('HEAD_RAMP', '3'))
for k in range(RAMP):
    nxt = np.zeros(nv, bool)
    for x in np.where(ring)[0]:
        for y in _nb[x]:
            if h[y] == 0:
                nxt[y] = True
    h[nxt] = 1 - (k + 1) / (RAMP + 1); ring = nxt
hs = h[skin]
Wt[skin] *= (1 - hs)[:, None]; Wt[skin, gi['B_Head']] += hs
print('RULE head rigid above the tunic collar: head skin vertices', int(head.sum()), 'lowest z', round(float(co[head, 2].min()), 3),
      'ramp vertices', int(((h > 0) & (h < 1)).sum()), 'covered skin', int(covered.sum()))
# torso, hips and thighs carry no arm weight: the one skin shell holds the arms too, so the trunk is selected by
# position (inside |x| < 0.26 m and below the armpits; the A-pose hands hang ~0.43 m out)
pz = J('B_Pelvis')[2]; az = min(J('B_L_UpperArm')[2], J('B_R_UpperArm')[2]) - 0.10
def seg_dist(p, a, b):
    d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - (a + np.outer(t, d)), axis=1)
armd = np.full(len(skin), 9.0)
for s_ in 'LR':
    sh_, el_, wr_ = J(f'B_{s_}_UpperArm'), J(f'B_{s_}_Forearm'), J(f'B_{s_}_Hand')
    tip_ = wr_ + (wr_ - el_) / np.linalg.norm(wr_ - el_) * 0.36   # ogre: hands 0.36 m long
    for a0, b0 in ((sh_, el_), (el_, wr_), (wr_, tip_)):
        armd = np.minimum(armd, seg_dist(co[skin], a0, b0))
HANDS_ = [gi[n] for n in names if 'Hand' in n or 'Finger' in n]
trunk = skin[(np.abs(co[skin, 0]) < 0.42) & (co[skin, 2] < az) & (armd > 0.085)
             & (Wt[np.ix_(skin, HANDS_)].sum(1) < 0.05)]   # ogre: the belly is 0.96 m wide; the inturned thumb tips stay on the hand
a_ = Wt[np.ix_(trunk, ARMS)].sum(1)
Wt[np.ix_(trunk, ARMS)] = 0
spine = np.where(co[trunk, 2] < pz, PEL, gi['B_Spine'])
Wt[trunk, spine] += a_
print('RULE trunk arm weight removed: vertices', int((a_ > 1e-3).sum()), 'max', round(float(a_.max()) if len(a_) else 0, 3))
Wt[skin] /= np.maximum(Wt[skin].sum(1, keepdims=True), 1e-9)
kd = KDTree(len(skin))
for i, s_ in enumerate(skin):
    kd.insert(co[s_], i)
kd.balance()
edges = np.array([tuple(e.vertices) for e in me.edges])
count = {}
zn = J('B_Neck')[2]; HEAD, CHEST = gi['B_Head'], gi['B_Spine2']
CL = {s: gi[f'B_{s}_Clavicle'] for s in 'LR'}; UA = {s: gi[f'B_{s}_UpperArm'] for s in 'LR'}
for p in sorted(set(pv[gv != 0].tolist())):
    ids = np.where(pv == p)[0]; g = int(gv[ids[0]])
    new = np.zeros((len(ids), len(names)))
    if g == 1:
        new = np.array([copy(i) for i in ids])
        for s_ in 'LR':
            ex = np.maximum(new[:, UA[s_]] - 0.5 * new.sum(1), 0)
            new[:, UA[s_]] -= ex; new[:, CL[s_]] += ex
    elif g == 2:
        new[:, HEAD] = 1
    elif g == 3:
        s_ = 'R' if p == 2 else 'L'
        new = Wt[ids].copy(); keep_ = np.zeros(len(names), bool)
        for n_ in (f'B_{s_}_Calf', f'B_{s_}_Foot', f'B_{s_}_Toe'):
            for j_ in idx((n_,)):
                keep_[j_] = True
        th = idx((f'B_{s_}_Thigh',))
        new[:, gi[f'B_{s_}_Calf']] += new[:, th].sum(1)
        new[:, ~keep_] = 0
        bad = new.sum(1) < 1e-6
        new[bad, gi[f'B_{s_}_Foot']] = 1
    else:
        new = np.array([copy(i) for i in ids])
    Wt[ids] = new / np.maximum(new.sum(1, keepdims=True), 1e-9)
    count[g] = count.get(g, 0) + 1
print('RULE pieces per garment', count)
for g in body.vertex_groups:
    body.vertex_groups.remove(g)
for n in names:
    body.vertex_groups.new(name=n)
for i in range(nv):
    for j in np.nonzero(Wt[i] > 1e-4)[0]:
        body.vertex_groups[j].add([i], float(Wt[i, j]), 'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
