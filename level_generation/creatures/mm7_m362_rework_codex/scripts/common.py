from pathlib import Path
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[2]
SHARED = P.parent / 'claude_shared'
sys.path.insert(0, str(SHARED / 'floor'))
from glb_pose import Glb, Model

BASE = P / 'work/before_rework/mm7_m362.glb'
DONOR = P / 'work/01_pmale.glb'
OUT = P / 'export/mm7_m362.glb'

def shells(pr):
    pos = pr['positions']
    _, inv = np.unique(pos.round(6), axis=0, return_inverse=True)
    t = inv.ravel()[pr['triangles']]
    graph = coo_matrix((np.ones(t.size), (t.ravel(), np.roll(t, 1, axis=1).ravel())),
                       shape=(inv.max()+1,)*2)
    return connected_components(graph, directed=False)[1][inv.ravel()]
