#!/usr/bin/env python3
"""The scythe falls from the dying Executioner's hand (gltf venv; after hold_ex.py and prop_guard_ex.py).

A 2 m scythe kept rigid in the fist through MM9's fall would sweep through the floor and the corpse (up to 71 cm
under the floor in Dead). Instead the hand lets go: the socket node Scythe (a plain node under R Hand, which the engine
poses like any node) gets translation/rotation/scale keys in Death and Dead that hold the scythe's world placement:
- release: the first moment the held prop would enter the body (4 mm) or, after RELEASE_MIN, comes within
  RELEASE_LOW of the floor; at the latest RELEASE_MAX s;
- fall: over FALL s the scythe tips about its butt (eased like a fall, u = s^2) from its release placement onto the
  floor: haft level along the way it leaned, blade flat, lowest point REST above the floor; the butt slides from its
  release spot to the floor under it, skidding outward (away from the corpse's pelvis) by the least of SLIDES that
  keeps it clear. The lie direction is the leaning one or, if the corpse would touch it, the nearest of +-30..180 deg
  about the vertical that keeps the scythe clear of the falling and the dead body (prop points more than 1 cm inside
  the body's outer surface; ACCEPT, as the collapsing body meets the scythe in the first frames after the release);
- Dead: the final placement, against Dead's own hand at each key.
The fingers open: the fist (hold_ex.py) eases to the clip's own finger keys (read from the pre-hold GLB) over OPEN s
from the release; Dead takes them as they are. Usage: death_drop_ex.py <in glb> <pre-hold glb> <out glb> <prop glb>
[report json]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from pygltflib import GLTF2, Accessor, BufferView, AnimationChannel, AnimationChannelTarget, AnimationSampler
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model, trs_matrix, matrix_quaternion, quaternion_matrix  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402
from outer_surface import outer_faces  # noqa: E402
from glb_mesh import read_mesh  # noqa: E402

src, pre, dst, propf = sys.argv[1:5]
REP = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != '--verbose' else str(HERE / 'work' / 'death_drop.json')
RELEASE_MIN, RELEASE_MAX, RELEASE_LOW, FALL, OPEN, REST = 0.25, 0.8, 0.06, 0.55, 0.2, 0.008
ACCEPT = 0.012                        # m: the fall may graze the collapsing body this much
SLIDES = (0.0, 0.15, 0.3, 0.45)      # the butt may skid outward, away from the corpse's pelvis, as it falls
VERBOSE = '--verbose' in sys.argv
S = 'Bip01 R '
FING = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')


def slerp(a, b, t):
    if a @ b < 0: b = -b
    d = np.clip(a @ b, -1, 1)
    if d > 0.9995:
        r = a + (b - a) * t; return r / np.linalg.norm(r)
    th = np.arccos(d); return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


def rotm(axis, ang):
    axis = axis / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


m = Model(Glb(src)); doc = m.glb.json; mp = Model(Glb(pre))
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}; jn = [names[j] for j in m.joints]
P0 = m.primitives; USE = [k for k, pr in enumerate(P0) if pr['node'] == P0[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P0[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
rest = np.concatenate([m.skinned_positions(m.world({}))[k][0] for k in USE])
body_all = np.arange(len(tris)); body_all = body_all[outer_faces(rest, tris, body_all)]
HOLD = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Forearm')
held = np.array([' R ' in d and any(k in d for k in HOLD) for d in dom])
body_free = body_all[~held[tris[body_all]].any(1)]      # without the holding hand and forearm (the fist wraps the haft)
LET_GO = 0.15                                            # s after the release before the hand counts as body again
PP, _, _, PT = read_mesh(propf); pts0 = np.r_[PP, PP[PT].mean(1)]
butt0 = PP[np.argmin(PP[:, 1])]
SI = ix['Scythe']; nd = doc['nodes'][SI]
Ls = trs_matrix(nd.get('translation', [0, 0, 0]), nd.get('rotation', [0, 0, 0, 1]), nd.get('scale', [1, 1, 1]))
sc = float(np.cbrt(np.linalg.det(Ls[:3, :3])))
HD = ix[S + 'Hand']


def skin(W):
    sp = m.skinned_positions(W); return np.concatenate([sp[k][0] for k in USE])


def depth(pts, X, body=None):
    body = body_all if body is None else body
    T = X[tris[body]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    dd, near = cKDTree((a + b + c) / 3).query(pts, k=12, distance_upper_bound=0.25)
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


def place(M):
    return pts0 @ M[:3, :3].T + M[:3, 3]


# 1. release
dur = m.clip_times('Death')[-1]; t_rel = RELEASE_MAX
for t in np.arange(0.0, RELEASE_MAX + 1e-6, 1 / 48):
    W = m.world(m.sample('Death', float(t))); Qh = place(W[HD] @ Ls)
    low, pen = float(Qh[:, 1].min()), float(depth(Qh, skin(W), body_free).max())
    if VERBOSE:
        print('HELD', round(float(t), 3), 'lowest', round(low * 100, 1), 'body', round(pen * 100, 1), flush=True)
    if pen > 0.004 or (t >= RELEASE_MIN and low < RELEASE_LOW):
        t_rel = float(t); break
Wr = m.world(m.sample('Death', t_rel)); Mrel = Wr[HD] @ Ls
Rrel = Mrel[:3, :3] / sc
up = np.array([0, 1.0, 0])
Brel = Mrel[:3, :3] @ butt0 + Mrel[:3, 3]


def final(d, slide=np.zeros(3)):
    """Lying placement with the haft along horizontal d (butt to blade), blade flat, the butt moved by slide."""
    Y = d / np.linalg.norm(d)
    zc = np.cross(up, Y); zc /= np.linalg.norm(zc)
    Z = zc if zc @ Rrel[:, 2] >= 0 else -zc
    X = np.cross(Y, Z)
    R = np.c_[X, Y, Z]
    M = np.eye(4); M[:3, :3] = R * sc
    b = R @ butt0 * sc
    M[:3, 3] = np.array([Brel[0], 0, Brel[2]]) + slide - b
    Q = place(M); M[1, 3] += REST - Q[:, 1].min()
    return M


def at(t, Mf):
    s = np.clip((t - t_rel) / FALL, 0, 1); u = s * s
    qa = matrix_quaternion(Rrel); qb = matrix_quaternion(Mf[:3, :3] / sc)
    R = quaternion_matrix(slerp(np.array(qa), np.array(qb), u))[:3, :3]
    Bf = Mf[:3, :3] @ butt0 + Mf[:3, 3]
    B = Brel + (Bf - Brel) * u
    M = np.eye(4); M[:3, :3] = R * sc; M[:3, 3] = B - R @ butt0 * sc
    low = float(place(M)[:, 1].min())             # the tipping blade swings below the butt: kept above the floor
    if low < REST:
        M[1, 3] += REST - low
    return M


lean = Rrel[:, 1] - up * (Rrel[:, 1] @ up)
if np.linalg.norm(lean) < 0.2:
    lat = Wr[ix['Bip01 R Thigh']][:3, 3] - Wr[ix['Bip01 L Thigh']][:3, 3]; lean = lat - up * (lat @ up)
lean /= np.linalg.norm(lean)
samples = [float(t) for t in np.arange(t_rel, dur + 1e-6, 1 / 24)]
Wd = [m.world(m.sample('Death', t)) for t in samples]; Xd = [skin(W) for W in Wd]
Wdead = m.world(m.sample('Dead', 0.0)); Xdead = skin(Wdead)
pel = Wd[-1][ix['Bip01 Pelvis']][:3, 3]
out_dir = np.array([Brel[0] - pel[0], 0, Brel[2] - pel[2]]); out_dir /= max(np.linalg.norm(out_dir), 1e-9)
best = None
for slide in SLIDES:
    for deg in (0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180):
        d = rotm(up, np.radians(deg)) @ lean; Mf = final(d, out_dir * slide)
        pf = [float(depth(place(at(t, Mf)), X, body_free if t < t_rel + LET_GO else body_all).max())
              for t, X in zip(samples, Xd)]
        pd = float(depth(place(Mf), Xdead).max()); pen = max(pf + [pd])
        if VERBOSE:
            print('LIE', slide, deg, 'fall', round(max(pf) * 100, 1), '@', samples[int(np.argmax(pf))], 'dead', round(pd * 100, 1), flush=True)
        score = (pen > ACCEPT, slide, abs(deg), pen)
        if best is None or score < best[0]:
            best = (score, deg, Mf, pen, slide)
_, deg, Mf, pen, slide = best
rep = {'release_s': round(t_rel, 3), 'lie_turn_deg': deg, 'butt_slide_m': slide, 'body_max_cm': round(pen * 100, 1),
       'final_lowest_cm': round(float(place(Mf)[:, 1].min()) * 100, 2)}
print('DROP', rep, flush=True)

# 2. keys
g = GLTF2().load(src); blob = bytearray(g.binary_blob())


def acc(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]; n = {'SCALAR': 1, 'VEC4': 4, 'VEC3': 3}[a.type]
    return np.frombuffer(bytes(blob), 'f4', a.count * n, (bv.byteOffset or 0) + (a.byteOffset or 0)).reshape(a.count, n).astype(np.float64)


def put(arr, typ='VEC4', minmax=False):
    global blob
    arr = np.asarray(arr, 'f4')
    while len(blob) % 4: blob.append(0)
    o_ = len(blob); d = arr.tobytes(); blob += d
    g.bufferViews.append(BufferView(buffer=0, byteOffset=o_, byteLength=len(d)))
    a = Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type=typ)
    if minmax:
        a.min = [float(arr.min())]; a.max = [float(arr.max())]
    g.accessors.append(a)
    return len(g.accessors) - 1


fingers = [i for i, n in enumerate(names) if n and n.startswith(S) and any(f in n for f in FING) and not n.endswith('_h')]
for an in g.animations:
    if an.name not in ('Death', 'Dead'):
        continue
    dur_c = m.clip_times(an.name)[-1]
    # keys at 48 fps: the socket is keyed in the moving hand's frame, and linear keys further apart let the lying
    # scythe wobble into the floor between them
    ts = np.unique(np.r_[np.arange(0, dur_c + 1e-6, 1 / 48), dur_c, t_rel if an.name == 'Death' else 0.0])
    ts = ts[ts <= dur_c + 1e-9]
    T, Rq, Sv = [], [], []
    for t in ts:
        W = m.world(m.sample(an.name, float(t)))
        if an.name == 'Death' and t <= t_rel:
            L = Ls
        else:
            Mw = at(float(t), Mf) if an.name == 'Death' else Mf
            L = np.linalg.inv(W[HD]) @ Mw
        s_ = float(np.cbrt(np.linalg.det(L[:3, :3])))
        T.append(L[:3, 3]); Rq.append(matrix_quaternion(L[:3, :3] / s_)); Sv.append([s_] * 3)
    Rq = np.array(Rq)
    for k in range(1, len(Rq)):
        if Rq[k] @ Rq[k - 1] < 0: Rq[k] = -Rq[k]
    tin = put(ts.reshape(-1, 1), 'SCALAR', minmax=True)
    for path, arr, typ in (('translation', np.array(T), 'VEC3'), ('rotation', Rq, 'VEC4'), ('scale', np.array(Sv), 'VEC3')):
        an.samplers.append(AnimationSampler(input=tin, output=put(arr, typ), interpolation='LINEAR'))
        an.channels.append(AnimationChannel(sampler=len(an.samplers) - 1, target=AnimationChannelTarget(node=SI, path=path)))
    # fingers: fist -> the clip's own keys from the release
    rot = {ch.target.node: an.samplers[ch.sampler] for ch in an.channels if ch.target.path == 'rotation'}
    for j in fingers:
        if j not in rot:
            continue
        fq = acc(rot[j].output)[0]
        out = []
        for t in ts:
            own = np.array(mp.sample(an.name, float(t))[j][1], float)
            u = 1.0 if an.name == 'Dead' else float(np.clip((t - t_rel) / OPEN, 0, 1))
            u = u * u * (3 - 2 * u)
            out.append(slerp(fq, own, u))
        rot[j].input = tin; rot[j].output = put(np.array(out))
g.buffers[0].byteLength = len(blob); g.set_binary_blob(bytes(blob)); g.save(dst)
json.dump(rep, open(REP, 'w'), indent=1)
print('DROPKEYS written', dst)
