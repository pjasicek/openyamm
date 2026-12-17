"""Smooth arm corrections for contacts that hand_rest.py (a push off the trunk) does not cover (Archpriest, 2026-12-10):
- `apart`: the cast's hands cross and one hand's fingers go into the other hand's thumb (EBORA's Castspell on the
  wider HD hands, 5.6 cm): the hand moves away from the other hand's centroid;
- `normal`: the hand moves out along the mean normal of the faces it is behind (a hand through a limb: the cast's right
  hand through the left forearm and thumb);
- `up`: in Death and Dead the arms lie on the spread wings and the hands sink 2.5-4.8 cm into the feathers: the hand
  rises above the top feather layer (see measure()).
Per key of the clip's UpperArm rotation channel: the hand/finger vertices of one side are tested against the faces of
the AGAINST joints (sample points and face normals as arm_hand_gate.py: behind within a 45 deg cone, up to 6 cm); the
need is the deepest point + CLEARANCE, times SHARE (two sides can each take half). The needs become a smooth curve over
time: a running maximum over +/- HOLD s, then a Gaussian (SIGMA s); the directions are Gaussian-smoothed the same way.
Each key then turns the UpperArm about the shoulder (world space, the least rotation that moves the wrist by need x
direction); the forearm, hand and finger keys are untouched, so the gesture keeps its shape. Iterated ITER times
(the remaining need is added on).
Usage: arm_separate.py <in> <out> --clip C --side ' R ' --against 'L Hand,L Thumb,...' --mode apart|normal
       [--clearance 0.008] [--share 1] [--hold 0.06] [--sigma 0.06] [--iter 3]"""
