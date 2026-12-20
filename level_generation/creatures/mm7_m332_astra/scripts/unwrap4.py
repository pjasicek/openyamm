"""Use the house packer with extra density on the near face."""
import sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from unwrap_lods import unwrap,read_glb,floats,source_faces
w=P/'work/s4'
(w/'bake').mkdir(exist_ok=True)
doc,binary=read_glb(w/'reduced.glb')
for l,sizes in enumerate(((768,512),(512,320),(256,224)),1):
    if len(sys.argv)>1 and l!=int(sys.argv[1]):continue
    arrays={}
    for i,(p,n) in enumerate(zip(doc['meshes'][l]['primitives'],sizes,strict=True)):
        xyz=floats(doc,binary,p['attributes']['POSITION']).copy()
        t=source_faces(doc,binary,p)
        if i:
            # Stretch the front half of the head only in the packer's working space.
            importance=np.clip((xyz[:,2]-.035)/.062,0,1)
            amount=.8 if l==1 else 1.15
            xyz[:,0]*=1+amount*importance
            xyz[:,1]+=amount*importance*(xyz[:,1]-1.615)
        arrays[f'p{i}_size']=n
        arrays[f'p{i}_uv']=unwrap(xyz,t,n)
        assert np.isfinite(arrays[f'p{i}_uv']).all()
    np.savez(w/f'bake/lod{l}.npz',**arrays)
