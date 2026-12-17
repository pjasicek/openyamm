"""Grow the Water spirit's tail fluke (and B's hip fins) on a built runtime GLB, 0 credits, no rebuild: the coordinator
compared v1 with Maestro's xm1046-1048 standing views, where the fluke is a huge fan about as tall as the torso (navel
to crown) and about 1.5 torsos across (fluke_size.py measures both on the model and on Maestro's frames).

Each part is a flat rigid plate (ws_parts.py: an outline n-gon made 8 mm thick, all weight on one joint), a separate
connected component in every mesh (LOD0-3 and the four shadow meshes), so it is found by connectivity and weight
(fluke_parts.py). Its vertices move by one linear map about a pivot, in the plate's own frame from LOD0: positions,
normals (inverse transpose) and tangents; UVs, weights, joints and triangles stay, so the paint stretches with the
plate. The thickness is kept. The rig, inverse binds and clips are unchanged (the parts stay rigid on their joint).

- fluke (on Tail_27): frame d (along the tail, away from the body), u (up), n (plate normal); pivot on Tail_27's rest
  position lowered to the plate's lowest point, so the lower edge keeps its height; scale scale_a along d and scale_b
  along u, then turn the plate up by `raise` degrees in its plane.
- hip fins (on Pelvis, tier B): frame h (along the fin, away from the pelvis), y, n; pivot the root column (the hip
  surface); scale scale_u along h and scale_v along y, tip the fin down by `droop` degrees in its plane, then turn it
  `yaw_out` degrees out about the vertical. "mirror_missing": a mesh with only one fin (the LOD3 reduction dropped the
  left one) gets the other as a mirror copy of the one it has (x negated, winding reversed).

Usage: fluke_scale.py <in glb> <out glb> <params json>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from fluke_frame import joint_rest  # noqa: E402
from fluke_parts import parts  # noqa: E402

Y = np.array([0.0, 1.0, 0.0])


def plane_rot(angle_deg):
    """2D rotation of (first axis, second axis) coordinates: positive turns the first axis toward the second."""
    t = np.radians(angle_deg)
    return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])


def local_map(E, s1, s2, rot2):
    """3x3 map: in basis E (columns e1, e2, n) scale e1 by s1, e2 by s2, then rotate the (e1, e2) plane by rot2."""
    L = np.eye(3)
    L[:2, :2] = rot2 @ np.diag([s1, s2])
    return E @ L @ E.T


def yaw(angle_deg):
    t = np.radians(angle_deg)
    return np.array([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])


def plate_basis(P, away_from):
    c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c)
    n = vt[2]
    h = np.cross(Y, n)
    h /= np.linalg.norm(h)
    if np.dot(h, c - away_from) < 0:
        h = -h
    n = np.cross(h, Y)
    return h, n


def main():
    src, out, pj = sys.argv[1:4]
    prm = json.load(open(pj))
    G = Glb(src)
    gd = G.doc
    found = list(parts(G))
    pos = lambda mi, pi: G.accessor(gd['meshes'][mi]['primitives'][pi]['attributes']['POSITION']).astype(float)  # noqa

    jobs = []   # (mesh, prim, vertex ids, pivot, M, tag)
    if 'fluke' in prm:
        f = prm['fluke']
        R = joint_rest(G, 'Tail_27')
        fl = [x for x in found if x[4] == 'Tail_27' and x[5] > 0.99 and len(x[3]) >= 12]
        lod0 = [x for x in fl if x[0] == 0]
        assert len(lod0) == 1, len(lod0)
        P0 = pos(0, lod0[0][2])[lod0[0][3]]
        d, n = plate_basis(P0, R)
        b_min = float(((P0 - R) @ Y).min())
        pivot = R + Y * b_min if f.get('pivot', 'bottom') == 'bottom' else R
        M = local_map(np.stack([d, Y, n], 1), f['scale_a'], f['scale_b'], plane_rot(f.get('raise', 0.0)))
        meshes = sorted({x[0] for x in fl})
        assert meshes == list(range(len(gd['meshes']))), ('fluke missing in some mesh', meshes)
        taper = f.get('taper')
        for mi, _, pi, v, _, _ in fl:
            if taper:   # per vertex: the map's full effect only from taper[1] m from Tail_27 out (a fan grows, the root not)
                q = pos(mi, pi)[v] - R
                r = np.hypot(q @ d, q @ Y)
                x = np.clip((r - taper[0]) / (taper[1] - taper[0]), 0.0, 1.0)
                w = x * x * (3 - 2 * x)
            else:
                w = np.ones(len(v))
            jobs.append((mi, pi, v, pivot, M, 'fluke', w))
        print('FLUKE frame d', d.round(3).tolist(), 'n', n.round(3).tolist(), 'pivot', pivot.round(3).tolist(),
              'params', f)
    mirror = []
    if 'hipfins' in prm:
        h = prm['hipfins']
        pelvis = joint_rest(G, 'Pelvis')
        fins = [x for x in found if x[4] == 'Pelvis' and x[5] > 0.99 and len(x[3]) >= 8]
        side_of = lambda x: 1 if pos(x[0], x[2])[x[3]][:, 0].mean() > 0 else -1  # noqa: E731
        for side in (1, -1):
            lod0 = [x for x in fins if x[0] == 0 and side_of(x) == side]
            assert len(lod0) == 1, (side, len(lod0))
            P0 = pos(0, lod0[0][2])[lod0[0][3]]
            hd, n = plate_basis(P0, np.array([0.0, P0[:, 1].mean(), pelvis[2]]))
            a = (P0 - P0.mean(0)) @ hd
            pivot = P0[a < a.min() + 0.015].mean(0)
            # droop: turn h toward -y; yaw: the sign that moves h outward (x toward the fin's side)
            Mloc = local_map(np.stack([hd, Y, n], 1), h['scale_u'], h['scale_v'], plane_rot(-h.get('droop', 0.0)))
            yaw_out = h.get('yaw_out', 0.0)
            cand = [yaw(s * abs(yaw_out)) for s in (1, -1)]
            Yw = max(cand, key=lambda m: side * (m @ hd)[0]) if yaw_out >= 0 else \
                min(cand, key=lambda m: side * (m @ hd)[0])
            M = Yw @ Mloc
            for x in fins:
                if side_of(x) == side:
                    jobs.append((x[0], x[2], x[3], pivot, M, 'fin L' if side > 0 else 'fin R'))
            print('FIN', 'L' if side > 0 else 'R', 'h', hd.round(3).tolist(), 'pivot', pivot.round(3).tolist(),
                  'tip after', (pivot + M @ (P0[a.argmax()] - pivot)).round(3).tolist(), 'params', h)
        if h.get('mirror_missing'):
            for mi in range(len(gd['meshes'])):
                here = [x for x in fins if x[0] == mi]
                sides = {side_of(x) for x in here}
                if len(here) == 1:
                    mirror.append(here[0])
                    print('MIRROR mesh', mi, gd['meshes'][mi]['name'], 'has only the', 'L' if 1 in sides else 'R',
                          'fin: copying it to the other side')
                elif len(here) != 2:
                    raise SystemExit(f'mesh {mi}: {len(here)} hip fins')

    # apply, one primitive at a time
    by_prim = {}
    for mi, pi, v, pivot, M, tag, *w in jobs:
        by_prim.setdefault((mi, pi), []).append((v, pivot, M, tag, w[0] if w else np.ones(len(v))))
    seen = set()
    for (mi, pi), items in sorted(by_prim.items()):
        p = gd['meshes'][mi]['primitives'][pi]
        at = p['attributes']
        assert at['POSITION'] not in seen
        seen.add(at['POSITION'])
        P = G.accessor(at['POSITION']).astype(np.float64)
        N = G.accessor(at['NORMAL']).astype(np.float64) if 'NORMAL' in at else None
        T = G.accessor(at['TANGENT']).astype(np.float64) if 'TANGENT' in at else None
        for v, pivot, M, tag, w in items:
            # per vertex the map blended with identity by w (1 = the full map)
            Mi = np.eye(3)[None] + w[:, None, None] * (M - np.eye(3))[None]
            P[v] = pivot + np.einsum('kij,kj->ki', Mi, P[v] - pivot)
            if N is not None:
                nn = np.einsum('kj,kji->ki', N[v], np.linalg.inv(Mi))
                N[v] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
            if T is not None:
                tt = np.einsum('kij,kj->ki', Mi, T[v, :3])
                T[v, :3] = tt / np.linalg.norm(tt, axis=1, keepdims=True)
        G.set_accessor(at['POSITION'], P.astype(np.float32))
        if N is not None:
            G.set_accessor(at['NORMAL'], N.astype(np.float32))
        if T is not None:
            G.set_accessor(at['TANGENT'], T.astype(np.float32))
        print('MOVED', gd['meshes'][mi]['name'], 'prim', pi, ', '.join(f'{t} {len(v)}' for v, _, _, t, _ in items))

    for mi, _, pi, v, _, _ in mirror:
        p = gd['meshes'][mi]['primitives'][pi]
        at = p['attributes']
        n0 = G.accessor(at['POSITION']).shape[0]
        remap = {int(k): n0 + i for i, k in enumerate(v)}
        for name, acc in at.items():
            arr = G.accessor(acc)
            add = arr[v].copy()
            if name in ('POSITION', 'NORMAL'):
                add[:, 0] = -add[:, 0]
            elif name == 'TANGENT':
                add[:, 0] = -add[:, 0]
                add[:, 3] = -add[:, 3]
            G.set_accessor(acc, np.concatenate([arr, add]) if arr.ndim > 1 else np.concatenate([arr, add]))
        I = G.accessor(p['indices']).reshape(-1, 3)
        vs = set(remap)
        tri = I[[all(int(k) in vs for k in t) for t in I]]
        new = np.array([[remap[int(t[0])], remap[int(t[2])], remap[int(t[1])]] for t in tri])
        G.set_accessor(p['indices'], np.concatenate([I, new]).reshape(-1))
        print('MIRRORED', gd['meshes'][mi]['name'], len(v), 'verts', len(new), 'triangles')
    G.save(out)
    print('SAVED', out)


if __name__ == '__main__':
    main()
