#!/usr/bin/env python3
"""The right fist around the whip grip. Two modes (gltf venv):
  calc <body glb> <out json>      : from the rest pose, curl the right five-finger chain into a fist about the across-palm
                                    axis and write the fist's local rotations, the grip line (centre, axis, radius) in
                                    glTF world space and the palm frame
  keys <in glb> <out glb> <json>  : every clip holds the fist (constant keys on the 15 right finger joints)
The left hand keeps the MM9 mitten motion through clips_mm9's finger_alias."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion

FINGERS = ('Index', 'Middle', 'Ring', 'Pinky')
CURL = {'Index': (62, 95, 60), 'Middle': (68, 98, 62), 'Ring': (72, 98, 62), 'Pinky': (76, 95, 58)}
THUMB = (28, 32, 45)          # opposition about the hand axis, then the two distal joints over the fingers
S = 'Bip01 R '


def unit(v):
    return v / np.linalg.norm(v)


def qaxis(axis, deg):
    t = np.radians(deg) / 2
    return np.array([*(unit(axis) * np.sin(t)), np.cos(t)])


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def circle_centre(p1, p2, p3):
    a, b = p2 - p1, p3 - p1; n = np.cross(a, b)
    return p1 + (np.dot(b, b) * np.cross(n, a) + np.dot(a, a) * np.cross(b, n)) / (2 * np.dot(n, n))


def calc(src, out):
    m = Model(Glb(src)); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
    W = m.world({})
    P = lambda n: W[ix[n]][:3, 3]
    wrist = P(S + 'Hand')
    mcp = {f: P(S + f + '1') for f in FINGERS}
    h = unit(np.mean(list(mcp.values()), 0) - wrist)
    a = mcp['Pinky'] - mcp['Index']; a = unit(a - h * (a @ h))
    tip = P(S + 'Middle3'); n = np.cross(h, a)
    # the palm side: where the relaxed middle finger already bends
    if (tip - (mcp['Middle'] + h * ((tip - mcp['Middle']) @ h))) @ n < 0:
        n = -n
    sign = 1.0 if np.cross(a, h) @ n > 0 else -1.0
    local = {}
    for f in FINGERS:
        for j, deg in enumerate(CURL[f], 1):
            nm = S + f + str(j); R = W[ix[nm]][:3, :3]
            q = m.rest[ix[nm]][1]
            local[nm] = qmul(q, qaxis(R.T @ a, sign * deg))
    # thumb: searched so its tip lies over the index finger's middle joint, outside the grip
    pose0 = {ix[k]: [m.rest[ix[k]][0], v, m.rest[ix[k]][2]] for k, v in local.items()}
    W1 = m.world(pose0)
    t1, t2, t3 = P(S + 'Thumb1'), P(S + 'Thumb2'), P(S + 'Thumb3')
    t4 = t3 + unit(t3 - t2) * np.linalg.norm(t3 - t2) * 0.9
    i2 = W1[ix[S + 'Index2']][:3, 3]; m2 = W1[ix[S + 'Middle2']][:3, 3]
    gc = np.mean([W1[ix[S + f + '2']][:3, 3] for f in FINGERS], 0)
    target = i2 + 0.35 * (m2 - i2) + unit(i2 - wrist) * 0.0 + unit(np.cross(a, h) if (np.cross(a, h) @ n) < 0 else -np.cross(a, h)) * 0.0
    out_dir = unit(i2 - circle_centre(W1[ix[S + 'Index1']][:3, 3], W1[ix[S + 'Index2']][:3, 3], W1[ix[S + 'Index3']][:3, 3]))
    target = target + out_dir * 0.018
    def rot(axis, deg):
        return quaternion_matrix(qaxis(axis, deg))[:3, :3]
    rng = np.random.default_rng(1); dirs = rng.normal(size=(400, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    ax2 = unit(np.cross(unit(t3 - t2), n))
    best = None
    for d in dirs:
        for d1 in (15, 30, 45, 60, 75):
            R1 = rot(d, d1)
            for d2 in (-50, -25, 0, 25, 50):
                R2 = rot(ax2, d2)
                for d3 in (-50, -25, 0, 25, 50):
                    R3 = rot(ax2, d3)
                    p4 = t3 + R3 @ (t4 - t3); p3 = t3
                    p4 = t2 + R2 @ (p4 - t2); p3 = t2 + R2 @ (p3 - t2)
                    p4 = t1 + R1 @ (p4 - t1); p3 = t1 + R1 @ (p3 - t1); p2 = t1 + R1 @ (t2 - t1)
                    sc = np.linalg.norm(p4 - target) + 0.002 * (abs(d2) + abs(d3)) / 25 + 0.001 * d1 / 15
                    if best is None or sc < best[0]:
                        best = (sc, d, d1, d2, d3)
    sc, d, d1, d2, d3 = best
    for nm, axw, deg in ((S + 'Thumb1', d, d1), (S + 'Thumb2', ax2, d2), (S + 'Thumb3', ax2, d3)):
        R = W[ix[nm]][:3, :3]; q = m.rest[ix[nm]][1]
        local[nm] = qmul(q, qaxis(R.T @ axw, deg))
    print('THUMB', round(sc, 4), d1, d2, d3)
    # pose the fist, then find the grip line through the curled fingers
    pose = {ix[k]: [m.rest[ix[k]][0], v, m.rest[ix[k]][2]] for k, v in local.items()}
    W2 = m.world(pose); P2 = lambda nm: W2[ix[nm]][:3, 3]
    cs, rs = [], []
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        p1, p2, p3 = P2(S + f + '1'), P2(S + f + '2'), P2(S + f + '3')
        d3 = W2[ix[S + f + '3']][:3, :3] @ m.rest[ix[S + f + '3']][0]          # tip guess: last link as long as the one before
        p4 = p3 + unit(p3 - p2) * np.linalg.norm(p3 - p2) * 0.8
        c = circle_centre(p1, p3, p4); cs.append(c)
        rs.append(np.mean([np.linalg.norm(c - p) for p in (p1, p2, p3, p4)]))
    cs = np.array(cs); centre = cs.mean(0)
    axis = unit(cs[-1] - cs[0]) if np.linalg.norm(cs[-1] - cs[0]) > 1e-3 else a
    if axis @ a < 0:
        axis = -axis
    radius = float(np.mean(rs))
    res = {'quats': {k: [float(x) for x in v] for k, v in local.items()},
           'grip_centre': centre.tolist(), 'grip_axis': axis.tolist(), 'finger_circle_radius': radius,
           'palm_h': h.tolist(), 'palm_a': a.tolist(), 'palm_n': n.tolist(), 'wrist': wrist.tolist(),
           'finger_centres': cs.tolist()}
    json.dump(res, open(out, 'w'), indent=1)
    print('FIST', json.dumps({k: res[k] for k in ('grip_centre', 'grip_axis', 'finger_circle_radius')}))


def keys(src, out, js):
    from pygltflib import GLTF2
    q = json.load(open(js))['quats']
    g = GLTF2().load(src); blob = bytearray(g.binary_blob())
    idx = {n.name: i for i, n in enumerate(g.nodes)}
    targets = {idx[k]: np.array(v, 'f4') for k, v in q.items()}
    done = 0
    for an in g.animations:
        for ch in an.channels:
            if ch.target.path != 'rotation' or ch.target.node not in targets:
                continue
            a = g.accessors[an.samplers[ch.sampler].output]; bv = g.bufferViews[a.bufferView]
            off = (bv.byteOffset or 0) + (a.byteOffset or 0)
            blob[off:off + a.count * 16] = np.tile(targets[ch.target.node], (a.count, 1)).tobytes(); done += 1
    g.set_binary_blob(bytes(blob)); g.save(out)
    print('FISTKEYS channels', done, 'clips', len(g.animations))


if __name__ == '__main__':
    if sys.argv[1] == 'calc':
        calc(*sys.argv[2:4])
    else:
        keys(*sys.argv[2:5])
