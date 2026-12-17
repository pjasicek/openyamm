"""Archdevil copy of rob_devil_claude fit_dv.py: the armour pieces (every piece but the body and the tabard panels) take
the blended limb label of their nearest body vertex, then move rigidly with their mean label (chain rings with the
forearm or calf, greaves with the calf, pauldrons between the clavicle and the upper arm); no piece-size limit.
Was: Baa devil copy of rob_horned_demon_claude/scripts/fit_hd.py on MM9 STAGE1DEMON: the foot keeps our direction (its
end joint is not an MM9 joint: plantigrade feet stay flat); the loincloth panels (parts 6, 7) follow the pelvis at the
belt and both thighs equally below (`panel` z band), so they bend with the bind knee without tearing at x = 0.
Fit the MM9 guard skeleton to the cleaned body (approved Yrsa route, limb fit of mm9_imp_claude/scripts/fit_imp.py): joints TRANSLATED,
rest rotations unchanged. Joint estimates E on the mesh (fit_guard.json, slices in work/clean_v1.npz: the MM9 knee sits 7 cm low on this
body); FK with MM9's bone directions and our lengths; the mesh posed there by a transient skin, so MM9's clips give MM9's poses.
Args: <clean blend> <config json> <out blend> <report json>  (MM6 guard copy: config fit_gua.json)"""
import bpy, sys, json
import numpy as np
from mathutils import Vector, Matrix
SRC, CFG, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(CFG)); rep = {}
bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects['MM9_Rig']; body = bpy.data.objects['Body']; me = body.data
J = {b.name: np.array(tuple(arm.matrix_world @ b.head_local)) for b in arm.data.bones}
parent = {b.name: (b.parent.name if b.parent else None) for b in arm.data.bones}
P = np.array([tuple(v.co) for v in me.vertices])
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
vp = np.zeros(len(P), int)
for p in me.polygons:
    for v in p.vertices: vp[v] = fp[p.index]
nbr = [[] for _ in range(len(P))]
for e in me.edges:
    a, b = e.vertices; nbr[a].append(b); nbr[b].append(a)


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(a @ b); s_ = np.linalg.norm(v)
    if s_ < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * ((1 - c) / s_ ** 2)


E = {}
for k, v in cfg['estimates'].items():
    E[k] = np.array(v, float)
    if ' R ' in k: E[k.replace(' R ', ' L ')] = np.array(v, float) * [-1, 1, 1]
newJ = {}
for k, v in cfg['centre'].items():
    newJ[k] = np.array(v, float)
T = {}; limbs = []
for S in 'RL':
    for bs, end_e, end_m in cfg['limbs']:
        limbs.append(([b.replace('{S}', S) for b in bs], end_e.replace('{S}', S), end_m.replace('{S}', S)))
for k, v in cfg.get('fixed', {}).items():
    for S in 'RL':
        newJ[k.replace('{S}', S)] = np.array(v, float) * ([1, 1, 1] if S == 'R' else [-1, 1, 1])
for bones, end_e, end_m in limbs:
    for k, b in enumerate(bones):
        if k == 0: newJ[b] = E[b].copy()
        if k + 1 < len(bones):
            c = bones[k + 1]
            R = rot_between(E[c] - E[b], J[c] - J[b])
            newJ[c] = newJ[b] + (J[c] - J[b]) / np.linalg.norm(J[c] - J[b]) * np.linalg.norm(E[c] - E[b])
        else:
            if end_m in J:
                R = rot_between(E[end_e] - E[b], J[end_m] - J[b])
                newJ[end_m] = newJ[b] + (J[end_m] - J[b]) / np.linalg.norm(J[end_m] - J[b]) * np.linalg.norm(E[end_e] - E[b])
            else:
                R = np.eye(3)
        T[b] = (R, E[b].copy(), newJ[b].copy())
for S_ in 'RL':
    d_ = newJ[f'Bip01 {S_} Foot'] - E[f'Bip01 {S_} Foot']
    for t_ in ('01', '02', '11', '12', '21', '22'):
        newJ[f'Bip01 {S_} Toe{t_}'] = newJ[f'Bip01 {S_} Toe{t_}'] + d_
rep['limb_rot_deg'] = {b: round(float(np.degrees(np.arccos(np.clip((np.trace(T[b][0]) - 1) / 2, -1, 1)))), 1) for b in T}
names = [b for l in limbs for b in l[0]]
seg = {}
for bones, end_e, end_m in limbs:
    for k, b in enumerate(bones):
        c = bones[k + 1] if k + 1 < len(bones) else None
        seg[b] = (E[b], E[c] if c else E[end_e])


def seg_d(Q, a, b):
    ab = b - a
    t = np.clip((Q - a) @ ab / (ab @ ab), 0, 1)
    return np.linalg.norm(Q - a - np.outer(t, ab), axis=1)


