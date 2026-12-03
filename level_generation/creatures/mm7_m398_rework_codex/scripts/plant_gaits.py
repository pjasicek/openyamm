"""Refit the two bound gait clips on the accepted round-one export, keeping its stride and torso motion."""
from pathlib import Path
import hashlib,json,shutil,yaml
import numpy as np
from scipy.spatial.transform import Rotation as R
from review_mesh import P,EXPORT,Glb,Model,pack
from review_motion import unit,continuous
from boots import boot_data,swing

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def fit(g,m,clip,stride):
    duration=m.clip_times(clip)[-1];times=np.linspace(0,duration,round(duration*144)+1);phase=times/duration
    locals_=[m.sample(clip,t) for t in times];w=np.array([m.world(local) for local in locals_]);rest=m.world({})
    pelvis=next(i for i in m.joints if g.json['nodes'][i]['name']=='Bip01 Pelvis')
    legs=boot_data(m);rotations={};goals={};shift=np.zeros(len(times))
    for side,(u,l,f,toe,level,height) in legs.items():
        # A half-cycle flat plant, with a small double-support interval. Swing returns the foot with matched velocities.
        q=(phase-(.12 if side=='L' else .62))%1;duty=.52;air=np.clip((q-duty)/(1-duty),0,1)
        blend=air**3*(10+air*(-15+6*air));arch=np.sin(np.pi*air)**2
        hip,knee,ankle=(w[:,j,:3,3] for j in (u,l,f))
        target=np.tile(np.median(ankle,axis=0),(len(times),1))
        target[:,2]=np.median(w[:,pelvis,2,3])+.035-stride*(q-duty/2)+stride*blend
        angle=-.13*arch
        rf=R.from_rotvec(angle[:,None]*[1,0,0]).as_matrix()@level
        # The ankle offset includes rest-space boot pitch. Use the actual skinned boot's lowest vertices.
        p=m.primitives[0];joints=[m.joints.index(j) for j in (f,toe)]
        ids=(np.isin(p['joints'],joints)*p['weights']).sum(1)>.55
        local=(p['positions'][ids]-rest[f,:3,3])@rest[f,:3,:3]
        floor=np.min(np.einsum('tij,vj->tvi',rf,local)[:,:,1],axis=1)
        target[:,1]=.0038-floor+(.155 if clip=='Jog' else .195)*arch
        a=np.linalg.norm(knee-hip,axis=1);b=np.linalg.norm(ankle-knee,axis=1)
        radial=np.linalg.norm((target-hip)[:,[0,2]],axis=1)
        reach=np.sqrt(np.maximum(.001,(a+b-.008)**2-radial**2))
        shift=np.minimum(shift,target[:,1]+reach-hip[:,1])
        goals[side]=target,rf
    # Lower both hips together just enough for the longest reach. Smooth the envelope without exceeding reach.
    from scipy.ndimage import minimum_filter1d,gaussian_filter1d
    shift=np.r_[shift[:-1],shift[0]]
    low=gaussian_filter1d(minimum_filter1d(shift[:-1],size=7,mode='wrap'),1.2,mode='wrap')
    shift=np.minimum(shift,np.r_[low,low[0]])
    for side,(u,l,f,toe,_,_) in legs.items():
        target,rf=goals[side]
        for j in (u,l,f):rotations[j]=[]
        for k,world in enumerate(w):
            hip,knee,ankle=(world[j,:3,3].copy() for j in (u,l,f));upper=knee-hip;lower=ankle-knee
            hip[1]+=shift[k];ray=unit(target[k]-hip);d=np.linalg.norm(target[k]-hip)
            a,b=np.linalg.norm(upper),np.linalg.norm(lower)
            assert abs(a-b)<d<a+b
            along=(a*a+d*d-b*b)/(2*d);pole=unit(upper-ray*(upper@ray))
            solved=ray*along+pole*np.sqrt(max(0,a*a-along*along))
            ru=swing(upper,solved)@world[u,:3,:3];rl=swing(lower,ray*d-solved)@world[l,:3,:3]
            for j,parent,desired in [(u,world[m.parent[u],:3,:3],ru),(l,ru,rl),(f,rl,rf[k])]:
                rotations[j].append(R.from_matrix(parent.T@desired).as_quat())
    a=g.json['animations'][m.clips[clip]];ti=g.append_accessor(times,'SCALAR')
    def key(j,path,values,kind):
        target=dict(node=j,path=path)
        a['channels']=[c for c in a['channels'] if c['target']!=target]
        a['channels'].append(dict(sampler=len(a['samplers']),target=target))
        a['samplers'].append(dict(input=ti,output=g.append_accessor(values,kind),interpolation='LINEAR'))
    for j,quats in rotations.items():key(j,'rotation',continuous(np.array(quats)),'VEC4')
    delta=np.einsum('tji,tj->ti',w[:,m.parent[pelvis],:3,:3],np.column_stack([shift*0,shift,shift*0]))
    key(pelvis,'translation',np.array([x[pelvis][0] for x in locals_])+delta,'VEC3')
    # MM7 heels carry about 20% calf weight. Lock the two skinned contact patches, including that contribution.
    from sole_trajectory import sole_probes
    corrected=Model(g); probes=sole_probes(corrected);mesh=corrected.primitives[0]
    bind_points=corrected.skinned_positions(rest)[0][0]
    solved={j:[] for _,_,foot,toe,_,_ in legs.values() for j in (foot,toe)}
    for k,t in enumerate(times):
        local=corrected.sample(clip,t);world=corrected.world(local);posed=corrected.skinned_positions(world)[0][0]
        for side,(_,l,f,toe,_,_) in legs.items():
            target,rf=goals[side];marker=[probes[side+'_'+n] for n in ('heel','forefoot')]
            offset=[(bind_points[ix].mean(0)-rest[f,:3,3])@rest[f,:3,:3] for ix in marker]
            residual=target[k]+np.asarray(offset)@rf[k].T-np.array([posed[ix].mean(0) for ix in marker])
            weights=mesh['weights'];idx=mesh['joints'];affected=[m.joints.index(j) for j in (f,toe)]
            response=np.array([[(weights[ix]*np.isin(idx[ix],js)).sum(1).mean() for js in (affected,affected[1:])] for ix in marker])
            residual[:,1]=0.  # Retain the natural heel rise and the convex boot sole.
            df,dt=np.linalg.solve(response,residual)
            for j,parent,delta_j in [(f,l,df),(toe,f,dt)]:
                solved[j].append(local.get(j,corrected.rest[j])[0]+world[parent,:3,:3].T@delta_j)
    for j,values in solved.items():key(j,'translation',np.asarray(values),'VEC3')
    # Set the floor from the actual skinned LOD0 sole. The shared gate checks each coarse colour/shadow sole.
    grounded=Model(g);root_keys=[]
    for t in times:
        pose=grounded.sample(clip,t);w2=grounded.world(pose)
        surfaces=grounded.skinned_positions(w2)
        floor=surfaces[0][0][:,1].min()
        root_keys.append(pose[pelvis][0]+w2[m.parent[pelvis],:3,:3].T@[0,.0015-floor,0])
    key(pelvis,'translation',np.array(root_keys),'VEC3')
    print(clip,'stride',stride,'maximum pelvis lowering m',round(-shift.min(),4),flush=True)

def main():
    before=P/'work/before_review2'; hashes={name:h for h,name in (r.split() for r in (before/'hashes.txt').read_text().splitlines())}
    for name,h in hashes.items():assert sha(before/name)==h
    rows=before/'actors_entries.yml'
    for name in hashes:
        if name=='mm7_m398.glb':continue
        output=(P if name==rows.name else EXPORT)/name
        if not output.exists():shutil.copyfile(before/name,output)
        assert sha(output)==hashes[name]
    g=Glb(before/'mm7_m398.glb');m=Model(g);settings=yaml.safe_load(rows.read_text())[0]['animation']
    for clip,field in [('Jog','run_stride_length'),('Sprint','sprint_stride_length')]:fit(g,m,clip,settings[field])
    pack(g,EXPORT/'mm7_m398.glb')
    path=P/'review/metrics/review1-exports.json';data=json.loads((before/'evidence/metrics'/path.name).read_text());body=data['mm7_m398.glb']
    body.update(source=str((before/'mm7_m398.glb').relative_to(P.parents[2])),source_sha256=hashes['mm7_m398.glb'],export_sha256=sha(EXPORT/'mm7_m398.glb'))
    for name in data:assert data[name]['export_sha256']==sha(EXPORT/name)
    path.write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
