"""Identify the overlapping thigh and hip armour by their connected geometry."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def plate_regions(xyz):
    points, ids = np.unique(xyz.reshape(-1, 3).round(5), axis=0, return_inverse=True)
    faces = ids.reshape(-1, 3)
    edges = coo_matrix((np.ones(faces.size), (faces.ravel(), np.roll(faces, 1, axis=1).ravel())))
    _, labels = connected_components(edges, directed=False)
    x, y = points[:, :2].T
    thigh, = np.intersect1d(labels[y < .55], labels[y > 1.0])
    hip, = np.intersect1d(labels[(x < -.21) & (y < .8)], labels[y > 1.0])
    assert .74 < y[labels == hip].min() < .76 and thigh != hip
    parts = labels[faces[:, 0]]
    return parts == thigh, parts == hip
