from pathlib import Path
import numpy as np,sys
P=Path(__file__).resolve().parents[1]
sys.path.append(str(P.parent/'claude_shared'))
from texture_quality import islands
from glb import Glb
g=Glb(P/'work/reduced.glb')
for l in (2,3):
 for k,pr in enumerate(g.doc['meshes'][l]['primitives']):
    x=g.accessor(pr['attributes']['POSITION'])[g.accessor(pr['indices']).reshape(-1,3)]
    groups=islands(np.zeros_like(x[:,:,:2]),x);a=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)
    n=np.bincount(groups);print(l,k,'unseamed fragments',round(100*a[n[groups]<8].sum()/a.sum(),2),'%',n[n>0])
