"""L6 copy of arm_clear_rob.py: the prop is tested on the side of the hand its socket hangs from (the original
tests it on the right only); otherwise unchanged.

Arm clearance (brief gate: forearms, hands and the pickaxe clear of the body, legs and boot): per clip and arm, at
every key of the upper arm's rotation channel, the smallest abduction (rotation of the upper arm about the pelvis's
forward axis at the shoulder, away from the body; 0.5 deg steps up to MAX) that takes that arm's forearm, hand and
finger vertices (and on the right the pickaxe beyond GRIP_EXCL from the grip) out of the rest of the mesh (all
primitives, the arm's own vertices excluded) to at most TOL deep; the angles are spread to the neighbouring keys
(max filter, then a Gaussian over the key times, never below the solved value) and applied as a local post-rotation.
Inside test: nearest body vertex (posed) and its vertex normal, behind it and within 6 cm.
Usage: arm_clear_rob.py <glb> <prop glb> <out glb> <socket> <sides LR|R|L> [clip,clip ...]

Copied from rob_zombie_claude/tier_c/scripts/arm_clear_c.py (L8) with the socket and the sides as arguments, for
the Titan: its sword, moved into the palm channel, swings into the right thigh in the walks. Solved at the keys and
on a 96 fps grid between them (a key takes the largest angle within its two intervals)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

SRC, PICK, OUT = sys.argv[1:4]
SOCKET, SIDES = sys.argv[4], sys.argv[5]
CLIPS = sys.argv[6].split(',') if len(sys.argv) > 6 else None
TOL, MAX, GRIP_EXCL, STEP = 0.003, 30.0, 0.09, 0.5
LOOPS = {'Standing', 'Walking', 'Walk2', 'Running', 'Jog', 'Sprint', 'Fidget'}
g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pk = Glb(PICK)
pp = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
pp = pp[np.linalg.norm(pp, axis=1) > GRIP_EXCL]
# vertex classes over the concatenated primitives
dom = np.concatenate([pr['joints'][np.arange(len(pr['joints'])), np.argmax(pr['weights'], 1)] for pr in m.primitives])
domn = np.array([jn[k] for k in dom])
ARM = ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger', 'Twist')
LOW = ('Forearm', 'Hand', 'Finger')
side_arm = {s: np.array([n.startswith(f'B_{s}_') and any(a in n for a in ARM) for n in domn]) for s in 'LR'}
side_low = {s: np.array([n.startswith(f'B_{s}_') and any(a in n for a in LOW) for n in domn]) for s in 'LR'}
sock = ni[SOCKET]
PROP_SIDE = 'L' if names[m.parent[sock]].startswith('B_L_') else 'R'   # L6: the prop on its own hand's side


def posed(W):
    pts = np.concatenate([p for p, _ in m.skinned_positions(W)])
    nrm = np.zeros_like(pts)
    off = 0
    for p, t in m.skinned_positions(W):
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        for c in range(3):
            np.add.at(nrm, t[:, c] + off, fn)
        off += len(p)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    return pts, nrm


def depth(W, s):
    pts, nrm = posed(W)
    q = pts[side_low[s]]
    if s == PROP_SIDE:
        q = np.concatenate([q, pp @ W[sock][:3, :3].T + W[sock][:3, 3]])
    other = ~side_arm[s]
    tree = cKDTree(pts[other])
    d, i = tree.query(q, k=1)
    v = q - pts[other][i]
    sd = np.einsum('ij,ij->i', v, nrm[other][i])
    ins = (sd < 0) & (d < 0.06)
    return float((-sd[ins]).max()) if ins.any() else 0.0


def channel(anim, node):
    for ch in anim['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == 'rotation':
            return anim['samplers'][ch['sampler']]
    return None


rep = {}
for anim in g.json['animations']:
    clip = anim.get('name')
    if CLIPS and clip not in CLIPS:
        continue
    rep[clip] = {}
    for s in SIDES:
        ua = ni[f'B_{s}_UpperArm']
        smp = channel(anim, ua)
        times = g.accessor(smp['input'])[:, 0]
        qs = g.accessor(smp['output']).astype(float)
        # solve on a dense grid (--fps 96 of the gates) as well as the keys: other channels keyed more finely can push
        # the prop in between the upper arm's keys; a key takes the largest angle solved within its two intervals
        dense = np.union1d(times, np.arange(0.0, float(times[-1]) + 1e-9, 1.0 / 96.0))
        ang = np.zeros(len(dense))
        before = []
        for k, t in enumerate(dense):
            loc = m.sample(clip, float(t))
            W = m.world(loc)
            d0 = depth(W, s)
            before.append(d0)
            if d0 <= TOL:
                continue
            fwd = W[ni['B_Pelvis']][:3, :3] @ np.linalg.inv(m.world({})[ni['B_Pelvis']][:3, :3]) @ np.array([0, 0, 1.0])
            sign = 1.0 if s == 'L' else -1.0
            th = 0.0
            while th < MAX:
                th += STEP
                a = np.radians(th) * sign
                K = np.array([[0, -fwd[2], fwd[1]], [fwd[2], 0, -fwd[0]], [-fwd[1], fwd[0], 0]])
                R = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
                Rua = W[ua][:3, :3]
                delta = Rua.T @ R @ Rua
                l2 = dict(loc)
                tr, q, sc = l2.get(ua, m.rest[ua])
                l2[ua] = [tr, matrix_quaternion(quaternion_matrix(q / np.linalg.norm(q)) @ delta), sc]
                if depth(m.world(l2), s) <= TOL:
                    break
            ang[k] = th
        ang = np.array([ang[(dense >= times[max(k - 1, 0)] - 1e-9) & (dense <= times[min(k + 1, len(times) - 1)] + 1e-9)].max()
                        for k in range(len(times))])
        if not ang.any():
            rep[clip][s] = {'max_deg': 0.0, 'before_cm': round(max(before) * 100, 2)}
            continue
        # spread: max over +-2 keys, Gaussian (sigma 1.5 keys), never below the solve
        mode = 'wrap' if clip in LOOPS else 'nearest'
        sm = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(ang, 5, mode=mode), 1.5, mode=mode)
        sm = np.maximum(sm, ang)
        if clip in LOOPS:                          # the loop's first and last keys are the same pose
            sm[0] = sm[-1] = max(sm[0], sm[-1])
        out = []
        for k, t in enumerate(times):
            if sm[k] < 1e-6:
                out.append(qs[k])
                continue
            loc = m.sample(clip, float(t))
            W = m.world(loc)
            fwd = W[ni['B_Pelvis']][:3, :3] @ np.linalg.inv(m.world({})[ni['B_Pelvis']][:3, :3]) @ np.array([0, 0, 1.0])
            a = np.radians(sm[k]) * (1.0 if s == 'L' else -1.0)
            K = np.array([[0, -fwd[2], fwd[1]], [fwd[2], 0, -fwd[0]], [-fwd[1], fwd[0], 0]])
            R = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
            Rua = W[ua][:3, :3]
            q = qs[k] / np.linalg.norm(qs[k])
            nq = matrix_quaternion(quaternion_matrix(q) @ (Rua.T @ R @ Rua))
            if np.dot(nq, q) < 0:
                nq = -nq
            out.append(nq)
        smp['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
        rep[clip][s] = {'max_deg': round(float(sm.max()), 1), 'keys_moved': int((sm > 1e-6).sum()), 'keys': len(times),
                        'before_cm': round(max(before) * 100, 2)}
        m = Model(g)
    print(clip, rep[clip], flush=True)
g.json['buffers'][0]['byteLength'] = len(g.bin)
g.write(OUT)
json.dump(rep, open(OUT + '.armclear.json', 'w'), indent=1)
