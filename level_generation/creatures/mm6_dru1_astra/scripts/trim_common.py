"""Shared helpers of the far-level trim (round 6, lead, 2026-12-19): GLB access, the far primitives, welding,
UV islands and the vertices a primitive shares with another primitive of its level (they must not move)."""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402

BODY, HEAD, CLOTH = 0, 1, 2
TRIMMED = (BODY, CLOTH)


def level_mesh(glb, level, shadow=False):
    name = f'Druidess_LOD{level}' + ('_Shadow' if shadow else '')
    return next(i for i, m in enumerate(glb.json['meshes']) if m['name'] == name)


def primitive_data(glb, primitive):
    """Attributes as float arrays (joints as int), triangles (n, 3) int64."""
    data = {key: glb.accessor(index) for key, index in primitive['attributes'].items()}
    data['JOINTS_0'] = data['JOINTS_0'].astype(np.int64)
    data['tri'] = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3)
    return data


def weld(positions):
    """Welded point id per vertex (exact float equality, as meshoptimizer's position remap)."""
    _, point = np.unique(np.asarray(positions, np.float32), axis=0, return_inverse=True)
    return point.reshape(-1)


def edges_of(tri):
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    return e


def open_border_vertices(tri, point):
    """Vertices on welded edges used by one triangle only."""
    e = edges_of(point[tri])
    unique, count = np.unique(e, axis=0, return_counts=True)
    border_points = np.unique(unique[count == 1])
    return np.isin(point, border_points)


def uv_islands(tri, vertex_count):
    """Island id per triangle: triangles joined by shared vertex indices (UV seams split vertices)."""
    rows = np.concatenate([tri[:, 0], tri[:, 1], tri[:, 2]])
    cols = np.concatenate([tri[:, 1], tri[:, 2], tri[:, 0]])
    graph = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(vertex_count, vertex_count))
    _, label = connected_components(graph, directed=False)
    return label[tri[:, 0]]


def shared_with_others(prims, k, tolerance=1e-6):
    """Vertices of primitive k at the position of a vertex of another primitive of the same level."""
    from scipy.spatial import cKDTree
    own = prims[k]['POSITION']
    others = np.concatenate([p['POSITION'] for i, p in enumerate(prims) if i != k])
    distance, _ = cKDTree(others).query(own)
    return distance <= tolerance
