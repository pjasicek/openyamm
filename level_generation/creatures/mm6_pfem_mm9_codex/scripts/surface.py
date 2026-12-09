"""Common geometry of the new sculpt; coordinates are glTF Y-up, +Z towards the face."""
from pathlib import Path
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'mm6_pfem_rebuild_claude/scripts'))
from glbio import Glb


def normals(v, t):
    tri = v[t]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    _, ix = np.unique(v.round(6), axis=0, return_inverse=True)
    s = np.zeros((ix.max() + 1, 3))
    for corner in t.T:
        np.add.at(s, ix[corner], n)
    return (s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12))[ix]


def components(v, t):
    u, ix = np.unique(v.round(5), axis=0, return_inverse=True)
    tri = ix[t]
    graph = coo_matrix((np.ones(tri.size), (tri.ravel(), np.roll(tri, 1, axis=1).ravel())), shape=(len(u),len(u)))
    _, labels = connected_components(graph, directed=False)
    return np.argsort(np.argsort(-np.bincount(labels)))[labels[ix]]


def primitive(g, v, t, uv, n, material=None, joints=None, weights=None):
    # Split vertices only at texture seams. Positions and skinning survive unchanged on either side.
    triple = np.column_stack((t.ravel(), np.round(uv.reshape(-1, 2), 7)))
    corners, inverse = np.unique(triple, axis=0, return_inverse=True)
    vi = corners[:, 0].astype(int)
    attrib = {k:g.add(a,5126,kind,34962) for k,a,kind in (
        ('POSITION',v[vi],'VEC3'), ('NORMAL',n[vi],'VEC3'), ('TEXCOORD_0',corners[:,1:],'VEC2'))}
    if joints is not None:
        attrib.update(JOINTS_0=g.add(joints[vi],5121,'VEC4',34962), WEIGHTS_0=g.add(weights[vi],5126,'VEC4',34962))
    p = {'attributes':attrib,'indices':g.add(inverse,5123,'SCALAR',34963),'mode':4}
    if material is not None:
        p['material']=material
    return p


def sculpt():
    glb = Glb(P / 'meshy/body/model_urls_glb.glb')
    data = glb.prim(0,0)
    return glb, data['POSITION'].astype(float), data['idx']
