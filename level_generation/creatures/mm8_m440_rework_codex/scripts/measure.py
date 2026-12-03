"""Measure the body, real club and planted bare soles at uniform phase on all three versions."""
from fit import P,C,B,REPO,OUT,BODY,SRC,Model,Glb,R
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.spatial import cKDTree
import yaml
sys.path[:0]=[str(C/'claude_shared'),str(C/'claude_shared/postprocess')]
import gait_audit,stride_audit,floor_audit,motion_audit
from detached_parts_audit import closest_on_triangles

G=P/'review/metrics'
def save(name,data):
    (G/name).write_text(json.dumps(data,indent=2,default=lambda x:x.tolist())+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def angles(a,b):
    return np.degrees(np.arccos(np.clip(np.sum(a*b,axis=-1)/(np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1)),-1,1)))

def contact_patches(model,skin,sock):
    p=model.primitives[0];f=p['triangles'];weights=p['weights']
    names=np.array([model.glb.json['nodes'][j]['name'] for j in model.joints])
    bary=np.array([[1.,0,0],[0,1.,0],[0,0,1.],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3])
    shaft=Model(Glb(B/'mm8_m440_club.glb')).primitives[0]
    tri=shaft['positions'][shaft['triangles']]; ctr=tri.mean(axis=1)
    near=np.linalg.norm(ctr,axis=1)<.23
    tri=tri[near];tree=cKDTree(tri.mean(1))
    def distances(points):
        _,j=tree.query(points,k=16)
        pts=np.repeat(points,16,axis=0)
        ta,tb,tc=tri[j.reshape(-1)].transpose(1,0,2)
        q,_=closest_on_triangles(pts,ta,tb,tc)
        return np.linalg.norm(q-pts,axis=1).reshape(len(points),16).min(1)
    points=(skin-sock[:3,3])@sock[:3,:3]
    patches={}
    for name in ['Hand',*[f'Finger{i}' for i in range(5)]]:
        namesel=np.char.startswith(names,'B_R_'+name)
        member=(weights*namesel[p['joints']]).sum(1)
        faces=np.flatnonzero(member[f].max(axis=1)>.38)
        eligible=np.argwhere(member[f[faces]]@bary.T>.38)
        face=faces[eligible[:,0]];bw=bary[eligible[:,1]]
        xyz=np.einsum('nk,nkj->nj',bw,points[f[face]])
        # Skin samples selected from the palm and each digit, all compared to actual haft triangles.
        best=np.argsort(distances(xyz))[:24]
        patches[name]=(f[face[best]],bw[best])
    return patches,distances

