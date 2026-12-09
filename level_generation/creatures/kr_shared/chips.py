"""Tiny Smart Topology chips that float free of the body (lane C): collapse them to their centre, unseen, keeping
their faces (a paid layout's face count and order). A numpy rig calls collapse_free_chips(P, T, tri_comp) before
writing; claude_shared/detached_parts_audit.py then finds no part hovering off the body at bind."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree


def collapse_free_chips(P, T, tri_comp, tiny=8, gap=0.005, points=(), reach=0.01):
    """The body is the cluster of pieces that touch (within `gap`, surfaces sampled on a 4 x 4 barycentric grid per
    triangle) the largest piece, directly or through other pieces, as the detached-parts audit groups them. Pieces of
    `tiny` triangles or fewer outside it collapse to their centre. `points` (bind positions, as the detached-parts audit
    reports a part's centre) also collapse the tiny piece whose centre lies within `reach` of one: chips the audit sees
    hovering although they touch other chips (its plate rule; the Mister's five moss chips, 2026-12-05)."""
    sizes = np.bincount(tri_comp)
    grid = np.array([(i, j) for i in range(5) for j in range(5 - i)], float) / 4
    bary = np.column_stack([grid, 1 - grid.sum(1)])
    samples = np.einsum('sk,fkd->fsd', bary, P[T]).reshape(-1, 3)
    owner = np.repeat(tri_comp, len(bary))
    pairs = cKDTree(samples).query_pairs(gap, output_type='ndarray')
    a, b = owner[pairs[:, 0]], owner[pairs[:, 1]]
    keep = a != b
    graph = coo_matrix((np.ones(keep.sum()), (a[keep], b[keep])), shape=(len(sizes), len(sizes)))
    _, cluster = connected_components(graph, directed=False)
    body = cluster[np.argmax(sizes)]
    P = P.copy()
    hidden, left = [], []
    free = cluster != body
    centres = np.array([P[np.unique(T[tri_comp == k])].mean(0) if sizes[k] <= tiny and len(points) else (np.inf,) * 3
                        for k in range(len(sizes))])
    for point in points:
        d = np.linalg.norm(centres - np.asarray(point), axis=1)
        if d.min() <= reach:
            free[np.argmin(d)] = True
        else:
            print(f'chips: no tiny piece within {reach} of {point} (nearest {d.min():.4f})')
    for k in np.flatnonzero(free):
        if sizes[k] <= tiny:
            vertices = np.unique(T[tri_comp == k])
            P[vertices] = P[vertices].mean(0)
            hidden.append(f'{k} ({sizes[k]} t)')
        else:
            left.append(f'{k} ({sizes[k]} t)')
    print(f'chips: {len(hidden)} free ones collapsed ({", ".join(hidden)}); larger free pieces kept: {", ".join(left)}')
    return P
