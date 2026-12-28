"""Broad-phase boxes and exact head to shoulder/chest triangle tests at all four extremes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from mesh import *
from mathutils import Matrix
from mathutils.bvhtree import BVHTree as Tree
head=np.isin(parts,'Skull Nasal Cheek Mouth Band Ears Teeth Eye Orbit'.split()+['Bare bone'])
masks={'arms':np.isin(parts,['L arm','R arm','Thumb','Palm','Stump','Stump splinters']+['Digit'+str(i) for i in range(1,5)]),
       'chest':(parts=='Torso')&np.r_[a['POSITION'][:,1]<1.45,np.zeros(len(parts)-n,bool)],'club':np.arange(len(parts))>=n}
def data(mask):
    return tri[mask[tri].all(1)].tolist()
def tree(v,faces):return Tree.FromPolygons(v.tolist(),faces,all_triangles=True)
other=np.logical_or.reduce(list(masks.values()))
F=tri[other[tri].all(1)]
hf=data(head)
with (D/'corner_overlap.txt').open('w') as log:
    for label in labels:
        if label in ['Death','Dead']:continue
        samples=0;bad=[]
        t,m=frames(label)
        for i in range(len(t)):
            v=pose(label,i)[0]
            chest=tree(v,F.tolist())
            p=point(label,'B_Head',i);neck=point(label,'B_Neck',i)
            for yaw in [45,-45]:
                for pitch in [25,-25]:
                    q=(Matrix.Rotation(np.radians(yaw),3,'Z')@Matrix.Rotation(np.radians(-pitch),3,'X')).to_quaternion()
                    half=q.copy();half.angle*=.5
                    vh=v.copy()
                    vh[head]=(v[head]-p)@np.array(q.to_matrix()).T+neck+np.array(half.to_matrix())@(p-neck)
                    overlaps=tree(vh,hf).overlap(chest)
                    if overlaps:
                        tags=set((parts[hf[k][0]],parts[F[l,0]]) for k,l in overlaps)
                        bad.append((i,yaw,pitch,len(overlaps),sorted(tags)))
                    samples+=1
        print(label,samples,'tests',len(bad),'overlaps',bad,file=log,flush=True)
v=pose('Standing',0)[0]
H=np.ptp(v[:,2])
with (D/'widths.txt').open('w') as log:
    for cut in np.arange(.75,.861,.01):
        x=v[masks['arms']&(abs(v[:,2]-H*cut)<.013)]
        if len(x):print(round(cut,2),np.round(np.ptp(x[:,:2],0)/H,4),file=log)
