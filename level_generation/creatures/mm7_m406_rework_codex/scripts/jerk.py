"""Measure arm distortion and joint motion against the same fitted donor frames, mapped onto MM7 time at 48 Hz."""
from common import *
import json
from glb_pose import quaternion_matrix
m=Model(Glb(EXPORT)); ref=Model(Glb(ROOT/'work/clips.glb')); ns=names(m.glb); nr=names(ref.glb)
out={}; p=m.primitives[0]; P=p['positions']; tri=p['triangles']
arm=np.array([any(v in m.glb.json['nodes'][m.joints[j]]['name'] for v in ('UpperArm','Forearm','Clavicle')) for j in p['joints'][np.arange(len(P)),p['weights'].argmax(1)]])
sel=tri[arm[tri].sum(1)>=2]
edges=np.unique(np.sort(sel[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0); a,b=edges.T
L=np.linalg.norm(P[a]-P[b],axis=1); good=L>1e-5; a,b,L=a[good],b[good],L[good]
for clip in m.clips:
    duration=max(m.clip_times(clip)); src=max(ref.clip_times(clip)); t=np.arange(0,duration+1e-6,1/48)
    rt=np.interp(t,[0,.58,duration],[0,.15,src]) if clip=='Attack' else t*src/duration
    ws=np.array([m.world(m.sample(clip,v)) for v in t]); wr=np.array([ref.world(ref.sample(clip,v)) for v in rt])
    lengths=[]
    for w in ws:
        points=m.skinned_positions(w)[0][0]; lengths.append(np.linalg.norm(points[a]-points[b],axis=1)/L)
    entry={'arm_p99_max_per_frame':round(float(np.max(np.quantile(lengths,.99,axis=1))),3),'joints':{}}
    for joint in ['Head']+[s+' '+k for s in ('R','L') for k in ('UpperArm','Forearm','Hand','Foot')]:
        measures={}
        for tag,w,i in [('fitted',ws,ns['Bip01 '+joint]),('donor',wr,nr['Bip01 '+joint])]:
            r=Rotation.from_matrix(w[:,i,:3,:3].copy()); step=(r[:-1].inv()*r[1:]).as_rotvec()*180/np.pi
            delta=np.diff(step,axis=0)
            measures[tag]=[round(float(np.linalg.norm(step,axis=1).max()),2),round(float(np.linalg.norm(delta,axis=1).max()),2),int(np.argmax(np.linalg.norm(delta,axis=1)))+1]
        entry['joints'][joint]=measures
    out[clip]=entry
(ROOT/'review/gates/jerk.json').write_text(json.dumps(out,indent=2))
for c,k in out.items():
    print(c,'arm p99',k['arm_p99_max_per_frame'], 'largest rotation step',max((v['fitted'][0],n,v['donor'][0]) for n,v in k['joints'].items()),'largest angular acceleration',max((v['fitted'][1],n,v['donor'][1],v['fitted'][2]) for n,v in k['joints'].items()))
