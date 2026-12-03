"""Revolve the near wooden club's measured rings at LOD2/3, keeping a continuous, closed grip underneath the fingers."""
import sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'mm7_m398_rework_codex/scripts'))
import review_mesh as mesh
name='mm7_m302_club.glb'
g=mesh.Glb(P.parents[2]/'assets_source/worlds/mm7/models'/name)
a,_=mesh.geom(g,g.json['meshes'][0]);v=a['POSITION'];levels=np.unique(v[:,1].round(5));tau=2*np.pi
for level,sectors,rings in [(2,12,[-.063,-.037,.002,.066,.104,.22,.335,.45]),(3,8,[-.063,-.037,.066,.22,.45,.489])]:
    arrays={k:[] for k in a}
    for y in rings:
        ids=np.flatnonzero(abs(v[:,1]-levels[np.argmin(abs(levels-y))])<1e-5)
        ring=v[ids][:,[0,2]];centre=.5*(ring.max(0)+ring.min(0))
        angle=np.arctan2(ring[:,1]-centre[1],ring[:,0]-centre[0])%tau;sort=np.argsort(angle)
        angles,starts=np.unique(angle[sort].round(5),return_index=True);ids=ids[sort[starts]]
        for k,attrs in a.items():
            arrays[k].extend(np.stack([np.interp(np.arange(sectors)*tau/sectors,angles,attrs[ids,c],period=tau) for c in range(attrs.shape[1])],1))
    bottom=len(rings)*sectors;top=bottom+1
    for k,data in arrays.items():data.extend(a[k][[v[:,1].argmin(),v[:,1].argmax()]])
    faces=[]
    for i in range(sectors):
        j=(i+1)%sectors;faces.extend([[bottom,i,j],[top,(len(rings)-1)*sectors+j,(len(rings)-1)*sectors+i]])
        for r in range(len(rings)-1):
            lo=r*sectors;hi=lo+sectors
            faces.extend([[lo+i,hi+i,hi+j],[lo+i,hi+j,lo+j]])
    attrs={k:np.asarray(data) for k,data in arrays.items()}
    attrs['NORMAL']/=np.linalg.norm(attrs['NORMAL'],axis=1)[:,None]
    mesh.put(g,g.json['meshes'][level],attrs,np.asarray(faces))
    print('club',level,len(faces))
mesh.pack(g,P/'export'/name)
