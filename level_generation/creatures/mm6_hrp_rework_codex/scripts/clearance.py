"""Find a continuous shoulder correction against actual posed feathers, legs and trunk."""
from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
m=Model(Glb(P/'export/mm6_hrp.glb'));g=m.glb.json;names=[n['name'] for n in g['nodes']]
jn=np.array([names[j] for j in m.joints]);tri=[];labels=[];off=0
for prim in m.primitives:
    tri.extend(prim['triangles']+off);off+=len(prim['positions'])
    labels.extend(jn[prim['joints'][np.arange(len(prim['positions'])),prim['weights'].argmax(1)]])
labels=np.array(labels);tri=np.array(tri);bind=m.world({})
lookup={}
for role in ('Attack','Cast','Hit','Fidget','Death','Running'):
    end=max(m.clip_times(role));ts=np.linspace(0,end,round(end*48)+1)
    w=[m.world(m.sample(role,t)) for t in ts]
    verts=[np.concatenate([x for x,tr in m.skinned_positions(x)]) for x in w]
    result={}
    for s,sign in [('L',1),('R',-1)]:
        arm=names.index(s+'Arm');par=m.parent[arm]
        rotations=np.array([[a,b*sign,c*sign] for a in range(-65,76,14) for b in (-32,0,32) for c in range(-24,53,13)]+[[0,0,0]])
        zero=len(rotations)-1
        matrices=R.from_rotvec(np.radians(rotations)@bind[par,:3,:3]).as_matrix()
        amp=(rotations**2).sum(1)/1400
        speed=((rotations[:,None]-rotations[None,:])**2).sum(2)*.007
        seg=np.char.startswith(labels,s+'ForeArm')|np.char.startswith(labels,s+'Finger')|np.char.startswith(labels,s+'Hand')
        own=seg|np.char.startswith(labels,s+'Arm')|np.char.startswith(labels,s+'Shoulder')
        faces=tri[~own[tri].any(1)]
        _,f=np.unique(verts[0][seg].round(5),axis=0,return_index=True)
        chosen=np.flatnonzero(seg)[f]
        # Include every extremity while discarding duplicate wedges in each small spatial cell.
        _,sample=np.unique(np.floor(verts[0][chosen]/.014),axis=0,return_index=True)
        chosen=chosen[sample]
        path=[];prev=None
        for i,(time,world,xyz) in enumerate(zip(ts,w,verts)):
            surf=xyz[faces];n=np.cross(surf[:,1]-surf[:,0],surf[:,2]-surf[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
            cen=surf.mean(1);cloud=np.concatenate([cen,*[(surf[:,k]+cen)/2 for k in range(3)],*[(surf[:,k]+surf[:,(k+1)%3])/2 for k in range(3)]])
            tree=cKDTree(cloud);o=world[arm,:3,3];r=world[par,:3,:3]
            v=((xyz[chosen]-o)@r)@matrices.transpose(0,2,1)@r.T+o
            d,j=tree.query(v.reshape(-1,3),distance_upper_bound=.11);valid=np.isfinite(d);dist=np.zeros(len(d));ii=j[valid]%len(surf)
            depth=np.einsum('ij,ij->i',v.reshape(-1,3)[valid]-cen[ii],n[ii])
            # Stay outside a generous clearance around the back of an open feather, to allow for fast surface motion.
            dist[valid]=np.maximum(0,(.029-d[valid])/.029)+np.maximum(0,-depth+.004)/.025*np.clip((.102-d[valid])/.024,0,1)
            wing=np.char.find(labels[faces[:,0]],'Wing')>=0
            dist[valid]+=wing[ii]*np.maximum(0,(.084-d[valid])/.021)
            dist=dist.reshape(len(rotations),-1)
            cost=dist.max(1)**2*80+np.mean(dist**2,axis=1)*75+amp
            if (i==0 or i==len(ts)-1) or (role=='Cast' and 1.03<time<1.17) or (role=='Death' and time>end*.91):
                cost+=np.where(np.arange(len(cost))==zero,0,3000)
            if role=='Running':cost+=amp*4
            if prev is None:prev=cost;continue
            move=prev[:,None]+speed;back=move.argmin(0);path.append(back);prev=cost+move[back,np.arange(len(back))]
        k=prev.argmin();chosenpath=[k]
        for back in reversed(path):k=back[k];chosenpath.append(k)
        fixed=rotations[chosenpath[::-1]].astype(float)
        # One low-pass pass rounds off sampled transitions without displacing either endpoint.
        fixed[1:-1]=(.2*fixed[:-2]+.6*fixed[1:-1]+.2*fixed[2:])
        if role=='Running':fixed[-1]=fixed[0]
        result[s]=dict(time=ts.tolist(),rotation=fixed.tolist())
    lookup[role]=result
(P/'work/shoulder_corrections.json').write_text(json.dumps(lookup))
