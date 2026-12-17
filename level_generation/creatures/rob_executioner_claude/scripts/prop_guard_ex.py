#!/usr/bin/env python3
"""Keep the held scythe out of the floor and the body in the living clips (gltf venv; after hold_ex.py).

A 2 m haft held at its upper wrap reaches 1.2 m below the fist, so a crouch, a dodge or a fidget puts the butt into
the floor or the haft into a thigh. Per clip (all but Death and Dead, which death_drop_ex.py handles), the right
hand's track resampled at 48 fps (its helper R Hand_h with it, 0.5 rule), at each of those keys: the body skinned,
the prop (LOD0 vertices and triangle centres) placed on its socket; if the prop's lowest point is under FLOOR or a
prop point is more than BODY inside the body's outer surface (the holding hand and forearm left out), the hand turns
about the wrist by the least angle that clears both, searched about two world axes (the pelvis' forward axis: the
haft leans out sideways; its lateral axis: the haft leans forward or back), both signs, up to MAX deg. Per-key
rotation vectors (in the forearm's frame): keys that need a turn keep their own, the others ease in and out from the
nearest one over WIDEN s (taper()). scythe_ex.sh runs it three times: each pass sees what the last left.
Usage: prop_guard_ex.py <in glb> <out glb> <prop glb> [report json]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from pygltflib import GLTF2, Accessor, BufferView
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model, trs_matrix, quaternion_matrix  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402
from outer_surface import outer_faces  # noqa: E402
from glb_mesh import read_mesh  # noqa: E402

src, dst, propf = sys.argv[1:4]
REP = sys.argv[4] if len(sys.argv) > 4 else str(HERE / 'work' / 'prop_guard.json')
FLOOR, BODY, MAX, WIDEN = 0.015, 0.006, 70.0, 0.15
SKIP = ('Death', 'Dead')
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


def taper(ts, rvs, mag):
    """Keys that need a turn keep their own; the others ease in and out from the nearest key that does (raised
    cosine over WIDEN s). Taking the largest turn nearby instead put one key's axis on its neighbours, which needed
    another (the arms came out worse between keys)."""
    out = rvs.copy(); need = np.where(mag > 0)[0]
    for k in np.where(mag == 0)[0]:
        j = need[np.argmin(np.abs(ts[need] - ts[k]))]
        out[k] = rvs[j] * (0.5 + 0.5 * np.cos(np.pi * min(1.0, abs(ts[j] - ts[k]) / WIDEN)))
    return out


def qrv(v):
    a = np.linalg.norm(v)
    return np.r_[v / a * np.sin(a / 2), np.cos(a / 2)] if a > 1e-12 else np.array([0, 0, 0, 1.0])


def rotm(axis, ang):
    axis = axis / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


m = Model(Glb(src)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}; jn = [names[j] for j in m.joints]
P0 = m.primitives; USE = [k for k, pr in enumerate(P0) if pr['node'] == P0[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P0[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
HOLD = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Forearm')
held = np.array([' R ' in d and any(k in d for k in HOLD) for d in dom])
rest = np.concatenate([m.skinned_positions(m.world({}))[k][0] for k in USE])
body = np.where(~held[tris].any(1))[0]; body = body[outer_faces(rest, tris, body)]
PP, _, _, PT = read_mesh(propf); pts0 = np.r_[PP, PP[PT].mean(1)]
si = ix['Scythe']; nd = doc['nodes'][si]
Ls = trs_matrix(nd.get('translation', [0, 0, 0]), nd.get('rotation', [0, 0, 0, 1]), nd.get('scale', [1, 1, 1]))
HD, FA = ix[S + 'Hand'], ix[S + 'Forearm']; HH = ix[S + 'Hand_h']


def depth(pts, X):
    T = X[tris[body]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    tree = cKDTree((a + b + c) / 3)
    dd, near = tree.query(pts, k=12, distance_upper_bound=0.25)
    ok = np.isfinite(dd[:, 0]); res = np.zeros(len(pts))
    if not ok.any(): return res
    p = pts[ok]; nr = near[ok]; nr = np.where(nr >= len(T), nr[:, :1], nr)
    rp = np.repeat(p, nr.shape[1], 0)
    q, _ = closest_on_triangles(rp, a[nr.ravel()], b[nr.ravel()], c[nr.ravel()])
    d = np.linalg.norm(rp - q, axis=1).reshape(nr.shape); best = d.argmin(1); rows = np.arange(len(p))
    cp = q.reshape(*nr.shape, 3)[rows, best]; nn = n[nr[rows, best]]
    side = np.einsum('ij,ij->i', p - cp, nn)
    dd = d[rows, best]               # inside: behind the face within a 45 deg cone (the arm-hand gate's test), <= 12 cm
    res[ok] = np.where((side < 0) & (-side >= 0.7071 * dd) & (dd <= 0.12), -side, 0.0)
    return res


g = GLTF2().load(src); blob = bytearray(g.binary_blob())


def acc(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]; n = {'SCALAR': 1, 'VEC4': 4, 'VEC3': 3}[a.type]
    return np.frombuffer(bytes(blob), 'f4', a.count * n, (bv.byteOffset or 0) + (a.byteOffset or 0)).reshape(a.count, n).astype(np.float64)


def put(arr):
    global blob
    while len(blob) % 4: blob.append(0)
    o_ = len(blob); d = np.asarray(arr, 'f4').tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o_, byteLength=len(d)))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type='VEC4'))
    return len(g.accessors) - 1


def put_times(ts):
    global blob
    while len(blob) % 4: blob.append(0)
    o_ = len(blob); d = np.asarray(ts, 'f4').tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o_, byteLength=len(d)))
    g.accessors.append(Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(ts), type='SCALAR',
                                min=[float(ts[0])], max=[float(ts[-1])]))
    return len(g.accessors) - 1


rest_h = np.array(doc['nodes'][HD].get('rotation', [0, 0, 0, 1]), float)
report = {}
angles = np.radians(np.r_[np.arange(2.5, MAX + 0.1, 2.5)])
for an in g.animations:
    if an.name in SKIP:
        continue
    rot = {ch.target.node: an.samplers[ch.sampler] for ch in an.channels if ch.target.path == 'rotation'}
    # the hand's track resampled at 48 fps first, so each sample's turn goes on its own key
    end = float(acc(rot[HD].input)[-1, 0])
    ts = np.unique(np.r_[np.arange(0, end, 1 / 48), end])
    Qh = np.array([np.asarray(m.sample(an.name, float(t))[HD][1], float) for t in ts])
    for k in range(1, len(Qh)):
        if Qh[k] @ Qh[k - 1] < 0: Qh[k] = -Qh[k]
    rvs = np.zeros((len(ts), 3)); before = []; after = []
    for k, t in enumerate(ts):
        loc = m.sample(an.name, float(t)); W = m.world(loc)
        sp = m.skinned_positions(W); X = np.concatenate([sp[q][0] for q in USE])
        Hw = W[HD]; Fr = W[FA][:3, :3] / np.linalg.norm(W[FA][:3, :3], axis=0)
        M = Hw @ Ls; base = pts0 @ M[:3, :3].T + M[:3, 3]
        def viol(Q):
            return max(0.0, FLOOR - float(Q[:, 1].min())), max(0.0, float(depth(Q, X).max()) - BODY)
        v0 = viol(base); before.append(v0)
        if v0 == (0.0, 0.0):
            after.append(v0); continue
        pel = W[ix['Bip01 Pelvis']][:3, :3]
        lat = W[ix['Bip01 L Thigh']][:3, 3] - W[ix['Bip01 R Thigh']][:3, 3]; lat /= np.linalg.norm(lat)
        fwd = np.cross(lat, [0, 1, 0]); fwd /= np.linalg.norm(fwd)
        wrist = Hw[:3, 3]; best = None
        for ang in angles:
            for axis in (fwd, -fwd, lat, -lat):
                R = rotm(axis, ang); Q = (base - wrist) @ R.T + wrist
                v = viol(Q)
                score = v[0] * 10 + v[1] * 10
                if best is None or score < best[0] - 1e-9:
                    best = (score, axis, ang, v)
                if score == 0:
                    break
            if best[0] == 0:
                break
        _, axis, ang, v = best; after.append(v)
        rvs[k] = Fr.T @ (axis * ang)               # rotation vector in the forearm's frame
    mag = np.linalg.norm(rvs, axis=1)
    if mag.max() > 0:
        sm = taper(ts, rvs, mag)
        for k in range(len(ts)):
            if np.linalg.norm(sm[k]) > 1e-9:
                Qh[k] = qmul(qrv(sm[k]), Qh[k])
        tin = put_times(ts)
        rot[HD].input = tin; rot[HD].output = put(Qh)
        if HH in rot:
            Qhh = np.array([qmul(rest_h, qpow(qmul(qinv(rest_h), q), 0.5)) for q in Qh])
            rot[HH].input = tin; rot[HH].output = put(Qhh)
    b0 = np.array(before); a0 = np.array(after)
    report[an.name] = {'keys_fixed': int((np.linalg.norm(rvs, axis=1) > 0).sum()), 'max_turn_deg': round(float(np.degrees(mag.max())), 1),
                       'floor_before_cm': round(float(b0[:, 0].max()) * 100, 1), 'body_before_cm': round(float(b0[:, 1].max()) * 100, 1),
                       'floor_left_cm': round(float(a0[:, 0].max()) * 100, 1), 'body_left_cm': round(float(a0[:, 1].max()) * 100, 1)}
    print('GUARD', an.name, report[an.name], flush=True)
g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(dst)
json.dump(report, open(REP, 'w'), indent=1)
