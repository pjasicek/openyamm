#!/usr/bin/env python3
"""Hand clearance on the UpperArm keys (humanoid playbook "Arm and hand gate"; smooth corrections, never per-frame
pops). The donor gargoyle has thin limbs; on our bulkier Imp a few hands sink into a raised thigh, a foot or the
wing (arm_hand_gate.py). For each named clip and side, at every key of the UpperArm rotation:
- pose the clip, find the hand vertices behind the outer body surface (faces not on that arm; exact signed distance
  to the nearest triangle, as the gate), and the push that takes the hand out: the depth-weighted mean face normal,
  scaled to the deepest point plus MARGIN;
- turn the whole arm about the shoulder by the rotation that carries the hand centroid along that push (world
  space, applied to the UpperArm's local key through its parent's world rotation).
The per-key rotations are low-passed over time (Gaussian, SIGMA keys) and rescaled to the raw peak so the contact
frames still clear; the pass repeats until the hand is out (at most ROUNDS). Other keys and clips are unchanged.
Args: <in glb> <out glb> <clip>:<L|R> ..."""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from pygltflib import GLTF2
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared'))
sys.path.insert(0, str(HERE))
from glb_pose import Glb, Model
from detached_parts_audit import closest_on_triangles
from outer_surface import outer_faces
MARGIN, SIGMA, ROUNDS, GAIN = 0.015, 2.0, int(__import__("os").environ.get("ROUNDS", 6)), float(__import__("os").environ.get("GAIN", 1.6))
IN, OUT = sys.argv[1], sys.argv[2]
JOBS, FORCE = [], {}
# <clip>:<side>[:fwd|:x,y,z|:through]  fwd or a vector: push the hand along that model-space direction instead of the
# face normals; through: against the normals (a hand through the thin wing membrane, whose normals do not say which
# side the hand came from)
# bone=NAME[,+|-]: turn that bone (a wing bone) instead of the arm, so the surface moves away from the hand: the
# contact point (hand centroid) is carried against the push (+, the default) or along it (-) about NAME's joint
BONE = {}
for a in sys.argv[3:]:
    p = a.split(':'); JOBS.append(p[:2])
    if len(p) > 2 and p[2].startswith('bone='):
        nm, _, sg = p[2][5:].partition(',')
        BONE[tuple(p[:2])] = (nm, -1.0 if sg == '-' else 1.0)
        FORCE[tuple(p[:2])] = None
    elif len(p) > 2 and p[2] == 'through':
        FORCE[tuple(p[:2])] = 'through'
    elif len(p) > 2:
        v = np.array([0, 0, 1.0]) if p[2] == 'fwd' else np.array([float(x) for x in p[2].split(',')])
        FORCE[tuple(p[:2])] = v / np.linalg.norm(v)
    else:
        FORCE[tuple(p[:2])] = None


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qconj(a):
    return np.array([-a[0], -a[1], -a[2], a[3]])


def q_of_rotvec(v):
    a = np.linalg.norm(v)
    if a < 1e-9: return np.array([0, 0, 0, 1.0])
    return np.r_[np.sin(a / 2) * v / a, np.cos(a / 2)]


def q_of_mat(m):
    u, _, vt = np.linalg.svd(m[:3, :3]); r = u @ vt
    w = np.sqrt(max(0, 1 + r[0, 0] + r[1, 1] + r[2, 2])) / 2
    x = np.sqrt(max(0, 1 + r[0, 0] - r[1, 1] - r[2, 2])) / 2
    y = np.sqrt(max(0, 1 - r[0, 0] + r[1, 1] - r[2, 2])) / 2
    z = np.sqrt(max(0, 1 - r[0, 0] - r[1, 1] + r[2, 2])) / 2
    x = np.copysign(x, r[2, 1] - r[1, 2]); y = np.copysign(y, r[0, 2] - r[2, 0]); z = np.copysign(z, r[1, 0] - r[0, 1])
    q = np.array([x, y, z, w]); return q / np.linalg.norm(q)


def rotvec_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    ax = np.cross(a, b); s = np.linalg.norm(ax)
    if s < 1e-9: return np.zeros(3)
    return ax / s * np.arctan2(s, float(a @ b))


def load(path):
    model = Model(Glb(Path(path)))
    names = [n.get('name') for n in model.glb.json['nodes']]
    jn = [names[j] for j in model.joints]
    P = model.primitives
    use = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
    tris, dom, off = [], [], 0
    for pr in [P[k] for k in use]:
        tris.append(pr['triangles'] + off); off += len(pr['positions'])
        dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
    return model, names, use, np.concatenate(tris), np.concatenate(dom)


def posed(model, use, clip, t):
    w = model.world(model.sample(clip, float(t)))
    sp = model.skinned_positions(w)
    return w, np.concatenate([sp[k][0] for k in use])


