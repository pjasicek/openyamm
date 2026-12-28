"""Do the exported GLB's points match work/final.npz?"""
import numpy as np, pygltflib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
for f in ('export/mm8_m628.glb','work/body.glb','work/tmp/before_seal/mm8_m628.glb'):
    g=pygltflib.GLTF2().load(str(P/f)); m=[x for x in g.meshes if 'LOD' not in x.name or 'LOD0' in x.name][0]; a=g.accessors[m.primitives[0].attributes.POSITION]; b=g.bufferViews[a.bufferView]; v=np.frombuffer(g.binary_blob(),'<f4',a.count*3,(b.byteOffset or 0)+(a.byteOffset or 0)).reshape(-1,3) if not b.byteStride or b.byteStride==12 else None
    q=np.load(P/'work/final.npz',allow_pickle=True)['v']; o=np.load(P/'work/frozen_before_panel/final.npz',allow_pickle=True)['v']
    w=np.c_[v[:,0],-v[:,2],v[:,1]]; s=(np.abs(w-w.mean(0))).max()
    from scipy.spatial import cKDTree
    d,_=cKDTree(w).query(q); e,_=cKDTree(w).query(o); print(f,len(v),'new points missing',int((d>5e-4).sum()),'old points missing',int((e>5e-4).sum()),'of',len(q))
