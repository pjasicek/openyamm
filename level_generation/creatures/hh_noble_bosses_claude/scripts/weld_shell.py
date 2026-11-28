#!/usr/bin/env python3
"""V-C2b-court2 (lead ruling 6): weld the shell primitive's near-coincident vertices and drop the triangles that become
degenerate. The old hes_* shells carry zero or sub-millimetre edges whose two ends are skinned differently: in motion
they stretch 100-470x (the gate's arm_stretch). In place on every LOD's `<prefix>_Shell*` primitive:

- vertices closer than --tol (0.1 mm) are clustered (union-find); every member takes the cluster representative's
  position and skin (JOINTS_n/WEIGHTS_n); normals and UVs stay per vertex;
- triangles with two corners in one cluster (zero area after the weld) are dropped (index accessor shortened in place);
- --fix-weights <clip>@<t> [--ratio 3] [--max-dist m]: shell vertices of triangles still stretched over --ratio at that pose copy the
  skin of the nearest body vertex (prim 0, LOD0 only; the old weights there are the cause, not the clip), when it lies within --max-dist (rest).

    weld_shell.py <in.glb> <out.glb> <prefix> [--tol 0.0001] [--fix-weights Noble_Flight@0.5 ...] [--ratio 3]
Prints counts per primitive. Only the shell primitives' buffers change; the layout of the file is otherwise kept.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def raw(g, ai):
    a = g.json['accessors'][ai]; v = g.json['bufferViews'][a['bufferView']]
    dt = np.dtype(DT[a['componentType']]); w = W[a['type']]
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0); stride = v.get('byteStride', 0) or dt.itemsize * w
    return np.ndarray((a['count'], w), dtype=dt, buffer=g.bin, offset=start, strides=(stride, dt.itemsize))


def clusters(pos, tol):
    parent = np.arange(len(pos))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i, j in cKDTree(pos).query_pairs(tol):
        a, b = find(i), find(j)
        if a != b:
            parent[max(a, b)] = min(a, b)
    return np.array([find(i) for i in range(len(pos))])


def stretched(model, prim_index, clip, t, ratio):
    w = model.world(model.sample(clip, t)); posed = model.skinned_positions(w)
    pts, tri = posed[prim_index]
    rest = model.skinned_positions(model.world({}))[prim_index][0]
    worst = np.zeros(len(tri))
    for a, b in ((0, 1), (1, 2), (2, 0)):
        lr = np.linalg.norm(rest[tri[:, a]] - rest[tri[:, b]], axis=1)
        lp = np.linalg.norm(pts[tri[:, a]] - pts[tri[:, b]], axis=1)
        worst = np.maximum(worst, lp / np.maximum(lr, 1e-9))
    return tri, worst


def main():
    a = sys.argv[1:]
    tol, ratio, fixes, maxd = 1e-4, 3.0, [], np.inf
    while '--max-dist' in a:
        i = a.index('--max-dist'); maxd = float(a[i + 1]); a = a[:i] + a[i + 2:]
    while '--tol' in a:
        i = a.index('--tol'); tol = float(a[i + 1]); a = a[:i] + a[i + 2:]
    while '--ratio' in a:
        i = a.index('--ratio'); ratio = float(a[i + 1]); a = a[:i] + a[i + 2:]
    while '--fix-weights' in a:
        i = a.index('--fix-weights'); c, t = a[i + 1].split('@'); fixes.append((c, float(t))); a = a[:i] + a[i + 2:]
    src, dst, prefix = a
    g = glb_pose.Glb(src)
    for mi, mesh in enumerate(g.json['meshes']):
        for pi, p in enumerate(mesh['primitives']):
            name = p.get('extras', {}).get('name') or g.json['materials'][p['material']].get('name', '')
            if not name.startswith(prefix + '_Shell'):
                continue
            at = p['attributes']; pos = raw(g, at['POSITION'])
            cid = clusters(pos.astype(np.float64), tol)
            moved = int((cid != np.arange(len(cid))).sum())
            for key in [k for k in at if k.startswith(('POSITION', 'JOINTS_', 'WEIGHTS_'))]:
                arr = raw(g, at[key]); arr[:] = arr[cid]
            idx = raw(g, p['indices']).reshape(-1, 3); c = cid[idx]
            keep = (c[:, 0] != c[:, 1]) & (c[:, 1] != c[:, 2]) & (c[:, 2] != c[:, 0])
            kept = idx[keep].copy(); n = len(kept)
            flat = raw(g, p['indices']).reshape(-1); flat[:n * 3] = kept.reshape(-1)
            g.json['accessors'][p['indices']]['count'] = n * 3
            print(f'mesh {mi} {mesh.get("name")} prim {pi} {name}: {len(pos)} verts, {moved} welded onto '
                  f'{len(np.unique(cid[cid != np.arange(len(cid))]))} reps, triangles {len(idx)} -> {n} '
                  f'(dropped {len(idx) - n})')
    g.write(dst)
    if not fixes:
        return
    # LOD0: remaining stretched shell triangles copy the nearest body vertex's skin (prim 0 = body)
    model = glb_pose.Model(glb_pose.Glb(dst))
    g = glb_pose.Glb(dst); mesh = g.json['meshes'][0]
    shell = next(i for i, p in enumerate(mesh['primitives'])
                 if (p.get('extras', {}).get('name') or g.json['materials'][p['material']].get('name', ''))
                 == prefix + '_Shell')
    rest = model.skinned_positions(model.world({}))
    body = rest[0][0]; tree = cKDTree(body)
    verts = set()
    for clip, t in fixes:
        tri, worst = stretched(model, shell, clip, t, ratio)
        bad = tri[worst > ratio]; verts |= set(bad.reshape(-1).tolist())
        print(f'{clip}@{t}: {len(bad)} shell triangles over {ratio}x before weight copy (max {worst.max():.1f}x)')
    verts = np.array(sorted(verts), int)
    if len(verts):
        dist, near = tree.query(rest[shell][0][verts])
        verts, near = verts[dist <= maxd], near[dist <= maxd]
        bp, sp = mesh['primitives'][0]['attributes'], mesh['primitives'][shell]['attributes']
        for key in ('JOINTS_0', 'WEIGHTS_0'):
            src_arr = raw(g, bp[key]); dst_arr = raw(g, sp[key])
            if src_arr.dtype != dst_arr.dtype:
                raise SystemExit(f'{key}: body {src_arr.dtype} vs shell {dst_arr.dtype}')
            dst_arr[verts] = src_arr[near]
        g.write(dst)
        model = glb_pose.Model(glb_pose.Glb(dst))
        for clip, t in fixes:
            tri, worst = stretched(model, shell, clip, t, ratio)
            print(f'{clip}@{t}: {int((worst > ratio).sum())} over {ratio}x after copying {len(verts)} vertices '
                  f'(max {worst.max():.1f}x)')


if __name__ == '__main__':
    main()
