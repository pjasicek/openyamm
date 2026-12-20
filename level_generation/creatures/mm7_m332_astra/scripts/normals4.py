"""Smooth the split LOD0 normals left inside collapsed sleeves and eyelids."""
from pathlib import Path
import numpy as np,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from build_lods import read_glb,write_glb,source_faces,floats
w=P/'work/s4'
doc,buf=read_glb(w/'reduced.glb')
buf=bytearray(buf)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
for l in (1,2,3):
    for j,p in enumerate(doc['meshes'][l]['primitives']):
        v=floats(doc,buf,p['attributes']['POSITION'])
        t=source_faces(doc,buf,p)
        key,ids=np.unique(v,axis=0,return_inverse=True)
        ids=ids.ravel()
        tn=unit(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]))
        smooth=np.zeros_like(key)
        for k in range(3):
            a,b,c=np.roll(t,-k,axis=1).T
            angle=np.arccos((unit(v[b]-v[a])*unit(v[c]-v[a])).sum(1).clip(-1,1))
            np.add.at(smooth,ids[a],tn*angle[:,None])
        ac=doc['accessors'][p['attributes']['NORMAL']]
        offset=doc['bufferViews'][ac['bufferView']].get('byteOffset',0)+ac.get('byteOffset',0)
        n=np.frombuffer(buf,dtype='<f4',count=len(v)*3,offset=offset).reshape(-1,3)
        x,y,z=v.T
        if not j:
            joints=((abs(x)>.145)&(y>.915))|((y>.133)&(y<1.014))
            n[joints]=unit(smooth[ids[joints]])
        else:
            eye=(z>.078)&(abs(x)<.052)&(y>1.606)&(y<1.654)
            lip=(z>.095)&(abs(x)<.033)&(y>1.542)&(y<1.577)
            rounded=unit(np.stack([x/.094,(y-1.602)/.18,np.ones_like(z)],1))
            n[eye|lip]=rounded[eye|lip]
        assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.0002)
write_glb(w/'shaded.glb',doc,bytes(buf))
