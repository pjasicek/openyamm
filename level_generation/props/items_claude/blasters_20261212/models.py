"""Build the three long Ancients' blasters with the close-up pistol's four painted PBR atlases."""
from pathlib import Path
import shutil

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from bake import LIFT, SUPPORT, xb
import glb_io as glb

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[3] / 'assets_source/engine/view_model'
OUT = HERE / 'work'


def build(kind, tier):
    doc, data = glb.read(SOURCE / f'w_blaster_t{tier}.glb')
    mesh = doc['meshes'][0]
    prim = mesh['primitives'][0]
    a = prim['attributes']
    pos = glb.accessor(doc, data, a['POSITION']) @ LIFT
    normals = glb.accessor(doc, data, a['NORMAL']) @ LIFT
    uv = glb.accessor(doc, data, a['TEXCOORD_0'])
    faces = glb.accessor(doc, data, prim['indices']).reshape(-1, 3)

    # Join UV seams for component selection only. The source pieces are ordered by their leftmost vertex.
    points, index = np.unique(pos.round(4), axis=0, return_inverse=True)
    corners = index.ravel()[faces]
    edges = (corners.ravel(), np.roll(corners, 1, axis=1).ravel())
    graph = coo_matrix((np.ones(corners.size), edges), shape=(len(points), len(points)))
    count, labels = connected_components(graph, directed=False)
    assert count == 18, 'The pistol mesh changed'
    parts = labels[corners[:, 0]]
    out = []

    def shape(ids, center=None, size=None, turn=np.eye(3)):
        indices = faces[np.isin(parts, ids)].ravel()
        p = pos[indices]
        lo, hi = p.min(axis=0), p.max(axis=0)
        scale = np.array(size) / (hi - lo) if size else np.ones(3)
        if center is not None:
            p = ((p - (hi + lo) / 2) * scale) @ turn.T + center
        n = (normals[indices] / scale) @ turn.T
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        out.append(np.column_stack((p @ LIFT.T, n @ LIFT.T, uv[indices])))

    # Keep the palm, cell window and domed back. A raised spine and paired swept cheeks frame the second cell.
    shape(list(range(7)) + [8, 10, 11, 12, 13, 15])
    # A jewel in a stepped bezel on the back, the part seen closest to the camera.
    shape([0], (-5.85, 6.1, 0), (0.85, 2.45, 2.45))
    shape([5], (-6.22, 6.1, 0), (1.42, 0.62, 1.42), xb.rot_z(90))
    shape([1], (10.7, 4.65, 0), (12, 2.45, 3.45))
    shape([2, 3, 8, 10, 13, 15], (10.85, 7.07, 0), (11.4, 3.25, 3.4))
    shape([7, 9, 14], (5.5, 9.02, 0), (14, 1.75, 1.15))
    shape([6], SUPPORT, (3.4, 8.65, 2.7), xb.rot_z(24))
    shape([1], (12.5, -4.1, 0), (3.4, 0.9, 2.85))
    for sign in (-1, 1):
        shape([17], (5.4, 5.3, sign*1.41), (8, 2.8, 0.55), xb.rot_z(8))
        shape([1], (13, 4.9, sign*1.64), (7.5, 1.05, 0.6))
    if kind == 'rifle':
        # A long, narrow fluted silhouette with a forked crest.
        shape([16], (27, 6.1, 0), (22, 3.3, 3.3))
        shape([8], (23.6, 6.1, 0), (13.5, 2.45, 2.45))
        for sign in (-1, 1):
            shape([17], (20.2, 6.9, sign*1.37), (9.5, 3.5, 0.96), xb.rot_z(-4))
            shape([17], (36, 6.1, sign*1.6), (7.8, 2.3, 0.7), xb.rot_y(-sign*4))
        shape([1], (6.2, 10.1, 0), (9.5, 1.15, 1.15))
        shape([0], (0.9, 10.1, 0), (2.5, 2.7, 2.7))
        shape([5], (-0.3, 10.1, 0), (1.8, 0.6, 1.8), xb.rot_z(90))
        shape([8], (6.2, 10.1, 0), (8.5, 1.65, 1.65))
        for x in (2.4, 9.8):
            shape([2], (x, 10, 0), (1.35, 2.4, 2.45))
    elif kind == 'shotgun':
        # Seven short lobes in a flower around the core.
        shape([0], (15.8, 6, 0), (5, 7.3, 7.3))
        shape([0], (18.9, 6, 0), (1.3, 7.3, 7.3), xb.rot_y(180))
        shape([16], (23.3, 6, 0), (11, 2.1, 2.1))
        for i in range(6):
            turn = xb.rot_x(i*60)
            center = np.array([22.7, 6, 0]) + turn[:, 1]*2.24
            shape([8], center, (9.8, 1.9, 1.9), turn)
            for dx in (-2.7, 0, 3.1):
                shape([2], center + [dx, 0, 0], (1.3, 2.13, 2.13), turn)
            shape([17], np.array([19.3, 6, 0]) + turn[:, 1]*3.05, (6.6, 1.55, 1.45), turn)
    else:
        # Broad bell, four flared petals and luminous seams.
        shape([16], (24.7, 6.2, 0), (18, 8.6, 8.6))
        shape([8], (23.6, 6.2, 0), (14, 6.35, 6.35))
        for angle in range(45, 360, 90):
            turn = xb.rot_x(angle)
            shape([17], np.array([24, 6.2, 0]) + turn[:, 1]*3.85, (15, 3, 2), turn @ xb.rot_z(8))

    verts, indices = np.unique(np.vstack(out).astype('<f4'), axis=0, return_inverse=True)
    name = f'w_blaster_{kind}'
    mesh['name'] = doc['nodes'][0]['name'] = name
    doc['materials'][0]['name'] = f'{name}_t{tier}'
    views = [glb.view_bytes(doc, data, i) for i in range(len(doc['bufferViews']))]
    for attr, values in ((a['POSITION'], verts[:, :3]), (a['NORMAL'], verts[:, 3:6]),
                         (a['TEXCOORD_0'], verts[:, 6:]), (prim['indices'], indices.reshape(-1, 1).astype('<u4'))):
        acc = doc['accessors'][attr]
        acc['count'] = len(values)
        if 'min' in acc:
            acc['min'], acc['max'] = values.min(0).tolist(), values.max(0).tolist()
        views[acc['bufferView']] = values.tobytes()
    target = OUT / f'{name}_t{tier}.glb'
    glb.write(target, doc, views)
    if tier == 2:
        shutil.copyfile(target, OUT / f'{name}.glb')
    print(target.name, indices.size // 3, 'triangles')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for model in ('rifle', 'shotgun', 'cannon'):
        for skin in range(1, 5):
            build(model, skin)
