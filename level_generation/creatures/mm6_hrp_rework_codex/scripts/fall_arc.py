"""Fit one continuous arm arc over the wing fold, scoring complete frames and exact blended-skin positions."""
from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared/floor'),str(P.parent/'claude_shared')]
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles
from glb import Glb as Edit
src=P/'export/mm6_hrp.glb';m=Model(Glb(src));g=Edit(src);names=[n['name'] for n in g.doc['nodes']];jn=np.array([names[j] for j in m.joints]);side='L' if '--late-left' in sys.argv else 'R';j=names.index(side+'Arm');parent=m.parent[j];desc=set()
for node in m.order:
    if node==j or m.parent[node] in desc:desc.add(node)
weighted=np.isin(m.joints,list(desc))
labels=[];tri=[];off=0
for prim in m.primitives:
    tri.extend(prim['triangles']+off);off+=len(prim['positions'])
    labels.extend(jn[prim['joints'][np.arange(len(prim['positions'])),prim['weights'].argmax(1)]])
labels=np.array(labels);tri=np.array(tri);arm=np.char.startswith(labels,side+'ForeArm')|np.char.startswith(labels,side+'Hand')|np.char.startswith(labels,side+'Finger')
own=arm|np.char.startswith(labels,side+'Arm')|np.char.startswith(labels,side+'Shoulder')
faces=tri[~own[tri].any(1)]
ids=np.flatnonzero(arm);positions=np.concatenate([p['positions'] for p in m.primitives]);_,k=np.unique(positions[ids].round(5),axis=0,return_index=True);ids=ids[k]
anim=g.doc['animations'][m.clips['Death']];sam=next(anim['samplers'][c['sampler']] for c in anim['channels'] if c['target']==dict(node=j,path='rotation'));ts=g.accessor(sam['input']).ravel()
def smooth(v):
    x=np.clip(v,0,1);return x*x*(3-2*x)
def envelope(t):
    if side=='L':return smooth((t-1.44)/.115)*smooth((1.844-t)/.11)
    return smooth((t-1.026)/.182)*smooth((1.69-t)/.185)
data=[]
for i in (range(69,91) if side=='L' else range(49,83)):
    t=i/48;w=m.world(m.sample('Death',t));world=m.skinned_positions(w);xyz=np.concatenate([v for v,tr in world]);pivot=w[j,:3,3];par=w[parent,:3,:3]
    partial=[]
    for prim in m.primitives:
        js=prim['joints'];ws=prim['weights']*weighted[js]
        mm=np.einsum('nk,nkij->nij',ws,(w[m.joints]@m.inverse_binds)[js])
        tr=np.einsum('nij,nj->ni',mm,np.c_[prim['positions'],np.ones(len(js))])[:,:3]
        partial.extend(tr-ws.sum(1)[:,None]*pivot)
    local=np.array(partial)[ids]@par;verts=xyz[ids]
    ff=xyz[faces];cen=ff.mean(1);n=np.cross(ff[:,1]-ff[:,0],ff[:,2]-ff[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    tree=cKDTree(cen);cloud=cKDTree(np.concatenate([ff[:,0],ff[:,1],ff[:,2],cen,*[(ff[:,k]+ff[:,(k+1)%3])/2 for k in range(3)]]))
    data.append((envelope(t),local,verts,par,ff,n,tree,cloud))
def error(row,q):
    f,local,v,par,ff,n,tree,cloud=row
    pp=v+(R.from_rotvec(q*f).apply(local)-local)@par.T
    pp=pp[np.isfinite(cloud.query(pp,distance_upper_bound=.098)[0])]
    if not len(pp):return 0.
    near=tree.query(pp,k=40)[1];ss=ff[near].reshape(-1,3,3);cp,_=closest_on_triangles(np.repeat(pp,40,axis=0),*ss.transpose(1,0,2))
    dev=pp[:,None]-cp.reshape(len(pp),40,3);ds=np.linalg.norm(dev,axis=2);k=ds.argmin(1);rr=np.arange(len(pp));d=ds[rr,k]
    depth=-np.einsum('ij,ij->i',dev[rr,k],n[near[rr,k]])
    return max(0.,float(np.max(depth*np.clip((.070-d)/.008,0,1))))
def test(q,best):
    score=0.;total=0.
    for i in order:
        e=error(data[i],q);score=max(score,e);total+=e
        if score>best:return score
    return score+total/len(data)*.18+np.linalg.norm(q)*.0004
zero=np.zeros(3);order=np.argsort([-error(row,zero) for row in data]);best=(test(zero,1),zero)
start=best[0]
# Low-discrepancy directions also cover the oblique axes between donor shoulder planes.
n=46;k=np.arange(n)+.5;z=1-2*k/n;phi=k*2.39996323
axes=np.r_[np.eye(3),-np.eye(3),np.c_[np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z]]
for deg in ((3,6,9,13,18,24,33,45,58) if side=='L' else (8,16,24,34,46,60,75)):
    for axis in axes:
        q=axis*np.radians(deg);cost=test(q,best[0])
        if cost<best[0]:best=cost,q
    if best[0]<.0035:break
if best[0]<start*.9:
    q=(R.from_rotvec(envelope(ts)[:,None]*best[1])*R.from_quat(g.accessor(sam['output']))).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    g.set_accessor(sam['output'],q);g.save(src)
print(json.dumps(dict(before_cm=start*100,after_cm=best[0]*100,correction_deg=np.degrees(best[1]).tolist())),flush=True)
