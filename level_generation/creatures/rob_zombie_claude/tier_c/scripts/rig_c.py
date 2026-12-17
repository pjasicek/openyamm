"""Tier C skeleton and clips on a copy of the base GLB (brief decisions 5-7); meshes untouched (splice_c.py replaces
them).
- Right fingers: rests and inverse binds redefined as the mirror of the left (the new right hand is the left one
  mirrored by build_body.py's transform T, det -1): W_Rk = T W_Lk F, F = diag(-1, 1, 1, 1). Children's locals are
  F L F (translation (-x, y, z), quaternion (x, -y, -z, w)); a finger root's local under B_R_Hand is
  inv(W_RH) VH (F L F) with VH = T W_LH F (W_RH: B_R_Hand's bind; the new hand is bound rigidly to it).
- Right finger channels in every clip: the left fist's channels mirrored that way (the base's solved fist), then
  optionally curled further by CURL (json from grip_c.py: per finger chain an extra fraction of the rest->fist
  rotation) to close on the thinner haft.
- Sword_R: a joint under B_R_Hand at the mirrored Sword frame (T W_Sword F); the pickaxe is authored in its space.
- Attack (with --mirror-attack): the base Attack mirrored about the body midplane x = XM: every joint's world
  rotation becomes S D S R_bind (D its world delta from bind, S the reflection) on its mirror partner; the root's
  translation mirrored; locals from the new world rotations with the base's rest translations.
Writes <out glb> and <out>.json. Usage: rig_c.py <base glb> <body npz> <out glb> [--mirror-attack] [--curl c.json]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix, trs_matrix  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
BASE, BODY, OUT = args[:3]
MIRROR_ATTACK = '--mirror-attack' in sys.argv
CURL = {}
if '--curl' in sys.argv:
    CURL = json.load(open(sys.argv[sys.argv.index('--curl') + 1]))
g = Glb(BASE)
m = Model(g)
doc = g.json
nodes = doc['nodes']
names = [n.get('name') for n in nodes]
ni = {n: i for i, n in enumerate(names)}
skin = doc['skins'][0]
joints = list(skin['joints'])
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(np.float64)
bind = {names[j]: np.linalg.inv(ibm[k]) for k, j in enumerate(joints)}
body = np.load(BODY)
T = body['transform'].astype(np.float64)
XM = float(body['xm'])
F = np.diag([-1.0, 1, 1, 1])
rest_world = m.world({})
rep = {'bind_vs_rest_max': float(max(np.abs(bind[names[j]] - rest_world[j]).max() for j in joints))}


def r_name(left):
    s = left.replace('B_L_', 'B_R_')
    return s.replace('Finger01', 'Finger0.001').replace('Finger02', 'Finger0.002')


left_fingers = [n for n in names if n and n.startswith('B_L_Finger')]
pairs = {r_name(l): l for l in left_fingers}
assert all(r in ni for r in pairs), [r for r in pairs if r not in ni]
WRH = bind['B_R_Hand']
VH = T @ bind['B_L_Hand'] @ F
C_root = np.linalg.inv(WRH) @ VH
rep['wrist_offset_m'] = float(np.linalg.norm((T @ bind['B_L_Hand'])[:3, 3] - WRH[:3, 3]))
# new binds and rests
new_bind = {r: T @ bind[l] @ F for r, l in pairs.items()}


def decompose(M):
    return M[:3, 3].copy(), matrix_quaternion(M[:3, :3])


def mirror_local(Ml):
    return F @ Ml @ F


def right_local(rname, Ml_left):
    """Right finger local matrix from the left one's local matrix."""
    parent_left = names[m.parent[ni[pairs[rname]]]]
    if parent_left == 'B_L_Hand':
        return C_root @ mirror_local(Ml_left)
    return mirror_local(Ml_left)


for r, l in pairs.items():
    Ml = trs_matrix(*m.rest[ni[l]])
    t, q = decompose(right_local(r, Ml))
    nodes[ni[r]]['translation'] = t.tolist()
    nodes[ni[r]]['rotation'] = q.tolist()
    nodes[ni[r]].pop('scale', None)
# Sword_R joint
WS = T @ bind['Sword'] @ F
t, q = decompose(np.linalg.inv(WRH) @ WS)
if 'Sword_R' not in ni:
    nodes.append({'name': 'Sword_R', 'translation': t.tolist(), 'rotation': q.tolist()})
    sr = len(nodes) - 1
    nodes[ni['B_R_Hand']].setdefault('children', []).append(sr)
    joints.append(sr)
    names.append('Sword_R')
    ni['Sword_R'] = sr
new_bind['Sword_R'] = WS
rep['sword_r_world'] = WS[:3, 3].round(4).tolist()
rep['sword_r_y_axis'] = WS[:3, 1].round(4).tolist()
# inverse binds
ib = ibm.copy()
ib = np.concatenate([ib, np.zeros((len(joints) - len(ib), 4, 4))])
for k, j in enumerate(joints):
    if names[j] in new_bind:
        ib[k] = np.linalg.inv(new_bind[names[j]])