def compare(path,side):
    m=Model(Glb(path)); raw=side=='donor'
    ix={n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
    n=lambda core:ix['Bip01 '+core.replace('_',' ') if raw else 'B_'+core]
    sock=ix['Yclub' if raw else 'Club'];p=m.primitives[0];rest=m.world({})
    if raw:
        pts=m.primitives[-1]['positions'];prop=(pts-rest[sock,:3,3])@rest[sock,:3,:3]
        roles={'Standing':'stand','Walking':'walk','Running':'run','Attack':'Hattack1','Hit':'wince1','Fidget':'fidget1','Death':'die1'}
    else:
        prop=Model(Glb(B/'mm8_m440_club.glb')).primitives[0]['positions'];roles={c:c for c in m.clips}
    tip=prop[np.linalg.norm(prop,axis=1).argmax()]
    axis=tip/np.linalg.norm(tip);along=prop@axis
    head=prop[along>=np.quantile(along,.85)].mean(0)
    # Sole patch fixed in the undeformed mesh. Forward/backward slide is evaluated with stage displacement.
    names=np.array([m.glb.json['nodes'][j]['name'] for j in m.joints])
    head_weight=(p['weights']*(p['joints']==m.joints.index(n('Head')))).sum(1)>.55
    cap=head_weight & (p['positions'][:,1]>=np.quantile(p['positions'][head_weight,1],.75))
    soles={}
    for sidekey in 'LR':
        foot_ids=[m.joints.index(n(sidekey+'_'+seg)) for seg in ('Foot','Toe0')]
        foot=(p['weights']*np.isin(p['joints'],foot_ids)).sum(1)>.3
        y=p['positions'][:,1];low=y[foot].min()
        soles[sidekey]=np.flatnonzero(foot&(y<=low+(.025 if raw else .009)))
    wd=m.world(m.sample(roles['Standing'],0)); xyz=m.skinned_positions(wd)[0][0]
    if not raw:patch,distance=contact_patches(m,xyz,wd[sock])
    if not raw:
        rows=yaml.safe_load(((P/'integration' if side=='candidate' else B)/'mm8_actors.yml').read_text())
        anim=rows[0]['animation']
        strides={k:anim[v] for k,v in [('Walking','stride_length'),('Jog','run_stride_length'),('Sprint','sprint_stride_length')]}
    result={}
    for role,clip in roles.items():
        dur=m.clip_times(clip)[-1];ts=np.linspace(0,dur,max(3,round(dur*60)+1))
        soles_low=[];centres=[];pelvis=[];skull=[];knees=[];heads=[];cap_y=[];arm=[];grips=[];dirs=[];shaft_low=[]
        for t in ts:
            w=m.world(m.sample(clip,float(t)));sk=m.skinned_positions(w)[0][0]
            cap_y.append(np.median(sk[cap,1]))
            soles_low.append([sk[ids,1].min() for ids in soles.values()])
            centres.append([sk[ids].mean(0) for ids in soles.values()])
            pelvis.append(w[n('Pelvis'),:3,3]);skull.append(w[n('Head'),:3,3])
            shaft=prop@w[sock,:3,:3].T+w[sock,:3,3]
            heads.append(w[sock,:3,:3]@head+w[sock,:3,3]);dirs.append(w[sock,:3,:3]@axis);shaft_low.append(shaft[:,1].min())
            knees.append([180-angles(w[n(s+'_Thigh'),:3,3]-w[n(s+'_Calf'),:3,3],w[n(s+'_Foot'),:3,3]-w[n(s+'_Calf'),:3,3]) for s in 'LR'])
            arm.append(w[n('R_Hand'),:3,3])
            if not raw:
                loc=(sk-w[sock,:3,3])@w[sock,:3,:3]
                sample=np.concatenate([np.einsum('nk,nkj->nj',bw,loc[ids]) for ids,bw in patch.values()])
                grips.append(distance(sample).reshape(6,-1).min(1))
        soles_low=np.array(soles_low);centres=np.array(centres);heads=np.array(heads);pelvis=np.array(pelvis);skull=np.array(skull)
        dt=ts[1]-ts[0];floor=soles_low.min() if raw else 0
        # The ABC bind origin is at the pelvis. Translate the floor once per clip for comparisons.
        row={'seconds':dur,'head_vertical_span_m':np.ptp(skull[:,1]),'skinned_head_vertical_span_m':np.ptp(cap_y),'pelvis_xyz_span_m':np.ptp(pelvis,axis=0),'knee_min_deg':np.min(knees,axis=0),'knee_max_deg':np.max(knees,axis=0),
             'sole_lowest_m':soles_low.min()-floor,'lowest_club_m':np.min(shaft_low)-floor,'shaft_length_m':np.ptp(along)}
        if not raw:row['max_gap_mm_palm_thumb_index_middle_ring_pinky']=np.max(grips,axis=0)*1000
        if role in ('Walking','Running','Jog','Sprint','Standing'):
            xyz=np.column_stack([skull,pelvis,np.array(arm),centres.reshape(len(ts),6)])
            v=np.diff(xyz,axis=0)/dt
            row.update(seam_displacement_mm=np.max(abs(xyz[0]-xyz[-1]))*1000,
                       seam_delta_velocity=np.linalg.norm(v[-1]-v[0]),middle_delta_velocity_p95=np.quantile(np.linalg.norm(np.diff(v,axis=0),axis=1),.95))
            stride_in=strides.get(role) if not raw else None
            if stride_in is None and role!='Standing':stride_in=stride_audit.measure(m,clip)[0]
            if raw and not stride_in and role!='Standing':stride_in=stride_audit.measure_feet(m,clip)
            if stride_in:
                row['stride_m']=stride_in
                mask=soles_low[:-1]-floor<=.010;row['either_sole_contact_pct']=100*mask.any(1).mean()
                positions=np.tile(centres[:-1],(2,1,1));positions[:,:,2]+=np.arange(len(positions))[:,None]*stride_in/(len(ts)-1)
                mask=np.tile(mask,(2,1))
                spans=[]
                for j in range(2):
                    for a in np.flatnonzero(mask[:,j]&~np.roll(mask[:,j],1)):
                        if a>=len(ts)-1:continue
                        b=a+1
                        while b<len(mask) and mask[b,j]:b+=1
                        if b-a>1:
                            extent=np.ptp(positions[a:b,j][:,[0,2]],axis=0)
                            spans.append(dict(foot='LR'[j],start=a/(len(ts)-1),end=(b-1)/(len(ts)-1),lateral_mm=1000*extent[0],forward_mm=1000*extent[1]))
                row['stance_drift']=spans
        if role=='Attack':
            impact=.333 if raw else .955
            vel=np.gradient(heads,ts,axis=0);speed=np.linalg.norm(vel,axis=1)
            direction=np.array(dirs); forward=(direction[:,2]>=.5)&(vel[:,1]<0)&(vel[:,2]>0)
            idx=int(np.argmax(np.where(forward,speed,0))) if forward.any() else None
            save(side+'-strike-track.json',dict(t=ts,head_xyz=heads-np.array([0,floor,0]),head_speed=speed,
                hip_height=pelvis[:,1]-floor,impact_s=impact,axis=direction))
            row.update(impact=impact,target_peak_s=ts[idx] if idx is not None else None,contact_delta_s=ts[idx]-impact if idx is not None else None,
                       speed_at_impact_m_s=np.interp(impact,ts,speed),max_speed_m_s=speed.max(),
                       direction_at_impact=direction[np.abs(ts-impact).argmin()],height_at_impact_m=np.interp(impact,ts,heads[:,1])-floor,
                       velocity_at_impact_m_s=vel[np.abs(ts-impact).argmin()],club_head_y_span_m=np.ptp(heads[:,1]))
        result[role]=row
    return result

if __name__=='__main__':
    for label,path in [('before',BODY),('donor',SRC),('candidate',OUT)]:
        save(label+'-physical.json',dict(sha256=sha(path),clips=compare(path,label)))
        print(label,flush=True)
    for side,path,base in [('before',BODY,B),('candidate',OUT,P/'integration')]:
        rows=yaml.safe_load((base/'mm8_actors.yml').read_text())
        for row in rows:row['model']=str(path)
        for ruleset in ('standard','maw'):save(f'{side}-{ruleset}.json',gait_audit.audit('mm8','Ogre Warrior*',rows,ruleset))
        save(side+'-stride.json',stride_audit.audit('mm8','Ogre Warrior*',.10,rows))
        save(side+'-floor.json',floor_audit.audit('mm8','Ogre Warrior*',2.5,.01,rows))
