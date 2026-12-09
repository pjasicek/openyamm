#!/usr/bin/env python3
"""C-07 Arborist: the Smart Topology return's separate pieces (a machine of rigid plates, ball joints and moss).

    parts.py <glb> <out_dir>    writes parts.json (per component: triangles, centre, extent, bbox) and front/side
                                renders with the larger components numbered (work/parts/)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose  # noqa: E402


def load(path):
    glb = glb_pose.Glb(path)
    positions, triangles, offset = [], [], 0
    for mesh in glb.json['meshes']:
        for primitive in mesh['primitives']:
            p = glb.accessor(primitive['attributes']['POSITION']).astype(np.float64)
            t = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3)
            positions.append(p)
            triangles.append(t + offset)
            offset += len(p)
    return np.concatenate(positions), np.concatenate(triangles)


def components(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[T]
    n = weld.max() + 1
    graph = coo_matrix((np.ones(len(T) * 3), (np.r_[wt[:, 0], wt[:, 1], wt[:, 2]], np.r_[wt[:, 1], wt[:, 2], wt[:, 0]])),
                       shape=(n, n))
    _, label = connected_components(graph, directed=False)
    tri_label = label[wt[:, 0]]
    used, tri_comp = np.unique(tri_label, return_inverse=True)
    return tri_comp.reshape(-1), len(used)


def render(P, T, tri_comp, info, axes, out, title, size=1400):
    rng = np.random.default_rng(3)
    colours = rng.uniform(0.25, 0.95, (tri_comp.max() + 1, 3))
    a, b = axes
    depth_axis = 3 - a - b
    tris = P[T]
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    shade = 0.45 + 0.55 * np.abs(normal[:, depth_axis])
    order = np.argsort(tris[:, :, depth_axis].mean(1))
    lo = np.array([P[:, a].min(), P[:, b].min()]) - 0.02
    span = max(np.ptp(P[:, a]), np.ptp(P[:, b])) + 0.04
    scale = size / span

    def xy(q):
        return [((x - lo[0]) * scale, size - (y - lo[1]) * scale) for x, y in q]

    image = Image.new('RGB', (size, size), (40, 42, 46))
    draw = ImageDraw.Draw(image)
    for i in order:
        colour = tuple(int(255 * c) for c in colours[tri_comp[i]] * shade[i])
        draw.polygon(xy(tris[i][:, [a, b]]), fill=colour)
    for k, entry in info.items():
        if entry['triangles'] >= 60:
            c = entry['centre']
            (x, y), = xy([(c[a], c[b])])
            draw.text((x - 6, y - 5), str(k), fill=(0, 0, 0))
            draw.text((x - 7, y - 6), str(k), fill=(255, 255, 255))
    draw.text((8, 8), title, fill=(255, 255, 255))
    image.save(out)


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    P, T = load(path)
    tri_comp, count = components(P, T)
    info = {}
    for k in range(count):
        verts = np.unique(T[tri_comp == k])
        q = P[verts]
        info[k] = {'triangles': int((tri_comp == k).sum()), 'centre': q.mean(0).round(4).tolist(),
                   'min': q.min(0).round(4).tolist(), 'max': q.max(0).round(4).tolist()}
    (out / 'parts.json').write_text(json.dumps(info, indent=1))
    render(P, T, tri_comp, info, (0, 1), out / 'front.png', 'front (x right, y up), looking down -z')
    render(P, T, tri_comp, info, (2, 1), out / 'side.png', 'side (z right, y up)')
    print(count, 'components;', len(T), 'triangles')


if __name__ == '__main__':
    main()
