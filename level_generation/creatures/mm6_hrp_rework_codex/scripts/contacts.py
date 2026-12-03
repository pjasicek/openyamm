from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1];sys.path[:0]=[str(P.parent/'claude_shared/floor'),str(P.parent/'claude_shared')]
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles
m=Model(Glb(P/'export/mm6_hrp.glb'));parts=m.primitives
names=np.array([m.glb.json['nodes'][i]['name'] for i in m.joints]);labels=np.concatenate([names[a['joints'][np.arange(len(a['joints'])),a['weights'].argmax(1)]] for a in parts])
tr=np.concatenate([a['triangles']+sum(len(b['positions']) for b in parts[:i]) for i,a in enumerate(parts)])
rep=json.loads((P/'review/motion/arms.json').read_text())
for clip,lr in rep['clips'].items():
 for s,r in lr.items():
    for part in ('hand','forearm'):
        if r[part+'_in_body_cm']<1:continue
        f=r[part+'_frame48'];t=f/48;w=m.world(m.sample(clip,t));pts=np.concatenate([x for x,t in m.skinned_positions(w)])
        bodyf=~np.char.startswith(labels,s+'Arm')&~np.char.startswith(labels,s+'Hand')&~np.char.startswith(labels,s+'Finger')&~np.char.startswith(labels,s+'Shoulder')&~np.char.startswith(labels,s+'ForeArm');faces=tr[bodyf[tr].all(1)];surf=pts[faces]
        mask=np.char.startswith(labels,s+'ForeArm') if part=='forearm' else np.char.startswith(labels,s+'Finger')|np.char.startswith(labels,s+'Hand');v=pts[mask]
        ids=cKDTree(surf.mean(1)).query(v,k=40)[1];tgt=surf[ids];a,b,c=tgt.reshape(-1,3,3).transpose(1,0,2);cp,bc=closest_on_triangles(np.repeat(v,40,axis=0),a,b,c);delta=v[:,None]-cp.reshape(len(v),40,3);dist=np.linalg.norm(delta,axis=2);near=dist.argmin(1);ri=np.arange(len(v));tgt=surf[ids[ri,near]];nx=np.cross(tgt[:,1]-tgt[:,0],tgt[:,2]-tgt[:,0]);nx/=np.maximum(np.linalg.norm(nx,axis=1,keepdims=True),1e-12);side=(delta[ri,near]*nx).sum(1);dep=np.where((side<0)&(dist[ri,near]<.06),-side,0);worst=dep.argmax()
        print(clip,s,part,f,np.round(v[worst],2),labels[faces[ids[worst,near[worst]]]],'normal',np.round(nx[worst],2),'depth',round(dep.max(),3))