def contact(X, tris, body_f, hv):
    T = X[tris[body_f]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    pts = X[hv]; k = min(40, len(T))
    _, near = cKDTree((a + b + c) / 3).query(pts, k=k)
    q, _ = closest_on_triangles(np.repeat(pts, k, 0), a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(np.repeat(pts, k, 0) - q, axis=1).reshape(near.shape)
    best = d.argmin(1); rows = np.arange(len(pts)); fb = near[rows, best]
    side = np.einsum('ij,ij->i', pts - q.reshape(*near.shape, 3)[rows, best], n[fb])
    dep = np.where((side < 0) & (d[rows, best] <= 0.06), -side, 0.0)
    if dep.max() <= 0.002:
        return 0.0, np.zeros(3)
    m = dep > 0.002
    push = (n[fb[m]] * dep[m, None]).sum(0); push /= max(np.linalg.norm(push), 1e-9)
    return float(dep.max()), push


src = IN
for rnd in range(ROUNDS):
    model, names, use, tris, dom = load(src)
    ix = {n: i for i, n in enumerate(names)}
    X0 = np.concatenate([model.skinned_positions(model.world({}))[k][0] for k in use])
    g = GLTF2().load(src); blob = bytearray(g.binary_blob())
    worst = 0.0; report = []
    for clip, S in JOBS:
        tok = ' %s ' % S
        arm = np.array([tok in d and any(k in d for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger'))
                        for d in dom])
        hv = np.where(np.array([tok in d and ('Hand' in d or 'Finger' in d) for d in dom]))[0]
        body_f = np.where(~arm[tris].any(1))[0]; body_f = body_f[outer_faces(X0, tris, body_f)]
        bone = BONE.get((clip, S))
        ua = ix[bone[0]] if bone else ix['Bip01 %s UpperArm' % S]; par = model.parent[ua]
        sgn = -bone[1] if bone else 1.0
        an = next(a for a in g.animations if a.name == clip)
        ch = next(c for c in an.channels if c.target.node == ua and c.target.path == 'rotation')
        s = an.samplers[ch.sampler]
        ai = g.accessors[s.input]; bi = g.bufferViews[ai.bufferView]; oi = (bi.byteOffset or 0) + (ai.byteOffset or 0)
        ts = np.frombuffer(bytes(blob[oi:oi + 4 * ai.count]), 'f4').copy()
        ao = g.accessors[s.output]; bo = g.bufferViews[ao.bufferView]; oo = (bo.byteOffset or 0) + (ao.byteOffset or 0)
        q = np.frombuffer(bytes(blob[oo:oo + 16 * ao.count]), 'f4').reshape(-1, 4).copy()
        # contacts at the gate's 48 fps; each key takes the strongest frame rotation within its neighbour keys,
        # weighted by a hat on the key spacing (the keys are sparser than the frames)
        frames = np.arange(0, ts[-1] + 1e-6, 1 / 48)
        rf = np.zeros((len(frames), 3)); peak = 0.0
        for k, t in enumerate(frames):
            w, X = posed(model, use, clip, t)
            dep, push = contact(X, tris, body_f, hv)
            if dep <= 0.0:
                continue
            if isinstance(FORCE.get((clip, S)), str):          # 'through': out on the far side of a thin sheet
                push = -push
            elif FORCE.get((clip, S)) is not None:
                push = FORCE[(clip, S)]
            sh = w[ua][:3, 3]; hc = X[hv].mean(0)
            rf[k] = rotvec_between(hc - sh, hc + sgn * push * (dep + MARGIN) * GAIN - sh)
            peak = max(peak, dep)
        rv = np.zeros((len(ts), 3)); pw = []
        for i, t in enumerate(ts):
            w, _ = posed(model, use, clip, t); pw.append(w[par])
            lo = ts[i - 1] if i > 0 else t - 1 / 48; hi = ts[i + 1] if i + 1 < len(ts) else t + 1 / 48
            sel = np.where((frames > lo) & (frames < hi))[0]
            if len(sel) == 0: continue
            hat = np.where(frames[sel] <= t, (frames[sel] - lo) / max(t - lo, 1e-6), (hi - frames[sel]) / max(hi - t, 1e-6))
            cand = rf[sel] * hat[:, None]
            rv[i] = cand[np.argmax(np.linalg.norm(cand, axis=1))]
        worst = max(worst, peak)
        report.append('%s %s depth %.1f cm, frames %d, keys %d' % (clip, S, peak * 100,
                      int((np.linalg.norm(rf, axis=1) > 0).sum()), int((np.linalg.norm(rv, axis=1) > 0).sum())))
        if peak <= 0.0:
            continue
        mag = np.linalg.norm(rv, axis=1).max()
        sm = gaussian_filter1d(rv, SIGMA, axis=0, mode='nearest')
        sm *= mag / max(np.linalg.norm(sm, axis=1).max(), 1e-9)
        for i in range(len(ts)):
            if np.linalg.norm(sm[i]) < 1e-6: continue
            qp = q_of_mat(pw[i]); D = q_of_rotvec(sm[i])
            q[i] = qmul(qmul(qconj(qp), qmul(D, qp)), q[i]); q[i] /= np.linalg.norm(q[i])
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0: q[i] = -q[i]
        blob[oo:oo + q.nbytes] = q.astype('f4').tobytes()
    print('ROUND %d: %s' % (rnd, '; '.join(report)))
    g.set_binary_blob(bytes(blob)); g.save(OUT); src = OUT
    if worst <= 0.0:
        break
print('HAND_CLEAR', OUT)
