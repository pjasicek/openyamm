#!/usr/bin/env python3
"""The scythe held upright in the right hand (gltf venv), on a finished body GLB (clips, LODs and all; only the right
arm's rotation keys, the fist and the socket node change).

Maestro (xm1024, standing_views.png) holds the scythe upright beside him, the arm out from the body, the fist at hip
height and the blade forward over his head. MM9's STAGE1DEMON clips let the arm hang, which would carry a fisted
haft level (a hanging fist's axis runs forward), so the right arm takes a hold pose:

1. Hold pose (solved once on Standing's first frame): local rotation offsets of R UpperArm, R Forearm and R Hand
   (least squares) that put the socket (grip_solve_ex.py's frame on R Hand) at TARGET (beside the hip, out from the
   thigh and a little forward, the butt just above the floor), its +Y (the haft) straight up and its +Z (the blade)
   forward; small wrist and forearm offsets are preferred.
2. Per clip: R UpperArm and R Forearm = hold * (clip's own change from Standing's first frame)^K, so the arm keeps
   part of every clip's motion (the walk's swing, a hit's jolt) and the haft stays near upright; R Hand = hold *
   change^KH. CLIPS lists K per clip; Death blends from the hold to the clip's own arm over DEATH_BLEND (the fall
   keeps MM9's arm; death_drop_ex.py lets the scythe fall) and Dead is the clip's own.
3. Helper twist bones (R UpperArm_h, R Forearm_h, R Hand_h) re-keyed with the 0.5 rule (half of the main bone's
   change from its rest), as half_keys.py does.
4. The fist: every clip's 15 right finger joints held at the solved quaternions (constant keys), as fist_dv.py.
5. The socket node Scythe (child of Bip01 R Hand) at the solved local transform.
Usage: hold_ex.py <in glb> <out glb> <grip json> [report json]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from pygltflib import GLTF2, Accessor, BufferView, Node, AnimationChannel, AnimationChannelTarget, AnimationSampler
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion

src, dst, gj = sys.argv[1:4]
REP = sys.argv[4] if len(sys.argv) > 4 else str(HERE / 'work' / 'hold.json')
TARGET = np.array([-0.43, 1.32, 0.20])           # socket origin in Standing's first frame (model space, metres)
BLADE = np.array([-0.25, 0.0, 1.0])              # wanted blade direction (forward, a little outward)
# K, KH per clip. AttackMelee takes the whole of MM9's right-arm attack on the hold (K 1): the arm rises out to the
# side and comes down across the body, which carries the scythe from high right to low left in front of him, a
# diagonal reaping cut (the scythe swing; anim_library's one-handed slashes were checked, see README).
CLIPS = {'AttackMelee': (1.0, 1.0), 'Standing': (0.35, 0.1), 'Walking': (0.2, 0.1), 'Running': (0.25, 0.1), 'Fidget': (0.35, 0.1),
         'Fidget2': (0.35, 0.1), 'Taunt': (0.45, 0.15), 'Block': (0.45, 0.15), 'AttackMelee2': (0.5, 0.15),
         'AttackRanged': (0.5, 0.15), 'DodgeLeft': (0.4, 0.1), 'DodgeRight': (0.4, 0.1), 'Hit': (0.45, 0.15),
         'Hit2': (0.45, 0.15), 'Backpedal': (0.2, 0.1), 'BackpedalRun': (0.25, 0.1), 'Death': (0.5, 0.15)}
DEATH_BLEND = (0.15, 0.7)
S = 'Bip01 R '


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def qpow(q, k):
    q = q if q[3] >= 0 else -q
    ang = 2 * np.arccos(np.clip(q[3], -1, 1)); s = np.sin(ang / 2)
    ax = q[:3] / s if s > 1e-8 else np.zeros(3)
    return np.r_[ax * np.sin(ang * k / 2), np.cos(ang * k / 2)]


def qrv(v):
    a = np.linalg.norm(v)
    return np.r_[v / a * np.sin(a / 2), np.cos(a / 2)] if a > 1e-12 else np.array([0, 0, 0, 1.0])


def slerp(a, b, t):
    if a @ b < 0: b = -b
    d = np.clip(a @ b, -1, 1)
    if d > 0.9995:
        r = a + (b - a) * t; return r / np.linalg.norm(r)
    th = np.arccos(d); return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


grip = json.load(open(gj))
model = Model(Glb(src)); doc = model.glb.json
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
UA, FA, HD = ix[S + 'UpperArm'], ix[S + 'Forearm'], ix[S + 'Hand']
Lsock = np.eye(4); Lsock[:3, :3] = quaternion_matrix(grip['socket_local_rotation'])[:3, :3] * grip['socket_local_scale']
Lsock[:3, 3] = grip['socket_local_translation']
loc0 = model.sample('Standing', 0.0)


def pose(offs, loc=loc0):
    l2 = dict(loc)
    for b, rv in zip((UA, FA, HD), offs):
        t, q = loc[b][0], loc[b][1]
        l2[b] = (t, qmul(q, qrv(rv))) + tuple(loc[b][2:])
    return l2


def socket_world(l2):
    W = model.world(l2); M = W[HD] @ Lsock
    return M, W


up = np.array([0, 1.0, 0]); bl = BLADE / np.linalg.norm(BLADE)


def resid(x):
    offs = x.reshape(3, 3)
    M, W = socket_world(pose(offs))
    R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
    r = list((M[:3, 3] - TARGET) * 20)                       # 5 cm ~ 1
    r += list((R[:, 1] - up) * 4)                            # haft upright
    r += list((R[:, 2] - bl) * 1.5)                          # blade forward
    r += list(offs[2] * 0.6)                                 # wrist offset small
    r += list(offs[1] * 0.15) + list(offs[0] * 0.1)
    return np.array(r)


best = None
for seed in range(12):
    x0 = np.random.default_rng(seed).normal(scale=0.6, size=9) if seed else np.zeros(9)
    s = least_squares(resid, x0, method='lm', max_nfev=4000)
    if best is None or s.cost < best.cost:
        best = s
offs = best.x.reshape(3, 3)
M, W = socket_world(pose(offs))
R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
rep = {'target': TARGET.tolist(), 'socket_at': np.round(M[:3, 3], 4).tolist(),
       'haft_tilt_deg': round(float(np.degrees(np.arccos(np.clip(R[:, 1] @ up, -1, 1)))), 1),
       'blade_err_deg': round(float(np.degrees(np.arccos(np.clip(R[:, 2] @ bl, -1, 1)))), 1),
       'offsets_deg': {nm: round(float(np.degrees(np.linalg.norm(o))), 1) for nm, o in zip(('UpperArm', 'Forearm', 'Hand'), offs)}}
print('HOLD', rep, flush=True)
Hq = {b: qmul(loc0[b][1], qrv(o)) for b, o in zip((UA, FA, HD), offs)}
S0 = {b: np.array(loc0[b][1], float) for b in (UA, FA, HD)}

# ---- rewrite keys
g = GLTF2().load(src); blob = bytearray(g.binary_blob())


def acc(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]; n = {'SCALAR': 1, 'VEC4': 4, 'VEC3': 3}[a.type]
    return np.frombuffer(bytes(blob), 'f4', a.count * n, (bv.byteOffset or 0) + (a.byteOffset or 0)).reshape(a.count, n).astype(np.float64)


def put(arr, typ='VEC4', minmax=False):
    global blob
    while len(blob) % 4: blob.append(0)
    o_ = len(blob); d = np.asarray(arr, 'f4').tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o_, byteLength=len(d)))
    a = Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type=typ)
    if minmax:
        a.min = [float(np.min(arr))]; a.max = [float(np.max(arr))]
    g.accessors.append(a)
    return len(g.accessors) - 1


rest = {i: np.array(doc['nodes'][i].get('rotation', [0, 0, 0, 1]), float) for i in range(len(names))}
helpers = {UA: ix[S + 'UpperArm_h'], FA: ix[S + 'Forearm_h'], HD: ix[S + 'Hand_h']}
fist = {ix[k]: np.array(q, float) for k, q in grip['quats'].items()}
done = {}
for an in g.animations:
    k_arm = CLIPS.get(an.name)
    rot = {ch.target.node: an.samplers[ch.sampler] for ch in an.channels if ch.target.path == 'rotation'}
    if k_arm is not None:
        K, KH = k_arm
        ts = acc(rot[UA].input)[:, 0]
        for b in (FA, HD):
            if rot[b].input != rot[UA].input:
                raise SystemExit(f'{an.name}: arm tracks do not share key times')
        Q = {b: acc(rot[b].output).copy() for b in (UA, FA, HD)}
        for k, t in enumerate(ts):
            for b in (UA, FA, HD):
                d = qmul(qinv(S0[b]), Q[b][k])
                h = qmul(Hq[b], qpow(d, KH if b == HD else K))
                if an.name == 'Death':
                    u = np.clip((t - DEATH_BLEND[0]) / (DEATH_BLEND[1] - DEATH_BLEND[0]), 0, 1); u = u * u * (3 - 2 * u)
                    h = slerp(h, Q[b][k], u)
                Q[b][k] = h
        for b in (UA, FA, HD):
            rot[b].output = put(Q[b])
            hb = helpers[b]
            if hb in rot:
                if rot[hb].input != rot[b].input:
                    raise SystemExit(f'{an.name}: helper keys differ')
                r_ = rest[b]
                Qh = np.array([qmul(r_, qpow(qmul(qinv(r_), q), 0.5)) for q in Q[b]])
                rot[hb].output = put(Qh)
        done[an.name] = len(ts)
    # the fist in every clip
    tin = rot[UA].input if UA in rot else next(iter(rot.values())).input
    n_ = g.accessors[tin].count
    for j, q in fist.items():
        out = put(np.tile(q, (n_, 1)))
        if j in rot:
            if g.accessors[rot[j].input].count == n_:
                rot[j].output = out
            else:
                rot[j].input = tin; rot[j].output = out
        else:
            an.samplers.append(AnimationSampler(input=tin, output=out, interpolation='LINEAR'))
            an.channels.append(AnimationChannel(sampler=len(an.samplers) - 1, target=AnimationChannelTarget(node=j, path='rotation')))
# the socket node
sock = [i for i, n in enumerate(g.nodes) if n.name == 'Scythe']
nd = Node(name='Scythe', translation=[float(x) for x in grip['socket_local_translation']],
          rotation=[float(x) for x in grip['socket_local_rotation']], scale=[float(grip['socket_local_scale'])] * 3)
if sock:
    g.nodes[sock[0]] = nd
else:
    g.nodes.append(nd); hand = g.nodes[HD]
    hand.children = (hand.children or []) + [len(g.nodes) - 1]
g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(dst)
rep['clips'] = done
json.dump(rep, open(REP, 'w'), indent=1)
print('HOLDKEYS', done)