import argparse, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--clip', required=True); ap.add_argument('--side', required=True)
ap.add_argument('--against', required=True); ap.add_argument('--mode', choices=['apart', 'normal', 'up'], required=True)
ap.add_argument('--clearance', type=float, default=0.008); ap.add_argument('--share', type=float, default=1.0)
ap.add_argument('--hold', type=float, default=0.06); ap.add_argument('--sigma', type=float, default=0.06)
ap.add_argument('--iter', type=int, default=3)
o = ap.parse_args()
HAND = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6]])
g = Glb(Path(o.src)); names = [n.get('name') or '' for n in g.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
tok = o.side; ua, hand = ix[f'Bip01{tok}UpperArm'], ix[f'Bip01{tok}Hand']
an = next(a for a in g.json['animations'] if a['name'] == o.clip)
ch = next(c for c in an['channels'] if c['target']['node'] == ua and c['target']['path'] == 'rotation')
smp = an['samplers'][ch['sampler']]


def measure(m):
    """per key: need (m), direction (unit), from the current clip"""
    use = [k for k, p in enumerate(m.primitives) if p['skinned'] and p['node'] == m.primitives[0]['node']]
    pr = [m.primitives[k] for k in use]
    jn = [names[j] for j in m.joints]
    tris, dom, off = [], [], 0
    for p in pr:
        tris.append(p['triangles'] + off); off += len(p['positions'])
        dom.append(np.array([jn[j] for j in p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]]))
    tris = np.concatenate(tris); dom = np.concatenate(dom)
    hv = np.array([tok in d and any(k in d for k in HAND) for d in dom])
    tv = np.array([any(a in d for a in o.against.split(',')) for d in dom])
    tf = np.nonzero(tv[tris].all(1))[0]
    t = g.accessor(smp['input'])[:, 0].astype(float)
    # tested at the keys and at the viewer's 48 fps (a fast sweep crosses the other hand between keys); a sample's need
    # goes to the keys on either side of it
    ts = np.union1d(t, np.arange(0, t[-1] + 1e-6, 1 / 48))
    need_s, dirs_s = np.zeros(len(ts)), np.zeros((len(ts), 3))
    need, dirs = need_s, dirs_s
    for k, ti in enumerate(ts):
        W = m.world(m.sample(o.clip, ti)); sp = m.skinned_positions(W); X = np.concatenate([sp[k][0] for k in use])
        T = X[tris[tf]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        S = np.einsum('kb,fbc->fkc', BARY, T).reshape(-1, 3); N = np.repeat(n, len(BARY), 0)
        pts = X[hv]
        if o.mode == 'up':
            # layered feather cards: every point between two layers is behind some card, so a push along a card's
            # normal only enters the next one. Lying on spread wings, the hand belongs above the top layer: the need is
            # how far the top of the cards within 2 cm (horizontally) is above a hand point, up to 8 cm
            V = X[np.unique(tris[tf])]; tr2 = cKDTree(V[:, [0, 2]])
            gap = 0.0
            for q, nb in zip(pts, tr2.query_ball_point(pts[:, [0, 2]], 0.02)):
                if nb:
                    h = V[nb, 1].max() - q[1]
                    if 0 < h < 0.08: gap = max(gap, h)
            if gap > 0:
                need[k] = gap + o.clearance; dirs[k] = (0.0, 1.0, 0.0)
            continue
        d, i = cKDTree(S).query(pts, distance_upper_bound=0.06); ok = np.isfinite(d)
        if o.mode == 'apart':
            dirs[k] = pts.mean(0) - X[tv].mean(0)
        if not ok.any():
            continue
        v = pts[ok] - S[i[ok]]; behind = np.einsum('ij,ij->i', v, N[i[ok]]) < -0.7 * d[ok]
        if not behind.any():
            continue
        need[k] = d[ok][behind].max() + o.clearance
        if o.mode == 'normal':
            dirs[k] = N[i[ok]][behind].mean(0)
    kn, kd = np.zeros(len(t)), np.zeros((len(t), 3))
    for j, tj in enumerate(ts):
        i1 = int(np.searchsorted(t, tj)); near = {min(i1, len(t) - 1), max(i1 - 1, 0)}
        for i in near:
            if need_s[j] > kn[i]:
                kn[i] = need_s[j]
            kd[i] += dirs_s[j] * max(need_s[j], 1e-6 if o.mode == 'apart' else 0.0)
    nz = np.linalg.norm(kd, axis=1) > 1e-12
    kd[nz] /= np.linalg.norm(kd[nz], axis=1, keepdims=True)
    return t, kn, kd


def smooth(t, need, dirs):
    dt = max(float(np.median(np.diff(t))), 1e-3) if len(t) > 1 else 1.0
    s = maximum_filter1d(need, size=2 * int(round(o.hold / dt)) + 1, mode='nearest')
    s = gaussian_filter1d(s, o.sigma / dt, mode='nearest') * o.share
    w = gaussian_filter1d(dirs * need[:, None], o.sigma / dt, axis=0, mode='nearest')
    if not np.abs(w).any():
        return s, dirs
    nz = np.linalg.norm(w, axis=1) > 1e-9
    for k in np.nonzero(~nz)[0]:                       # keys far from any contact: the nearest key's direction
        w[k] = w[np.nonzero(nz)[0][np.abs(np.nonzero(nz)[0] - k).argmin()]]
    return s, w / np.linalg.norm(w, axis=1, keepdims=True)


def rot_about(axis, ang):
    a = axis / np.linalg.norm(axis); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


first = None
for it in range(o.iter):
    m = Model(g)
    t, need, dirs = measure(m)
    if first is None: first = need.max()
    if need.max() < 1e-4:
        break
    s, w = smooth(t, need, dirs)
    out = []
    for k, ti in enumerate(t):
        W = m.world(m.sample(o.clip, ti)); sh, wr = W[ua][:3, 3], W[hand][:3, 3]
        r = wr - sh; tgt = r + s[k] * w[k]
        ax = np.cross(r, tgt); ang = np.arccos(np.clip(r @ tgt / np.linalg.norm(r) / np.linalg.norm(tgt), -1, 1))
        R = rot_about(ax, ang) if np.linalg.norm(ax) > 1e-9 and s[k] > 1e-5 else np.eye(3)
        Rt = W[ua][:3, :3] / np.linalg.norm(W[ua][:3, :3], axis=0); Rp = W[m.parent[ua]][:3, :3]
        Rp = Rp / np.linalg.norm(Rp, axis=0)
        q = matrix_quaternion(Rp.T @ R @ Rt); q /= np.linalg.norm(q)
        if out and np.dot(q, out[-1]) < 0: q = -q
        out.append(q)
    smp['output'] = g.append_accessor(np.array(out, np.float32), 'VEC4')
    print(f'ITER {it} need max {need.max() * 100:.1f} cm, keys {int((need > 0).sum())}/{len(t)}, push max {s.max() * 100:.1f} cm')
m = Model(g); _, need, _ = measure(m)
g.write(Path(o.dst))
print(f'ARMSEP {o.clip}{tok.strip()} {o.mode}: need {first * 100:.1f} -> {need.max() * 100:.1f} cm')