skin['joints'] = joints
skin['inverseBindMatrices'] = g.append_accessor(ib.transpose(0, 2, 1).reshape(-1, 16), 'MAT4')


def curl_rot(rname, q_fist, q_rest):
    """Extra curl: rotate further along rest->fist by CURL[chain]."""
    chain = rname.replace('B_R_Finger', '')[:1]
    c = float(CURL.get(chain, 0.0))
    if abs(c) < 1e-6:
        return q_fist
    Rr, Rf = quaternion_matrix(q_rest), quaternion_matrix(q_fist)
    D = Rf @ Rr.T
    ang = np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))
    if ang < 1e-6:
        return q_fist
    w = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]) / (2 * np.sin(ang))
    a2 = ang * c
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    E = np.eye(3) + np.sin(a2) * K + (1 - np.cos(a2)) * K @ K
    return matrix_quaternion(E @ Rf)


def set_channel(anim, node, path, times, values):
    for ch in anim['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == path:
            s = anim['samplers'][ch['sampler']]
            break
    else:
        anim['samplers'].append({'interpolation': 'LINEAR'})
        s = anim['samplers'][-1]
        anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': node, 'path': path}})
    s['input'] = g.append_accessor(np.asarray(times, np.float32).reshape(-1, 1), 'SCALAR')
    s['output'] = g.append_accessor(np.asarray(values, np.float32), 'VEC3' if path == 'translation' else 'VEC4')
    s['interpolation'] = 'LINEAR'


# rest local of right fingers (for curl): the mirrored rest
rest_q = {r: np.array(nodes[ni[r]]['rotation']) for r in pairs}
fist_rest_q = {}


def mirror_attack(anim_index):
    """The clip mirrored about x = XM onto mirror partners (see the module doc)."""
    anim = doc['animations'][anim_index]
    clip = anim.get('name')
    times = m.clip_times(clip)
    S = np.eye(4)
    S[0, 0] = -1
    S[0, 3] = 2 * XM
    partner = {}
    for j in joints:
        n = names[j]
        if n is None or n == 'Sword_R':
            continue
        if n.startswith('B_L_'):
            p = r_name(n)
        elif n.startswith('B_R_'):
            p = n.replace('B_R_', 'B_L_').replace('Finger0.001', 'Finger01').replace('Finger0.002', 'Finger02')
        else:
            p = n
        partner[n] = p if p in ni else None
    skel = [j for j in m.order if j in set(joints) and names[j] != 'Sword_R' and j < len(m.rest)
            and 'Finger' not in names[j]]          # fingers keep their own channels (the left fist)
    out_r = {j: [] for j in skel}
    out_t = {j: [] for j in skel}
    for t in times:
        loc = m.sample(clip, t)
        W = m.world(loc)
        Rw = {}
        for j in skel:
            n = names[j]
            src = partner.get(n) or n
            sj = ni[src]
            D = W[sj] @ np.linalg.inv(rest_world[sj])
            D2 = S @ D @ S
            Rw[j] = D2 @ rest_world[j]
        for j in skel:
            par = m.parent[j]
            if par in Rw:
                L = np.linalg.inv(Rw[par]) @ Rw[j]
            else:
                L = np.linalg.inv(W[par]) @ Rw[j] if par >= 0 else Rw[j]
            out_r[j].append(matrix_quaternion(L[:3, :3]))
            out_t[j].append(L[:3, 3] if par not in Rw else loc.get(j, m.rest[j])[0])
    for j in skel:
        q = np.array(out_r[j])
        for k in range(1, len(q)):
            if np.dot(q[k], q[k - 1]) < 0:
                q[k] = -q[k]
        set_channel(anim, j, 'rotation', times, q)
        set_channel(anim, j, 'translation', times, np.array(out_t[j]))
    return len(times)


if MIRROR_ATTACK:
    rep['attack_keys'] = mirror_attack(m.clips['Attack'])
    m = Model(g)                        # re-read with the mirrored Attack for the finger pass
# right finger channels: the left fist mirrored, every clip
for anim in doc['animations']:
    clip = anim.get('name')
    times = m.clip_times(clip)
    for r, l in pairs.items():
        tt, qq = [], []
        for t in times:
            loc = m.sample(clip, t)
            Ml = trs_matrix(*loc.get(ni[l], m.rest[ni[l]]))
            tr, q = decompose(right_local(r, Ml))
            q = curl_rot(r, q, rest_q[r])
            if qq and np.dot(q, qq[-1]) < 0:
                q = -q
            tt.append(tr)
            qq.append(q)
        set_channel(anim, ni[r], 'translation', times, tt)
        set_channel(anim, ni[r], 'rotation', times, qq)
# ---- carry (--carry Clip=k,...): the right arm chain keeps Standing's first pose (it follows the torso, as Maestro's
# walk carries the pickaxe at the hip without a swing), blended back towards the clip's own motion by k
CARRY_CHAIN = ('B_R_Clavicle', 'B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Forearm', 'B_R_ForearmTwist', 'B_R_Hand')
if '--carry' in sys.argv:
    from glb_pose import slerp  # noqa: E402
    spec = dict(x.split('=') for x in sys.argv[sys.argv.index('--carry') + 1].split(','))
    stand = m.sample('Standing', 0.0)
    rep['carry'] = spec
    for anim in doc['animations']:
        k = spec.get(anim.get('name'))
        if k is None:
            continue
        k = float(k)
        for n in CARRY_CHAIN:
            j = ni[n]
            qs = stand.get(j, m.rest[j])[1]
            qs = qs / np.linalg.norm(qs)
            for ch in anim['channels']:
                if ch['target']['node'] == j and ch['target']['path'] == 'rotation':
                    s = anim['samplers'][ch['sampler']]
                    q = g.accessor(s['output']).astype(np.float64)
                    out = np.array([slerp(qs, v / np.linalg.norm(v), k) for v in q])
                    s['output'] = g.append_accessor(out.astype(np.float32), 'VEC4')
g.json['buffers'][0]['byteLength'] = len(g.bin)
g.write(OUT)
rep['curl'] = CURL
rep['mirror_attack'] = MIRROR_ATTACK
json.dump(rep, open(OUT + '.json', 'w'), indent=1, default=float)
print('RIG', json.dumps(rep, default=float))


# ---- wrist turn (--wrist dx,dy,dz): a constant local rotation on B_R_Hand in every clip but Attack, the smallest that
# turns Sword_R's +Y (the haft, head end) at Standing t=0 onto the given world direction; the pickaxe roll that puts
# its blade in the plane of the haft and world up (blade down) is reported
if '--wrist' in sys.argv:
    tgt = np.array([float(x) for x in sys.argv[sys.argv.index('--wrist') + 1].split(',')])
    tgt /= np.linalg.norm(tgt)
    g2 = Glb(OUT)
    m2 = Model(g2)
    n2 = [n.get('name') for n in g2.json['nodes']]
    hand, sock = n2.index('B_R_Hand'), n2.index('Sword_R')
    W = m2.world(m2.sample('Standing', 0.0))
    d = W[sock][:3, 1]
    ax = np.cross(d, tgt)
    ang = float(np.arcsin(min(np.linalg.norm(ax), 1.0)))
    if d @ tgt < 0:
        ang = np.pi - ang
    ax /= np.linalg.norm(ax)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    R = np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K
    frac = float(sys.argv[sys.argv.index('--wrist-frac') + 1]) if '--wrist-frac' in sys.argv else 1.0
    Rp = np.eye(3) + np.sin(ang * frac) * K + (1 - np.cos(ang * frac)) * K @ K
    Rh = W[hand][:3, :3]
    delta = Rh.T @ Rp @ Rh                                 # in the hand's local frame
    qd = matrix_quaternion(delta)
    skip = set(sys.argv[sys.argv.index('--wrist-skip') + 1].split(',')) if '--wrist-skip' in sys.argv else {'Attack'}
    for anim in g2.json['animations']:
        if anim.get('name') in skip:
            continue
        for ch in anim['channels']:
            if ch['target']['node'] == hand and ch['target']['path'] == 'rotation':
                s = anim['samplers'][ch['sampler']]
                q = g2.accessor(s['output']).astype(np.float64)
                out = np.array([matrix_quaternion(quaternion_matrix(v / np.linalg.norm(v)) @ delta) for v in q])
                s['output'] = g2.append_accessor(out.astype(np.float32), 'VEC4')
    # blade roll: socket frame after the turn
    Ws = W[sock][:3, :3]
    Ws2 = Rp @ Ws
    b = np.cross(tgt, np.array([1.0, 0, 0]))
    b /= np.linalg.norm(b)
    if b[1] > 0:
        b = -b
    # the rest of the turn as a tilt of the pickaxe inside the fist (socket frame), then the roll under it
    ds = Ws2.T @ tgt
    tax = np.cross([0.0, 1, 0], ds)
    tang = float(np.degrees(np.arctan2(np.linalg.norm(tax), ds[1])))
    tax = tax / max(np.linalg.norm(tax), 1e-12)
    Kt = np.array([[0, -tax[2], tax[1]], [tax[2], 0, -tax[0]], [-tax[1], tax[0], 0]])
    a_ = np.radians(tang)
    Rt = np.eye(3) + np.sin(a_) * Kt + (1 - np.cos(a_)) * Kt @ Kt
    bs = Rt.T @ (Ws2.T @ b)
    roll = float(np.degrees(np.arctan2(-bs[2], bs[0])))
    rep['pickaxe_tilt'] = [round(float(x), 4) for x in tax] + [round(tang, 2)]
    g2.json['buffers'][0]['byteLength'] = len(g2.bin)
    g2.write(OUT)
    rep['wrist'] = {'target': tgt.round(3).tolist(), 'angle_deg': round(np.degrees(ang), 1), 'skip': sorted(skip),
                    'pickaxe_roll_deg': round(roll, 1),
                    'frac': frac, 'pickaxe_tilt_axis_deg': rep['pickaxe_tilt']}
    json.dump(rep, open(OUT + '.json', 'w'), indent=1, default=float)
    print('WRIST', json.dumps(rep['wrist']))
