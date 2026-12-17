"""Pickaxe clearance at the wrist (brief gate: pickaxe clear of the body, legs and floor): per clip, at every key of
B_R_Hand's rotation channel, the smallest lift (a world rotation at the wrist about cross(haft, up), turning the
head end up, 1 deg steps up to MAX) that keeps the pickaxe FLOOR above the floor and at most TOL inside the mesh (right
forearm/hand/finger vertices excluded); spread to the neighbouring keys (max filter, Gaussian, wrap on loops, never
below the solve) and applied as a local post-rotation of B_R_Hand. Clips in SKIP_FLOOR (lying on the floor) only take
the body test and a floor test on the head end (the weapon may rest on the floor: FLOOR_LIE).
Usage: prop_clear_c.py <glb> <pickaxe glb> <out glb> [clip,clip ...]"""
import json
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

SRC, PICK, OUT = sys.argv[1:4]
CLIPS = sys.argv[4].split(',') if len(sys.argv) > 4 else None
TOL, MAX, GRIP_EXCL, FLOOR, FLOOR_LIE = 0.003, 75.0, 0.09, 0.02, -0.005
LOOPS = {'Standing', 'Walking', 'Walk2', 'Running', 'Jog', 'Sprint', 'Fidget'}
SKIP_FLOOR = {'Death', 'Dead'}
MAX_CLIP = {'Death': 40.0, 'Dead': 40.0}          # lying: a held weapon cannot clear the floor everywhere
g = Glb(SRC)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pk = Glb(PICK)
pa = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
pp = pa[np.linalg.norm(pa, axis=1) > GRIP_EXCL]
near = pa[np.linalg.norm(pa, axis=1) < 0.15]
c0 = near - near.mean(0)
axis = np.linalg.eigh(c0.T @ c0)[1][:, -1]
if axis @ (pa.mean(0) - near.mean(0)) < 0:
    axis = -axis                                         # toward the head
dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), np.argmax(p['weights'], 1)] for p in m.primitives])
domn = np.array([jn[k] for k in dom])
low_r = np.array([n.startswith('B_R_') and any(a in n for a in ('Forearm', 'Hand', 'Finger')) for n in domn])
hand, sock = ni['B_R_Hand'], ni['Sword_R']


def bad(W, clip):
    S = W[sock]
    qa = pa @ S[:3, :3].T + S[:3, 3]
    floor = FLOOR_LIE if clip in SKIP_FLOOR else FLOOR
    if qa[:, 1].min() < floor:
        return True
    q = pp @ S[:3, :3].T + S[:3, 3]
    sk = m.skinned_positions(W)
    pts = np.concatenate([p for p, _ in sk])
    nrm = np.zeros_like(pts)
    off = 0
    for p, t in sk:
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        for k in range(3):
            np.add.at(nrm, t[:, k] + off, fn)
        off += len(p)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    o = ~low_r
    d, i = cKDTree(pts[o]).query(q)
    sd = np.einsum('ij,ij->i', q - pts[o][i], nrm[o][i])
    return bool(((sd < -TOL) & (d < 0.06)).any())


def lift_delta(W, th):
    d = W[sock][:3, :3] @ axis
    ax = np.cross(d, [0, 1.0, 0])
    if np.linalg.norm(ax) < 1e-6:
        return np.eye(3)
    ax /= np.linalg.norm(ax)
    a = np.radians(th)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    R = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
    Rh = W[hand][:3, :3]
    return Rh.T @ R @ Rh


rep = {}
for anim in g.json['animations']:
    clip = anim.get('name')
    if CLIPS and clip not in CLIPS:
        continue
    smp = next(anim['samplers'][c['sampler']] for c in anim['channels']
               if c['target']['node'] == hand and c['target']['path'] == 'rotation')
    times = g.accessor(smp['input'])[:, 0]
    qs = g.accessor(smp['output']).astype(float)
    ang = np.zeros(len(times))
    for k, t in enumerate(times):
        loc = m.sample(clip, float(t))
        W = m.world(loc)
        if not bad(W, clip):
            continue
        th = 0.0
        while th < MAX_CLIP.get(clip, MAX):
            th += 1.0
            l2 = dict(loc)
            tr, q, sc = l2.get(hand, m.rest[hand])
            l2[hand] = [tr, matrix_quaternion(quaternion_matrix(q / np.linalg.norm(q)) @ lift_delta(W, th)), sc]
            if not bad(m.world(l2), clip):
                break
        ang[k] = th
    if not ang.any():
        rep[clip] = {'max_deg': 0.0}
        print(clip, rep[clip], flush=True)
        continue
    mode = 'wrap' if clip in LOOPS else 'nearest'
    sm = np.maximum(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(ang, 5, mode=mode), 1.5, mode=mode), ang)
    if clip in LOOPS:
        sm[0] = sm[-1] = max(sm[0], sm[-1])
    out = []
    for k, t in enumerate(times):
        q = qs[k] / np.linalg.norm(qs[k])
        if sm[k] < 1e-6:
            out.append(q)
            continue
        W = m.world(m.sample(clip, float(t)))
        nq = matrix_quaternion(quaternion_matrix(q) @ lift_delta(W, sm[k]))
        out.append(nq if np.dot(nq, q) >= 0 else -nq)
    smp['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
    m = Model(g)
    rep[clip] = {'max_deg': round(float(sm.max()), 1), 'keys_moved': int((sm > 1e-6).sum()), 'keys': len(times),
                 'unsolved_keys': int((ang >= MAX_CLIP.get(clip, MAX)).sum())}
    print(clip, rep[clip], flush=True)
g.json['buffers'][0]['byteLength'] = len(g.bin)
g.write(OUT)
json.dump(rep, open(OUT + '.propclear.json', 'w'), indent=1)
