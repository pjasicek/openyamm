"""Keep each old chart upright. LOD1 samples the same maps, so pack its footprints with LOD0."""
from pathlib import Path
import sys
import numpy as np
import shapely
from shapely import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

project = Path(__file__).resolve().parents[1]
from glb import Glb

g = Glb(project / 'work/before_rework/mm6_spi1.glb')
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

# Sew the smallest charts across a shared physical edge. Move the LOD1 footprint
# with the same similarity so its approved texture samples follow the UV edit.
from collections import defaultdict
xyz=g.accessor(g.doc['meshes'][0]['primitives'][0]['attributes']['POSITION'])
tri=g.accessor(g.doc['meshes'][0]['primitives'][0]['indices']).reshape(-1,3)
v=np.unique(xyz,axis=0,return_inverse=True)[1].ravel()[tri]
edges=defaultdict(list)
for i,f in enumerate(v):
    for j in range(3):
        a,b=j,(j+1)%3
        if f[a]>f[b]: a,b=b,a
        edges[(f[a],f[b])].append((i,a,b))
z=corners[...,0].astype(float)+1j*corners[...,1]
def outline(z):
    u=np.stack((z.real,z.imag),axis=-1)
    return shapely.union_all(shapely.polygons(u)).buffer(0)
count=0
for edge, rows in edges.items():
    if len(rows)!=2: continue
    (i,a,b),(j,c,d)=rows
    u,w=labels[i],labels[j]
    if u==w: continue
    if sum(labels[:len(tri)]==w)>sum(labels[:len(tri)]==u):
        i,j,a,b,c,d,u,w=j,i,c,d,a,b,w,u
    if sum(labels[:len(tri)]==w)>7 or abs(z[j,d]-z[j,c])<1e-8:continue
    k=(z[i,b]-z[i,a])/(z[j,d]-z[j,c])
    if not .85<abs(k)<1.17:continue
    moved=(z[labels==w]-z[j,c])*k+z[i,a]
    if outline(z[labels==u]).intersection(outline(moved)).area>1e-11:continue
    z[labels==w]=moved;labels[labels==w]=u;count+=1
np.savez(project/'work/layout.npz',uv=np.stack((z.real,z.imag),axis=-1),island=labels,original=corners)
print('Sewn edges',count)
