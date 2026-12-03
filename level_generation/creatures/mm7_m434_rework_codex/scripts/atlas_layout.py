"""Keep each old chart upright. LOD1 samples the same maps, so pack its footprints with LOD0."""
from pathlib import Path
import sys
import numpy as np
import shapely
from shapely import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'mm8_m560_texpass_claude/scripts'))
from glb import Glb

g = Glb(project / 'work/before_rework/mm7_m434.glb')
corners = []
for m in g.doc['meshes'][:2]:
    prim = m['primitives'][0]
    uv = g.accessor(prim['attributes']['TEXCOORD_0'])
    corners.append(uv[g.accessor(prim['indices']).reshape(-1, 3)])
corners = np.concatenate(corners)
polygons = shapely.polygons(corners)
a, b = STRtree(polygons).query(polygons, predicate='intersects')
n = len(polygons)
_, labels = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
print('Combined footprints:', labels.max() + 1)
np.savez(project / 'work/layout.npz', uv=corners, island=labels)
