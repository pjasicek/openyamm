"""Face groups of the Tyrant parts (welded source LOD0, part coordinates: metres, origin bottom centre, +Y up, +Z
front) and their default LOD0 ratios. Kept groups (ratio 1.0) stay exact: small separate pieces (sinew wraps, rivets,
spike pieces: connected components of at most SMALL faces) and the scythe's grip bands."""
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SMALL = 80
P = Path(__file__).resolve().parents[1]


def components(V, F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    adj = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V)))
    _, lab = connected_components(adj, directed=False)
    flab = lab[F[:, 0]]
    return flab, np.bincount(flab)


def groups(part, V, F):
    flab, sizes = components(V, F)
    c = V[F].mean(1)
    small = sizes[flab] <= SMALL
    if part == 'ty_scythe':
        band = json.loads((P / 'work/grip_band.json').read_text())
        ax = np.array(band['axis_xz'])
        margin = 0.1 / band['scale']          # 10 cm of the fitted model either side of the joints
        r = np.hypot(c[:, 0] - ax[0], c[:, 2] - ax[1])
        haft = (r < 0.22) & (c[:, 1] < 3.3)
        y = c[:, 1]
        grip_r = (y > band['R'][0] - margin) & (y < band['R'][1] + margin)
        # the left hand's holding band (stand, walk, run, hit, fidget; attack/strike slide down the haft)
        grip_l = (y > 1.68 - margin) & (y < 2.31 + margin)
        g = np.full(len(F), 2)
        g[haft] = 1
        g[haft & (grip_r | grip_l)] = 0
        return g, ['grip', 'haft', 'blade']
    rank = np.empty(len(sizes), int)
    rank[np.argsort(-sizes, kind='stable')] = np.arange(len(sizes))
    fr = rank[flab]
    names = ['small', 'main'] + [n for n, _ in RANKED.get(part, [])]
    g = np.where(small, 0, 1)
    g[(fr == 0)] = 1
    for i, (name, ranks) in enumerate(RANKED.get(part, [])):
        g[np.isin(fr, ranks)] = 2 + i
    return g, names


# Named components by size rank (0 = the largest); see work/views/comp_<part>.png
RANKED = {
    'ty_helm': [('horns', [1, 2]), ('horn_wraps', [3, 4])],
    'ty_ribcage': [('skull', [1]), ('strap', [2])],
    'ty_pauldron': [('plates', [1]), ('spikes', [2]), ('skull', [3])],
    'ty_bracer': [('wraps', [1, 2, 3])],
}


RATIOS = {
    'ty_helm': {'main': 0.5},
    'ty_ribcage': {'main': 0.5, 'skull': 0.7, 'strap': 0.6},
    'ty_pauldron': {'main': 0.5, 'plates': 0.5, 'skull': 0.7},
    'ty_bracer': {'main': 0.5, 'wraps': 0.8},
    'ty_greave': {'main': 0.5},
    'ty_scythe': {'haft': 0.8, 'blade': 0.45},
}
