#!/usr/bin/env python3
"""Thumb onto the dagger grip (grip audit 2026-12-11, rows 22/23). At the attack clips' held pose the thumb lies over
the index (0.04-0.07 cm) but 0.71 cm (R) / 0.95 cm (L) off the grip; where the index opens at the ends of the shown
window, the thumb loses the index and fails (> 0.8 cm). A thumb that touches the grip passes whatever the fingers do,
since the dagger is a child of the hand bone.

Solve, per side, at the held pose (Attack2 at --time, default 0.3 s): one extra rotation d of Thumb1 in its local
frame (the whole thumb chain turns with it), searched on a grid of rotation vectors (3 deg steps within +-30 deg),
the smallest |d| with
  gap   thumb skin (vertices and triangle samples, within the palm width + 2 cm along the grip axis) to the grip surface
        <= --gap cm (default 0.30);
  sink  thumb skin inside the grip's cylinder (median vertex radius about its PCA axis) <= --sink cm (default 0.10);
  index thumb skin behind the index/middle skin (along the posed vertex normals of the nearest index/middle vertex,
        within 1 cm) <= --sink cm.
The measures follow rise_of_baa/scripts/grip_audit_gate.py (surface samples, the grip slab around the knuckles).
Writes thumb_delta.json (project folder, read by build_candidate.sh) {side: {"quat": [x, y, z, w] local to Thumb1, "deg", before/after measures}}.
Usage: thumb_solve.py <body glb> R=<dagger glb>@Ybasesword L=<dagger glb>@Ybasedagger [--clip Attack2] [--time 0.3]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3]])


def opt(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def prop_samples(path, rng):
    pm = Model(Glb(path))
    Wp = pm.world({})
    pts, verts = [], []
    for pr in pm.primitives:
        V = (np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T)[:, :3]
        T = pr['triangles']
        A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        area = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2
        cnt = np.minimum(np.ceil(area / 1.6e-5).astype(int), 400)
        idx = np.repeat(np.arange(len(A)), cnt)
        r1, r2 = rng.random(len(idx)), rng.random(len(idx))
        f = r1 + r2 > 1
        r1[f], r2[f] = 1 - r1[f], 1 - r2[f]
        pts.append(A[idx] + (B[idx] - A[idx]) * r1[:, None] + (C[idx] - A[idx]) * r2[:, None])
        verts.append(V)
    V = np.vstack(verts)
    return np.vstack(pts + [V]), V


def main():
    body = sys.argv[1]
    specs = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a and not a.startswith('--'))
    clip, t = opt('--clip', 'Attack2'), opt('--time', 0.3)
    max_gap, max_sink = opt('--gap', 0.30) / 100, opt('--sink', 0.10) / 100
    m = Model(Glb(body))
    nodes = m.glb.json['nodes']
    names = [n.get('name') for n in nodes]
    W = m.world(m.sample(clip, t))
    pal = W[m.joints] @ m.inverse_binds
    jn = [names[j] for j in m.joints]
    rng = np.random.default_rng(7)
    out = {}
    for side, spec in specs.items():
        prop, node = spec.split('@')
        thumb_j = [jn.index(f'Bip01 {side} Thumb{k}') for k in (1, 2, 3)]
        fing_j = [k for k, n in enumerate(jn) if n.startswith(f'Bip01 {side} ') and
                  any(f in n for f in ('Index', 'Middle'))]
        roots = [names.index(f'Bip01 {side} {f}1') for f in ('Index', 'Middle', 'Ring', 'Pinky')]
        hand = names.index(f'Bip01 {side} Hand')
        # posed skin of the hand's thumb and index/middle (LOD0 colour primitives)
        TH, THt, FI, FIn = [], [], [], []
        for pr in m.primitives:
            if not pr['skinned']:
                continue
            P = np.c_[pr['positions'], np.ones(len(pr['positions']))]
            X = np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', pr['weights'], pal[pr['joints']]), P)[:, :3]
            dom = pr['joints'][np.arange(len(P)), np.argmax(pr['weights'], 1)]
            T = pr['triangles']
            fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
            vn = np.zeros_like(X)
            for c in range(3):
                np.add.at(vn, T[:, c], fn)
            vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
            th = np.isin(dom, thumb_j)
            if th.any():
                tt = T[th[T].all(1)]
                TH.append(np.vstack([X[th], np.einsum('kj,tjc->tkc', BARY, X[tt]).reshape(-1, 3)]))
                # thumb-subtree weight of each sample (LBS of the extra rotation)
                wt = (pr['weights'] * np.isin(pr['joints'], thumb_j)).sum(1)
                THt.append(np.r_[wt[th], np.einsum('kj,tj->tk', BARY, wt[tt]).reshape(-1)])
            fi = np.isin(dom, fing_j)
            FI.append(X[fi])
            FIn.append(vn[fi])
        TH, THt, FI, FIn = np.vstack(TH), np.concatenate(THt), np.vstack(FI), np.vstack(FIn)
        # grip slab: prop samples within the palm width + 2 cm along the prop axis around the knuckle centroid
        Q_all, QV_all = prop_samples(prop, rng)
        S = W[names.index(node)]
        Q_all = (np.c_[Q_all, np.ones(len(Q_all))] @ S.T)[:, :3]
        QV_all = (np.c_[QV_all, np.ones(len(QV_all))] @ S.T)[:, :3]
        kn = np.mean([W[r][:3, 3] for r in roots], 0)
        span = float(np.linalg.norm(W[roots[0]][:3, 3] - W[roots[-1]][:3, 3]))
        cP = Q_all.mean(0)
        u = np.linalg.eigh(np.cov((Q_all - cP).T))[1][:, -1]
        sk = (kn - cP) @ u
        Q = Q_all[np.abs((Q_all - cP) @ u - sk) <= span / 2 + 0.02]
        QV = QV_all[np.abs((QV_all - cP) @ u - sk) <= span / 2 + 0.02]
        c = Q.mean(0)
        ev, evec = np.linalg.eigh(np.cov((Q - c).T))
        ua = evec[:, -1] if ev[-1] > 3 * ev[-2] else u
        rv = QV - c
        R = float(np.median(np.linalg.norm(rv - np.outer(rv @ ua, ua), axis=1)))
        qt, ft = cKDTree(Q), cKDTree(FI)
        sc = (kn - c) @ ua
        W1 = W[names.index(f'Bip01 {side} Thumb1')]
        piv, B = W1[:3, 3], W1[:3, :3] / np.linalg.norm(W1[:3, :3], axis=0)

        def measure(rotvec):
            Rw = B @ Rotation.from_rotvec(rotvec).as_matrix() @ B.T
            Xr = piv + (TH - piv) @ Rw.T
            X = TH + THt[:, None] * (Xr - TH)
            s = (X - c) @ ua
            on = np.abs(s - sc) <= span / 2 + 0.02
            gap = float(qt.query(X[on])[0].min()) if on.any() else 9.0
            rx = np.linalg.norm((X - c) - np.outer(s, ua), axis=1)
            inn = np.abs(s - sc) <= span / 2
            sink = max(0.0, float((R - rx[inn]).max())) if inn.any() else 0.0
            dist, k = ft.query(X)
            near = dist < 0.01
            pen = max(0.0, float(-(((X - FI[k]) * FIn[k]).sum(1)[near]).min())) if near.any() else 0.0
            to_f = float(dist.min())
            return gap, sink, pen, to_f

        g0 = measure(np.zeros(3))
        best = None
        steps = np.radians(np.arange(-30, 31, 3))
        for rx in steps:
            for ry in steps:
                for rz in steps:
                    v = np.array([rx, ry, rz])
                    ang = float(np.linalg.norm(v))
                    if ang > np.radians(30) or (best and ang >= best[0]):
                        continue
                    gap, sink, pen, to_f = measure(v)
                    if gap <= max_gap and sink <= max_sink and pen <= max_sink:
                        best = (ang, v, (gap, sink, pen, to_f))
        rec = {'clip': clip, 'time': t, 'grip_radius_cm': round(R * 100, 2),
               'before': dict(zip(('gap_cm', 'sink_cm', 'index_pen_cm', 'to_fingers_cm'),
                                  [round(x * 100, 2) for x in g0]))}
        if best:
            rec.update({'deg': round(float(np.degrees(best[0])), 1), 'rotvec_deg': np.round(np.degrees(best[1]), 1).tolist(),
                        'quat': Rotation.from_rotvec(best[1]).as_quat().tolist(),
                        'after': dict(zip(('gap_cm', 'sink_cm', 'index_pen_cm', 'to_fingers_cm'),
                                          [round(x * 100, 2) for x in best[2]]))})
        out[side] = rec
        print(side, json.dumps(rec))
    dst = HERE / 'thumb_delta.json'
    json.dump(out, open(dst, 'w'), indent=1)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
