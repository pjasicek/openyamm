"""Fit the authored fist to its actual club cross-sections while preserving the wrist and the diagonal carry."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
body=Model(Glb(P/'work/before_rework/mm7_m302.glb'))
club=Model(Glb(P.parents[2]/'assets_source/worlds/mm7/models/mm7_m302_club.glb'))
v,_=club.skinned_positions(club.world({}))[0]
# This turned handle has circular cross-sections, including the small eccentricity of each ring.
levels=np.unique(np.round(v[:,1],5))
levels=levels[(levels>-.07)&(levels<.12)]
rings=[]
for level in levels:
    ring=v[np.abs(v[:,1]-level)<.00001][:,[0,2]]
    centre=(ring.max(0)+ring.min(0))*.5
    radii=np.linalg.norm(ring-centre,axis=1)
    if len(ring)>6:rings.append([level,*centre,radii.mean()])
rings=np.array(rings)
assert len(rings)>9
names={n['name']:i for i,n in enumerate(body.glb.json['nodes'])}
w=body.world(body.sample('Standing',0));rest=body.world({})
local=np.linalg.inv(w[names['Sword']]) @ w
digits=[names[f'B_R_Finger{i}'] for i in range(5)]
digit_names=np.array([body.glb.json['nodes'][i]['name'] for i in body.joints])
p=body.primitives[0];j=p['joints'];wt=p['weights']
groups=np.stack([((digit_names[j]=='B_R_Hand')*wt).sum(1)]+[(np.char.startswith(digit_names[j],f'B_R_Finger{i}')*wt).sum(1) for i in range(5)],axis=1)
tri=p['triangles'][(groups.sum(1)[p['triangles']]>.3).all(1)]
bary=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[.5,0,.5],[0,.5,.5],[1/3]*3])
def samples(values):return np.einsum('bk,tkj->tbj',bary,values[tri]).reshape(-1,values.shape[1])
labels=samples(groups)>.3
positions=np.c_[p['positions'],np.ones(len(j))]
palette=local[body.joints]@body.inverse_binds
parts=np.einsum('vkij,vj->vki',palette[j],positions)*wt[:,:,None]
base=samples(parts.sum(1)[:,:3]); influence=[]
for i,index in enumerate(digits):
    member=np.char.startswith(digit_names[j],f'B_R_Finger{i}')
    subset=(parts*member[:,:,None]).sum(1)
    influence.append(samples(subset[:,:3]-subset[:,3,None]*local[index,:3,3]) @ local[index,:3,:3])
# Remove duplicate surface samples introduced by UV seams and shared triangle corners.
_,keep=np.unique(np.round(base,7),axis=0,return_index=True)
base=base[keep];labels=labels[keep];influence=np.stack(influence)[:,keep]
ip=names['B_R_Hand']
norm=np.cross(rest[digits[1],:3,3]-rest[ip,:3,3],rest[digits[4],:3,3]-rest[ip,:3,3])
norm=local[ip,:3,:3]@rest[ip,:3,:3].T@norm;norm/=np.linalg.norm(norm)
origin=(local[ip,:3,3]+local[digits,:3,3].mean(0))*.5
def contacts(x):
    delta=x[:3]*.001
    r=Rotation.from_rotvec(np.radians(x[3:].reshape(-1,3))).as_matrix()
    xyz=base.copy()
    for i,idx in enumerate(digits):
        xyz+=influence[i]@(r[i+1]-np.eye(3)).T @ local[idx,:3,:3].T
    xyz=(xyz-delta)@r[0]
    cx,cz,rad=[np.interp(xyz[:,1],rings[:,0],rings[:,k]) for k in (1,2,3)]
    depth=(np.hypot(xyz[:,0]-cx,xyz[:,2]-cz)-rad)*1000
    axial=np.maximum((-0.0725-xyz[:,1])*1000,0)
    depth=np.maximum(depth,axial,where=axial>0,out=depth.copy())
    angle=np.degrees(np.arccos(np.clip(norm@(delta-origin)/np.linalg.norm(delta-origin),-1,1)))
    return np.array([depth[labels[:,i]].min() for i in range(6)]),angle
def objective(x):
    minima,angle=contacts(x)
    return np.r_[minima+.55,max(0,angle-58)*1.3, .085*x[:3], .10*x[3:6], .032*x[6:]]
x0=np.zeros(21);bound=np.r_[[14]*3,[9]*3,[24]*15]
fit=least_squares(objective,x0,bounds=(-bound,bound),max_nfev=160,ftol=1e-7)
minima,angle=contacts(fit.x)
assert np.abs(minima).max()<2 and angle<60, (minima,angle)
print('Deepest surface sample by palm/thumb/index/middle/ring/pinky, mm and palm angle:',contacts(x0),contacts(fit.x),flush=True)
print('Fit:',np.round(fit.x,3),flush=True)
params={'socket_mm':fit.x[:3].tolist(),'socket_rotvec_deg':fit.x[3:6].tolist(),'digit_rotvec_deg':fit.x[6:].reshape(-1,3).tolist()}
(P/'work/grip_fit.json').write_text(json.dumps(params,indent=2))
