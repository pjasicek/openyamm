"""F4 Eye gate: compare clips, check open tube ends and measure the crown albedo.

Run with the shared gltf_venv Python and either staged runtime LOD0 or the final GLB.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from glb import Glb

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'rise_of_baa/scripts'))
sys.path.insert(0, str(project.parent / 'claude_shared'))
import clips_unchanged
import extra_clip_gates as ecg


def depth(points, rim, skull):
    """Signed distance to the lower skin surface along the local vertical of the brain."""
    origin = points[rim]
    a, b, c = points[skull].transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0] * v[:, 2] - u[:, 2] * v[:, 0]
    take = det > 1e-10
    a, u, v, det = a[take], u[take], v[take], det[take]
    x = origin[:, None, 0] - a[:, 0]
    z = origin[:, None, 2] - a[:, 2]
    s = (x * v[:, 2] - z * v[:, 0]) / det
    t = (z * u[:, 0] - x * u[:, 2]) / det
    y = a[:, 1] + s * u[:, 1] + t * v[:, 1]
    lower = np.where((s >= 0) & (t >= 0) & (s + t <= 1), y, np.inf).min(axis=1)
    return origin[:, 1] - lower


def check(path):
    before = project / 'export/pre_f4' / path.name.replace('_runtime_lod0', '')
    clips, skins, _ = clips_unchanged.signature(before)
    updated, binds, _ = clips_unchanged.signature(path)
    assert clips.keys() == updated.keys() and skins == binds
    for name in clips:
        assert clips[name] == updated[name], name
    body = ecg.Body(path)
    model = body.model
    data = model.primitives[0]
    p, tri = data['positions'], data['triangles']
    joints = np.array([body.names[i] for i in model.joints])
    bones = joints[data['joints']]
    active = data['weights'] > 0
    _, ids = np.unique(np.round(p / 1e-5), axis=0, return_inverse=True)
    ids = ids.ravel()
    edges = ids[np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])]
    unique, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    graph = coo_matrix((np.ones(len(edges)), edges.T), shape=(ids.max() + 1,) * 2)
    part = connected_components(graph, directed=False)[1][ids]
    boundary = np.isin(ids, unique[counts == 1])
    head = np.bincount(part).argmax()
    skull = tri[part[tri[:, 0]] == head]
    tentacles = np.unique(part[np.any(np.char.startswith(bones, 'Tent') & active, axis=1)])
    assert len(tentacles) == 8
    roots = np.flatnonzero(boundary & np.isin(part, tentacles))
    roots = roots[np.unique(ids[roots], return_index=True)[1]]
    assert len(roots) == 80
    d = depth(p, roots, skull)
    if np.any(d < 0):
        print('Outside', p[roots[d < 0]], d[d < 0])
    print(path.name, len(clips), 'clips and binds identical.', len(roots), 'tentacle rim vertices,',
          (d < 0).sum(), 'outside at rest. Worst depth %.2f mm' % (1000 * d.min()))
    box = list(joints).index('Box01')
    worst, exposed, frames = np.inf, 0, 0
    for name in clips:
        for t in ecg.frames(model, name, 30):
            world = model.world(model.sample(name, float(t)))
            points = model.skinned_positions(world)[0][0]
            loc = np.linalg.inv(world[model.joints[box]] @ model.inverse_binds[box])
            local = points @ loc[:3, :3].T + loc[:3, 3]
            nearest = depth(local, roots, skull).min()
            exposed += nearest < -1e-5
            frames += 1
            worst = min(worst, nearest)
    print('Poses at 30 fps:', frames, 'exposed:', exposed, 'minimum depth %.2f mm' % (1000 * worst))
    glb = Glb(path)
    prim = glb.doc['meshes'][0]['primitives'][0]
    uv = glb.accessor(prim['attributes']['TEXCOORD_0'])
    crown = skull[p[skull, 1].mean(axis=1) > 1.36]
    image = glb.image(0)
    cols, rows = (uv[crown].mean(axis=1) * image.size).astype(int).T
    colours = np.asarray(image.convert('RGB'))[rows, cols]
    print(len(crown), 'crown face centres. Median RGB', np.median(colours, axis=0),
          'neutral white (>200 in every channel)', np.all(colours > 200, axis=1).sum())
    assert np.all(d > 0) and exposed == 0
    if '_a' in path.stem:
        return
    for name in ('Box06', 'Box10', 'Box14', 'Box47', 'Box57'):
        # All copies of each open end should be rigidly weighted to its corresponding closed eye.
        joint = np.any((bones == name) & active, axis=1)
        shells = np.unique(part[joint])
        ball, = [k for k in shells if not np.any(boundary & (part == k))]
        tips = np.flatnonzero(boundary & joint)
        assert len(tips) and np.all(bones[tips][active[tips]] == name)
        centre = p[part == ball].mean(axis=0)
        a, b, c = p[tri[part[tri[:, 0]] == ball]].transpose(1, 0, 2)
        margins = []
        for tip in p[tips]:
            axis = tip - centre
            length = np.linalg.norm(axis)
            ray = np.broadcast_to(axis / length, a.shape)
            matrix = np.stack([b - a, c - a, -ray], axis=-1)
            valid = np.abs(np.linalg.det(matrix)) > 1e-12
            s, t, radius = np.einsum('ijk,ik->ij', np.linalg.inv(matrix[valid]), centre - a[valid]).T
            hits = radius[(s >= 0) & (t >= 0) & (s + t <= 1) & (radius > 0)]
            margins.append(hits.min() - length)
        depth_mm = 1000 * min(margins)
        print(name, 'rigidly seated, radial tip margin %.2f mm' % depth_mm)
        assert depth_mm > 0


for arg in sys.argv[1:]:
    check(Path(arg))
