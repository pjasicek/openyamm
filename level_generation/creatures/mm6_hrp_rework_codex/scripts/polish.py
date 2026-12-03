"""Smooth local shoulder arcs at residual measured hand/forearm contacts."""
import json,sys,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared/floor'),str(P.parent/'claude_shared')]
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles
from glb import Glb as Edit
src=P/'export/mm6_hrp.glb';m=Model(Glb(src));g=Edit(src);names=[n['name'] for n in g.doc['nodes']];jn=np.array([names[j] for j in m.joints]);tri=[];labels=[];off=0
for prim in m.primitives:
    tri.extend(prim['triangles']+off);off+=len(prim['positions'])
    labels.extend(jn[prim['joints'][np.arange(len(prim['positions'])),prim['weights'].argmax(1)]])
labels=np.array(labels);tri=np.array(tri);rep=json.loads((P/'review/motion/arms.json').read_text())
def cache(role,t,side,j,selected,faces):
    w=m.world(m.sample(role,t));pts=np.concatenate([v for v,tr in m.skinned_positions(w)])
    ff=pts[faces];n=np.cross(ff[:,1]-ff[:,0],ff[:,2]-ff[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    return pts[selected],w[j,:3,3],w[m.parent[j],:3,:3],ff,n,cKDTree(ff.mean(1))
def score(data,angle):
    v,origin,par,ff,n,tree=data;v=R.from_rotvec(par@angle).apply(v-origin)+origin
    near=tree.query(v,k=40)[1];s=ff[near].reshape(-1,3,3)
    cp,b=closest_on_triangles(np.repeat(v,40,axis=0),*s.transpose(1,0,2))
    dev=v[:,None]-cp.reshape(len(v),40,3);d=np.linalg.norm(dev,axis=2);k=d.argmin(1);ri=np.arange(len(v));dd=d[ri,k]
    inside=-np.einsum('ij,ij->i',dev[ri,k],n[near[ri,k]])
    # Add a safety margin for the poses between adjacent sampled frames.
    return float(np.max(np.maximum(inside,0)*np.clip((.074-dd)/.010,0,1)))
history=[]
for role,lr in rep['clips'].items():
    for side,e in lr.items():
        bad=sorted([(e[x+'_in_body_cm'],e[x+'_frame48']) for x in ('hand','forearm')],reverse=True)
        if bad[0][0]<.65:continue
        j=names.index(side+'Arm');anim=g.doc['animations'][m.clips[role]]
        sampler=next(anim['samplers'][c['sampler']] for c in anim['channels'] if c['target']==dict(node=j,path='rotation'))
        ts=g.accessor(sampler['input']).ravel();keys=R.from_quat(g.accessor(sampler['output']))
        arm=np.char.startswith(labels,side+'ForeArm')|np.char.startswith(labels,side+'Finger')|np.char.startswith(labels,side+'Hand')
        own=arm|np.char.startswith(labels,side+'Arm')|np.char.startswith(labels,side+'Shoulder')
        faces=tri[~own[tri].any(1)]
        ids=np.flatnonzero(arm)
        bind=np.concatenate([p['positions'] for p in m.primitives])
        _,ii=np.unique(bind[ids].round(5),axis=0,return_index=True);ids=ids[ii]
        used=[]
        for depth,frame in bad:
            t=0. if role=='Dead' else frame/48
            if depth<.65 or any(abs(t-q)<.09 for q in used) or (role!='Dead' and (t<.04 or t>ts[-1]-.04)):continue
            if role=='Cast' and abs(t-1.09)<.08:continue
            around=[cache(role,t+dt,side,j,ids,faces) for dt in ((0,) if role=='Dead' else (0,-1/48,1/48))]
            axes=np.r_[np.eye(3),[[.707,.707,0],[.707,-.707,0],[.707,0,.707],[.707,0,-.707],[0,.707,.707],[0,.707,-.707]]]
            best=(max(score(c,np.zeros(3)) for c in around),np.zeros(3));base=best[0]
            for deg in (3,7,13,22,32):
                for axis in axes:
                    for sign in (-1,1):
                        angle=axis*np.radians(deg*sign)
                        value=score(around[0],angle)
                        if value>=best[0]:continue
                        for c in around[1:]:
                            value=max(value,score(c,angle*.95))
                            if value>=best[0]:break
                        penalty=.00004*deg
                        if value+penalty<best[0]:best=value+penalty,angle
                if best[0]<.003:break
            if best[0]>=base*.83:continue
            radius=min(.145,t-.012,ts[-1]-.012-t)
            if role=='Cast':radius=min(radius,abs(t-1.09)-.025)
            envelope=np.ones(len(ts)) if role=='Dead' else np.clip(1-abs(ts-t)/radius,0,1)
            envelope=envelope**2*(3-2*envelope)
            if role=='Dead':
                fall=g.doc['animations'][m.clips['Death']]
                sam=next(fall['samplers'][c['sampler']] for c in fall['channels'] if c['target']==dict(node=j,path='rotation'))
                tt=g.accessor(sam['input']).ravel()
                weight=np.clip((tt/tt[-1]-.76)/.19,0,1);weight=weight**2*(3-2*weight)
                rotations=(R.from_rotvec(weight[:,None]*best[1])*R.from_quat(g.accessor(sam['output']))).as_quat()
                for k in range(1,len(rotations)):
                    if np.dot(rotations[k],rotations[k-1])<0:rotations[k]*=-1
                g.set_accessor(sam['output'],rotations)
            keys=R.from_rotvec(envelope[:,None]*best[1])*keys;used.append(t)
            history.append([role,side,t,round(base*100,2),round(best[0]*100,2),np.degrees(best[1]).round(1).tolist()])
        if used:
            q=keys.as_quat()
            for i in range(1,len(q)):
                if np.dot(q[i-1],q[i])<0:q[i]*=-1
            g.set_accessor(sampler['output'],q)
if history:
    g.save(src)
print(json.dumps(history),flush=True)
