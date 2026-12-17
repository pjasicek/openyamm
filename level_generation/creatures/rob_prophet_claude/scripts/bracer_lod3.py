"""Keep the four-face left cuff plate convex after reduction and skinning.
Input is the v6 bracer export. Use before installing the model.
"""
import sys

import numpy as np

from glb import Glb


def repair(g, mesh):
    prim = mesh['primitives'][0]
    attr = prim['attributes']
    tri = g.accessor(prim['indices']).reshape(-1, 3)
    v = np.unique(tri[:4])
    pos = g.accessor(attr['POSITION'])
    points, index = np.unique(pos[v].astype(float), axis=0, return_inverse=True)
    assert len(points) == 4 and not np.intersect1d(v, tri[4:]).size
    assert np.linalg.norm(points.mean(0) - [0.404, 0.87, 0.02]) < 0.01
    assert not any(np.any(np.all(pos[tri[4:]] == point, axis=-1)) for point in points)

    # Preserve the UVs, face order and outline. Move the collapsed corners across
    # their best-fit plane to give the plate 1.4 mm of thickness in the bind pose.
    centre = points.mean(0)
    axis = np.linalg.svd(points - centre, full_matrices=False)[2][-1]
    heights = (points - centre) @ axis
    assert max(abs(heights)) < 0.0003
    points -= np.outer(heights + np.sign(heights) * 0.0007, axis)
    pos[v] = points[index.ravel()]
    a, b, c = pos[tri[:4]].astype(float).transpose(1, 0, 2)
    faces = np.cross(b - a, c - a)
    faces /= np.linalg.norm(faces, axis=1, keepdims=True)
    assert np.all(np.sum((a - centre) * faces, axis=1) > 0)

    # Independent twist blends had folded the thin plate through itself on Death.
    # Give all corners the same forearm blend, including duplicates at UV seams.
    joints = g.accessor(attr['JOINTS_0'])
    weights = g.accessor(attr['WEIGHTS_0'])
    assert np.all(joints[v, 0] == 15) and set(joints[v, 1]) == {0, 14}
    assert weights[v, 0].min() > .91 and not weights[v, 2:].any()
    weights[v] = weights[v].mean(0)
    joints[v, 1] = 14
    for name, data in [('POSITION', pos), ('JOINTS_0', joints), ('WEIGHTS_0', weights)]:
        g.set_accessor(attr[name], data)
    if not mesh['name'].endswith('_Shadow'):
        assert len(v) == 12
        normals = g.accessor(attr['NORMAL'])
        normals[tri[:4]] = faces[:, None, :]
        g.set_accessor(attr['NORMAL'], normals)


if __name__ == '__main__':
    source, output = sys.argv[1:]
    glb = Glb(source)
    for name in ('M174_LOD3', 'M174_LOD3_Shadow'):
        repair(glb, next(m for m in glb.doc['meshes'] if m['name'] == name))
    glb.save(output)