D = np.stack([seg_d(P, *seg[b]) for b in names], 1)
side = np.array([np.sign(J[b][0]) for b in names])
D = np.where(np.sign(P[:, 0])[:, None] == side, D, 1e3)
best = D.argmin(1); dbest = D.min(1)
lab = np.zeros((len(P), len(names) + 1))
isleg = np.array([('Thigh' in names[b]) for b in best])
isarm = np.array([('UpperArm' in names[b]) for b in best])
free = (dbest < cfg['limb_radius']) & ~(isleg & (P[:, 2] > cfg['thigh_top_z'])) & ~(isarm & (np.abs(P[:, 0]) < cfg['arm_min_x']))
T0 = cfg['tail']
free &= (vp == 1)
lab[np.arange(len(P)), np.where(free, best + 1, 0)] = 1
pn = cfg['panel']
pan = np.isin(vp, (6, 7))
st = np.clip((pn['z0'] - P[:, 2]) / (pn['z0'] - pn['z1']), 0, 1); st = st * st * (3 - 2 * st)
for S_ in 'LR':
    j = names.index(f'Bip01 {S_} Thigh') + 1
    lab[pan, j] = 0.5 * st[pan]
lab[pan, 0] = 1 - st[pan]
for k in range(1, lab.shape[1]):
    if not names[k - 1].endswith('Thigh'): lab[pan, k] = 0
for _ in range(cfg['blend_iters']):
    avg = np.array([lab[nb].mean(0) if nb else lab[i] for i, nb in enumerate(nbr)])
    lab = np.where(pan[:, None], lab, 0.5 * lab + 0.5 * avg)
from mathutils import kdtree as _kd
_body = np.nonzero(vp == 1)[0]
_kt = _kd.KDTree(len(_body))
for _k, _i in enumerate(_body): _kt.insert(Vector(P[_i]), _k)
_kt.balance()
for _i in np.nonzero(~np.isin(vp, (1, 6, 7)))[0]:
    lab[_i] = lab[_body[_kt.find(Vector(P[_i]))[1]]]
Q = lab[:, 0:1] * P
for i, b in enumerate(names):
    R, e, n_ = T[b]
    Q = Q + lab[:, i + 1:i + 2] * ((P - e) @ R.T + n_)
# loose pieces rigid with their centroid's label
comp = -np.ones(len(P), int); c_ = 0
for i in range(len(P)):
    if comp[i] >= 0: continue
    st = [i]; comp[i] = c_
    while st:
        x = st.pop()
        for y in nbr[x]:
            if comp[y] < 0: comp[y] = c_; st.append(y)
    c_ += 1
for c in range(c_):
    ids = np.nonzero(comp == c)[0]
    if vp[ids[0]] in (1, 6, 7): continue
    w = lab[ids].mean(0)
    if vp[ids[0]] in (5, 9, 10):              # chain rings and greaves: rigid on their own limb bone alone
        dom = np.bincount(lab[ids].argmax(1), minlength=lab.shape[1]); dom[0] = 0
        w = np.zeros_like(w); w[dom.argmax()] = 1.0
    Mx = w[0] * np.eye(4)
    for i, b in enumerate(names):
        R, e, n_ = T[b]
        M = np.eye(4); M[:3, :3] = R; M[:3, 3] = n_ - R @ e
        Mx = Mx + w[i + 1] * M
    Q[ids] = P[ids] @ Mx[:3, :3].T + Mx[:3, 3]
# greaves: close Meshy's gap to the shin (the plate stood ~3 cm off it): move each greave along the mean direction
# to its nearest shin points until its closest tenth lies GREAVE_GAP off the skin
GREAVE_GAP = 0.006
_bq = np.nonzero(vp == 1)[0]
_kb = _kd.KDTree(len(_bq))
for _k, _i in enumerate(_bq): _kb.insert(Vector(Q[_i]), _k)
_kb.balance()
rep['greave_shift_mm'] = []
for c in range(c_):
    ids = np.nonzero(comp == c)[0]
    if vp[ids[0]] != 9 or len(ids) < 30: continue
    near = np.array([_kb.find(Vector(Q[i]))[0][:] for i in ids]); d = np.linalg.norm(near - Q[ids], axis=1)
    sel = d <= np.quantile(d, 0.25)
    dirv = (near[sel] - Q[ids][sel]).mean(0); dirv /= max(np.linalg.norm(dirv), 1e-9)
    shift = max(0.0, float(np.quantile(d, 0.1)) - GREAVE_GAP)
    Q[ids] += dirv * shift
    rep['greave_shift_mm'].append(round(shift * 1000, 1))
P = Q
rep['floor_after'] = float(P[:, 2].min()); rep['x_max'] = float(np.abs(P[:, 0]).max())
for v, p in zip(me.vertices, P): v.co = Vector(p)
for name in J:
    if name in newJ: continue
    p = parent[name]
    while p is not None and p not in newJ: p = parent[p]
    newJ[name] = J[name] + ((newJ[p] - J[p]) if p else np.zeros(3))
rep['joint_moves_cm'] = {n: round(float(np.linalg.norm(newJ[n] - J[n]) * 100), 1) for n in J}
json.dump({n: newJ[n].tolist() for n in J}, open(OUT + '.joints.json', 'w'), indent=0)
bpy.context.view_layer.objects.active = arm
for o in bpy.data.objects: o.select_set(o is arm)
bpy.ops.object.mode_set(mode='EDIT')
Mi = arm.matrix_world.inverted()
for eb in arm.data.edit_bones:
    d = Mi.to_3x3() @ Vector(newJ[eb.name] - J[eb.name])
    eb.head += d; eb.tail += d
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('FIT ' + json.dumps({k: v for k, v in rep.items() if k != 'joint_moves_cm'})[:900])
