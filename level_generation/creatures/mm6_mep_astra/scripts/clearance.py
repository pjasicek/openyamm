"""S2B vertex-to-triangle distances in millimetres. contact.py checks complete triangle overlaps."""
from pathlib import Path
import json
import numpy as np
from mathutils.bvhtree import BVHTree

P=Path(__file__).resolve().parents[1]
work=P/'work'
surface=np.load(work/'surface.npz')
T,tags=surface['tri'],surface['tags']
before=np.load(work/'s2b_before.npz')
folder=P/'review/s2b'
folder.mkdir(exist_ok=True)
back=T[np.isin(tags,['Collar','Coat','Neckline','Shirt','Neck'])]
cloth=T[np.isin(tags,['Coat','Fold','Edge','Trousers','Sash'])&((T.max(1)<3366)|(T.min(1)>=3666))]
tail=np.array([np.arange(j+10,j+20) for j in (2586,2606)])
def distances(v,faces,ids):
    verts,tri=np.unique(faces,return_inverse=True)
    b=BVHTree.FromPolygons(v[verts].tolist(),tri.reshape(-1,3).tolist(),all_triangles=True)
    return np.array([b.find_nearest(v[k])[3] for k in ids])
def actual(role,kind='actual'):
    return np.load(work/(role+'_'+kind+'.npy'),mmap_mode='r')
def terminal(v):
    d=distances(v,back,tail.ravel()).reshape(2,10)
    return np.percentile(d,[0,50,100],axis=1).T
def landing(v):
    d=distances(v,cloth,np.arange(3466,3666))
    return np.array([group.min() for group in np.split(d,[100,160])])

data={}
for r,i in [('Standing',0),('Fidget',160)]:
    data[r+'_back_min_median_max']=[terminal(before[r+str(i)]),terminal(actual(r)[i])]
death=actual('Death')
dead=actual('Dead')
data['Dead_band_knot_fringe_min']=[landing(before['Dead0']),landing(dead[0])]
data['Death_band_knot_fringe_min']=np.min([landing(v) for v in death],axis=0)
data['Death_to_Dead_max_coordinate']={kind:abs(actual('Death',kind)[-1]-actual('Dead',kind)).max()
                                    for kind in ['actual','wood']}
data['Death_tail_to_floor_min']=death[:,2446:2626,2].min()
data['Death_floor_range']=np.percentile(death[:,:,2].min(1),[0,100])
data['Dead_tail_to_floor_min']=dead[:,2446:2626,2].min()
frames=json.loads((work/'Look40_16.json').read_text())
look=actual('Look40_16','skin')
fall=[i for i,f in enumerate(frames) if f[0] in ('Death','Dead')]
data['aimed_fall_floor_min']=min(look[i,:,2].min() for i in fall)
data['aimed_fall_tail_to_floor_min']=min(look[i,2446:2626,2].min() for i in fall)
hair=np.unique(T[tags=='Beard'])
hair=hair[surface['v'][hair,2]<1473]
front=T[np.isin(tags,['Collar','Coat','Fold','Edge','Shirt','Button','Neckline'])]
front=front[surface['v'][front,2].max(1)>1290]
gap,i=min((distances(look[i],front,hair).min(),i) for i in range(len(look)))
data['beard_min']=gap
data['beard_min_pose']=frames[i]
assert len(frames)==len(look)==8640 and len(fall)==9*(110+61)
assert max(data['Death_to_Dead_max_coordinate'].values())<.01
assert min(data['Death_band_knot_fringe_min'])>0 and max(data['Dead_band_knot_fringe_min'][1])<10
assert max(data['Standing_back_min_median_max'][1][:,1])<16
assert data['aimed_fall_floor_min']>-.25
(folder/'clearance_mm.json').write_text(json.dumps(data,indent=2,default=lambda v:v.tolist()))
print(data)
