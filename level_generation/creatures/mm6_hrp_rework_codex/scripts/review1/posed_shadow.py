"""Area-weighted signed shadow protrusion for each actual colour/shadow pairing and native pose."""
import csv
import sys
from pathlib import Path
import numpy as np
from lod_static import surface_samples,signed_outside
project=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(project/'scripts'),str(project.parent/'claude_shared/floor')]
from glb_pose import Model,Glb as PoseGlb
from glb import Glb
def arrays(g,level):
    pts=[];faces=[];joints=[];weights=[]
    for pr in g.doc['meshes'][level]['primitives']:
        at=pr['attributes'];pos=g.accessor(at['POSITION']);tri=g.accessor(pr['indices']).reshape(-1,3)
        faces.extend(tri+len(pts));pts.extend(pos)
        j=g.accessor(at['JOINTS_0']);w=g.accessor(at['WEIGHTS_0'])
        if 'JOINTS_1' in at:
            j=np.c_[j,g.accessor(at['JOINTS_1'])];w=np.c_[w,g.accessor(at['WEIGHTS_1'])]
        else:j=np.pad(j,((0,0),(0,4)));w=np.pad(w,((0,0),(0,4)))
        joints.extend(j);weights.extend(w)
    return np.array(pts),np.array(faces),np.array(joints),np.array(weights)
def skin(a,mat):
    v,tr,j,w=a
    assert np.abs(w.sum(1)-1).max()<2e-4
    return np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',w,mat[j]),np.c_[v,np.ones(len(v))])[:,:3]

for source in map(Path,sys.argv[1:]):
    model=Model(PoseGlb(source))
    raw=Glb(source)
    parts=[arrays(raw,i) for i in range(8)]
    file=project/'review/review1'/f'{source.stem}-shadow.csv'
    if file.exists():
        with file.open() as stream:existing=list(csv.reader(stream))
    else:existing=[['role','seconds','shadow','colour','samples','outside1_pct','outside2_pct','p99_world','maximum_world']]
    complete={(r[0],int(r[2]),int(r[3])) for r in existing[1:]}
    update=file.with_suffix('.partial.csv')
    with update.open('w') as stream:
        writer=csv.writer(stream)
        writer.writerows(existing)
        for role,t in [('Standing',.35),('Walking',.35),('Attack',1.181),('Cast',1.09),('Dead',0)]:
            palette=model.world(model.sample(role,t))[model.joints]@model.inverse_binds
            xyz=[skin(p,palette) for p in parts]
            for shadow in range(4):
                points=surface_samples(xyz[shadow+4],parts[shadow+4][1],6000,np.random.default_rng(413))
                for colour in range(4):
                    if (role,shadow,colour) in complete:continue
                    delta=signed_outside(points,xyz[colour],parts[colour][1])*100
                    writer.writerow([role,t,shadow,colour,len(delta),100*(delta>1).mean(),100*(delta>2).mean(),np.percentile(delta,99),delta.max()])
    update.replace(file)
