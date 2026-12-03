"""Measure foot heights at donor event times and the nearest fingertips to the native beard during Fidget."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
m=Model(Glb(P/'export/mm7_m302.glb'))
p=m.primitives[0];v=p['positions'];tri=p['triangles']
u,inv=np.unique(np.round(v,5),axis=0,return_inverse=True)
edges=coo_matrix((np.ones(tri.size),(inv[tri].ravel(),inv[tri[:,[1,2,0]]].ravel())),shape=(len(u),len(u)))
group=connected_components(edges,directed=False)[1][inv]
names=np.array([m.glb.json['nodes'][m.joints[j]]['name'] for j in p['joints'][np.arange(len(v)),p['weights'].argmax(1)]])
def piece(point): return group==group[np.linalg.norm(v-np.array(point),axis=1).argmin()]
beard=piece([-.01,.67,.23])
cap=piece([-.02,1.19,-.30])
vest=piece([-.01,.75,-.10])
assert np.ptp(v[beard,1])>.4 and v[beard,2].min()>0.0
def pose(clip,t):return m.skinned_positions(m.world(m.sample(clip,t)))[0][0]
foot={s:piece([x,.005,.12]) for s,x in [('L',.15),('R',-.15)]}
steps=json.loads((P/'review/donor_fit.json').read_text())['clips']
out={}
for name in ['Walking','Jog']:
    rows=[]
    for e in steps[name]['events']:
        xyz=pose(name,e['seconds'])
        rows.append(dict(time=e['seconds'],sole_mm={s:round(float(xyz[mask,1].min()*1000),2) for s,mask in foot.items()}))
    out[name]=rows
finger=np.char.startswith(names,'B_L_Finger')
for ph in (.25,.5,.75):
    xyz=pose('Fidget',ph*max(m.clip_times('Fidget')))
    out.setdefault('beard_gap_mm',{})[ph]=round(float(cKDTree(xyz[beard]).query(xyz[finger])[0].min()*1000),2)
dead=pose('Dead',0)
out['corpse_floor_mm']={n:round(float(dead[mask,1].min()*1000),2) for n,mask in [('vest',vest),('cap',cap)]}
(P/'review/contacts.json').write_text(json.dumps(out,indent=2))
print(out)
