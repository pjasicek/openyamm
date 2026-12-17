"""Close the visible gap at the front of the large abdomen on the w6 widow, before LOD reduction.

The hole around the pedicel is an open mesh boundary. Roll its exposed left edge inwards
under the thorax. Work in bind-space metres, welding the UV splits only for the shape
and normal calculations. Keep all original vertices, UVs, weights, clips and textures.
Usage: tuck_waist.py <w6-runtime-lod0.glb> <output.glb>
"""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

from shrink_shadow_lods import read_glb, view, write_glb


def fade(start, end, value):
    u = np.clip((value - start) / (end - start), 0, 1)
    return u * u * (3 - 2 * u)


def shape(points, faces, seed):
    edges = Counter(tuple(sorted((a, b))) for face in faces for a, b in zip(face, np.roll(face, 1)))
    adjacent = defaultdict(set)
    rim = np.zeros(len(points), bool)
    for (a, b), count in edges.items():
        adjacent[a].add(b)
        adjacent[b].add(a)
        if count == 1:
            rim[[a, b]] = True

    # Only the abdomen and its continuous pedicel. The coxae are separate pieces.
    body = np.zeros(len(points), bool)
    stack = [seed]
    while stack:
        i = stack.pop()
        if not body[i]:
            body[i] = True
            stack.extend(adjacent[i])
    if (rim & body).sum() != 25:
        raise ValueError('Expected the w6 widow with the 25-vertex pedicel opening')

    x, y, z = points.T
    collar = (body * fade(-0.15, 0.015, z) * fade(0.566, 0.450, y)
              * fade(0.316, 0.406, y) * fade(0.090, 0.036, z))
    moved = points.copy()
    moved[:, 1] -= 0.031 * collar
    moved[:, 2] += 0.002 * collar * fade(0.405, 0.427, y)

    # Roll the exposed rim over one adjacent ring to avoid a hard crease.
    edge = 0.44 * fade(-0.004, 0.012, z) * fade(-0.004, -0.027, x) * rim * body
    amount = edge.copy()
    for i in np.flatnonzero(edge):
        for j in adjacent[i]:
            amount[j] = max(amount[j], 0.32 * edge[i])
    moved += (np.array([-0.004, 0.363, -0.009]) - moved) * amount[:, None]
    return moved


def normals(points, faces):
    # Angle-weighted normals across UV splits.
    a, b, c = points[faces].transpose(1, 0, 2)
    raw = np.cross(b - a, c - a)
    area = np.linalg.norm(raw, axis=1)
    unit = raw / area[:, None]
    out = np.zeros_like(points)
    for i in range(3):
        lengths = np.einsum('ij,ij->i', b - a, c - a)
        angle = np.arctan2(area, lengths)
        np.add.at(out, faces[:, i], unit * angle[:, None])
        a, b, c = b, c, a
    return unit, area, out / np.linalg.norm(out, axis=1)[:, None]


def main(src, dst):
    doc, binary = read_glb(src)
    node = next(n for n in doc['nodes'] if n.get('name') == 'Spider' and 'mesh' in n)
    if len(doc['meshes']) != 1:
        raise ValueError('Run the tuck on LOD0 before building the reduced levels')
    prim = doc['meshes'][node['mesh']]['primitives'][0]
    attrs = {k: view(doc, binary, a)[0] for k, a in prim['attributes'].items()}
    joints = [doc['nodes'][i]['name'] for i in doc['skins'][node['skin']]['joints']]
    abdomen = attrs['JOINTS_0'] == joints.index('Abdomen')
    weight = (attrs['WEIGHTS_0'] * abdomen).sum(axis=1)
    pos = attrs['POSITION']
    points, inv = np.unique(pos, axis=0, return_inverse=True)
    inv = inv.ravel()
    faces = inv[view(doc, binary, prim['indices'])[0].reshape(-1, 3)]
    before = points.astype(float)
    after = shape(before, faces, inv[weight.argmax()])
    face0, area0, _ = normals(before, faces)
    face1, area1, normal = normals(after, faces)
    dot = (face0 * face1).sum(axis=1)
    ratio = area1 / area0
    if not ((dot > 0).all() and (ratio > 0.25).all() and (ratio < 2).all() and np.isfinite(normal).all()):
        raise ValueError('Widow waist introduced an inverted, degenerate or overstretched triangle')
    moved = np.any(after != before, axis=1)
    touched = np.zeros(len(points), bool)
    touched[faces[moved[faces].any(axis=1)]] = True
    pos[:] = after[inv]
    attrs['NORMAL'][touched[inv]] = normal[inv[touched[inv]]]
    write_glb(dst, doc, binary)
    print(f'WAIST {moved.sum()} vertices moved, min normal dot {dot.min():.3f}, '
          f'area ratio {ratio.min():.3f}..{ratio.max():.3f}')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))

