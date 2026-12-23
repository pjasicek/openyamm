"""Joints (bind heads, Blender axes), clips and meshes of a GLB. Run with claude_shared/gltf_venv."""
import sys, numpy as np
from pygltflib import GLTF2
g=GLTF2().load(sys.argv[1]); N=g.nodes; blob=g.binary_blob()
def acc(i):
    a=g.accessors[i]; b=g.bufferViews[a.bufferView]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a.type]; d={5126:'f4',5123:'u2',5121:'u1',5125:'u4'}[a.componentType]
    return np.ndarray((a.count,c),d,blob,(b.byteOffset or 0)+(a.byteOffset or 0),(b.byteStride or c*np.dtype(d).itemsize,np.dtype(d).itemsize))
par={c:i for i,n in enumerate(N) for c in n.children or []}
for s in g.skins:
    ib=acc(s.inverseBindMatrices).reshape(-1,4,4).transpose(0,2,1); p=np.linalg.inv(ib)[:,:3,3]
    for k,j in enumerate(s.joints): print(N[j].name,'<',N[par[j]].name if j in par else None,(p[k][0].round(3),-p[k][2].round(3),p[k][1].round(3)))
for a in g.animations: print(a.name, len(a.channels), round(float(max(acc(x.input)[-1][0] for x in a.samplers)),3))
for m in g.meshes: print(m.name,[ (g.accessors[p.indices].count//3 if p.indices is not None else 0, g.accessors[p.attributes.POSITION].min, g.accessors[p.attributes.POSITION].max) for p in m.primitives])
