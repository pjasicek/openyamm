"""Dense paired skinning at engine interpolation, with separate loaded heel/toe, landmark and socket measurements."""
from common import *
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
import yaml
sys.path[:0]=[str(SHARED/'gates'),str(SHARED/'postprocess')]
import run_gates as gates, gait_audit, floor_audit, stride_audit
from functools import lru_cache

glbs=[Glb(BODY),Glb(EXPORT)]
models=[Model(g) for g in glbs]
rigs=[gates.Glb(f) for f in (BODY,EXPORT)]
rows=yaml.safe_load((ROOT/'integration/mm8-actors.yml').read_text())
for helper in ('standing_sprite_scales','flying_descriptors'):
    setattr(floor_audit,helper,lru_cache(None)(getattr(floor_audit,helper)))
def geom(g,lod):
    prim=g.json['meshes'][lod]['primitives'][0];a=prim['attributes']
    v=g.accessor(a['POSITION']);js=g.accessor(a['JOINTS_0']).astype(int);ws=g.accessor(a['WEIGHTS_0'])
    ws/=ws.sum(1)[:,None]
    h=np.column_stack((v,np.ones(len(v))));k=js[:,:,None]*4+np.arange(4)
    data=(ws[:,:,None]*h[:,None,:]).ravel()
    skin=g.json['skins'][0]['joints'];dom=np.array([g.json['nodes'][i]['name'] for i in skin])[js[np.arange(len(v)),ws.argmax(1)]]
    mat=csr_matrix((data,(np.repeat(np.arange(len(v)),16),k.ravel())),shape=(len(v),len(skin)*4))
    return v,dom,mat
def deform(mat,w,m):
    pal=w[:,m.joints]@m.inverse_binds
    cols=pal[:,:,:3,:].transpose(1,3,0,2).reshape(-1,len(w)*3)
    return (mat@cols).reshape(mat.shape[0],len(w),3).transpose(1,0,2).astype('f')
def excursion(points):
    return np.ptp(points,axis=0)*1000
def drift(points,phase,stride,cutoff):
    # One physical vertex must stay loaded throughout. A foot changing contact vertex is rolling, not sliding.
    pts=np.concatenate([points[:-1],points]);ph=np.r_[phase[:-1],phase+1]
    xz=pts[:,:,[0,2]].copy();xz[:,:,1]+=ph[:,None]*stride
    loaded=pts[:,:,1]<cutoff;start=xz[0].copy();worst=0.
    for i in range(1,len(xz)):
        keep=loaded[i]&loaded[i-1];start[~keep]=xz[i,~keep]
        if keep.any():worst=max(worst,np.linalg.norm(xz[i,keep]-start[keep],axis=1).max())
    return float(worst*1000)
gaits={}
for rule in ('standard','maw'):
    for idx,path in enumerate((BODY,EXPORT)):
        dest=ROOT/'review'/('before','after')[idx]
        actors=[r|dict(model=str(path)) for r in rows]
        result=gait_audit.audit('mm8',None,actors,rule);save(dest/f'gait-{rule}.json',result)
        if idx==0:
            for tier,item in enumerate(result):
                for event in item['rows']:
                    gaits.setdefault(event['clip'],{})[f'{rule}/{tier+4}/{event["state"]}']=event['rate']
        if rule=='standard':
            save(dest/'floor.json',floor_audit.audit('mm8',None,2.5,.01,actors))
            save(dest/'stride.json',stride_audit.audit('mm8',None,.12,actors))
vg=Glb(SWORD)
sword=[vg.accessor(mesh['primitives'][0]['attributes']['POSITION']) for mesh in vg.json['meshes']]
out={}
for clip in models[0].clips:
    keys=[m.clip_times(clip) for m in models];duration=keys[0][-1]
    assert keys[1][-1]==duration
    t=np.unique(np.r_[np.linspace(0,duration,481),*keys,[.718] if clip.startswith('Attack') else []])
    # Include every key midpoint to detect errors between any two neighboring keys.
    t=np.unique(np.r_[t,(t[:-1]+t[1:])*.5]);phase=t/duration
    worlds=[np.linalg.inv(gates.C)@r.pose(next(a for a in r.doc['animations'] if a['name']==clip),t) for r in rigs]
    so=[w[:,r.names['Socket_Sword']] for w,r in zip(worlds,rigs)]
    entry=out[clip]=dict(duration=duration,samples=len(t),source_keys=len(keys[0]),candidate_keys=len(keys[1]),
                         socket_matrix_max=float(np.max(abs(so[0]-so[1]))),lods=[])
    entry['joint_pivot_delta_mm']={n:float(1000*np.linalg.norm(worlds[0][:,rigs[0].names[n],:3,3]-worlds[1][:,rigs[1].names[n],:3,3],axis=1).max())
        for n in ('B_Pelvis','B_Spine','B_Neck','B_Head','B_L_Hand','B_R_Hand','B_L_Foot','B_R_Foot','B_L_Toe0','B_R_Toe0','Tail6')}
    if clip.startswith('Attack'):
        tip=sword[0][np.argmax(sword[0][:,1])]
        for j,s in enumerate(so):
            pos=s[:,:3,3]+s[:,:3,:3]@tip;te=np.linspace(0,duration,1201)
            q=np.stack([np.interp(te,t,col) for col in pos.T],axis=1);sp=np.linalg.norm(np.gradient(q,te,axis=0),axis=1)
            ii=np.where(t==.718)[0][0]
            entry[('before','after')[j]+'_strike']=dict(event_s=.718,fraction=.718/duration,tip=pos[ii],
                tip_speed_at_event_m_s=np.interp(.718,te,sp),fastest_tip_s=te[sp.argmax()],max_speed_m_s=sp.max())
    for lod in range(4):
        geo=[geom(g,lod) for g in glbs];v,dom,_=geo[0]
        # Multiple UV copies share the reduction's skin weights at the same physical position.
        corners=[]
        for g in glbs:
            primitive=g.json['meshes'][lod]['primitives'][0]
            corners.append(g.accessor(primitive['indices']).ravel().astype(int))
        nearest=np.zeros(len(geo[1][0]),int);nearest[corners[1]]=corners[0]
        cand_ix=np.zeros(len(v),int);cand_ix[corners[0]]=corners[1]
        assert len(corners[0])==len(corners[1])
        x,y,z=v.T
        masks={'crest':(y>1.86),'snout':(z>.114)&(y>1.62),'neck':(y>1.56)&(y<1.60)&(abs(x)<.08),
               'chest':(y>1.39)&(y<1.46)&(abs(x)<.12),'pelvis':(y>1.05)&(y<1.13)&(abs(x)<.095)&(z<0),
               'shoulder_L':((dom=='B_L_Clavicle')&(y>1.37))|((dom=='B_L_UpperArm')&(y>1.34)),'shoulder_R':((dom=='B_R_Clavicle')&(y>1.37))|((dom=='B_R_UpperArm')&(y>1.34)),
               'tail_tip':dom=='Tail6'}
        feet={s:(np.char.startswith(dom,'B_'+s+'_Foot')|np.char.startswith(dom,'B_'+s+'_Toe'))&(y<.12) for s in 'LR'}
        for s,sel in feet.items():
            masks[s+'heel']=sel&(z<np.quantile(z[sel],.25));masks[s+'toe']=sel&(z>np.quantile(z[sel],.75))
        idx_unique=np.unique(v.round(6),axis=0,return_index=True)[1]
        masks={k:idx_unique[mask[idx_unique]] for k,mask in masks.items() if mask.any()}
        vals=[{},{}];foot_tracks=[{s:[] for s in feet} for _ in range(2)]
        floor=np.ones((2,2))*1e5;corpsegap=[];sdelta=0.;landmark_delta={name:0. for name in masks};knee_guard=np.ones(2)*1e5
        for sl in np.array_split(np.arange(len(t)),max(1,len(t)//24)):
            pair=[deform(g[2],w[sl],m) for g,w,m in zip(geo,worlds,models)]
            sdelta=max(sdelta,np.abs(pair[0][:,nearest]-pair[1]).max())
            delta=np.linalg.norm(pair[0]-pair[1][:,cand_ix],axis=2)
            for name,ids in masks.items():landmark_delta[name]=max(landmark_delta[name],float(delta[:,ids].max()*1000))
            for j,(verts,s) in enumerate(zip(pair,so)):
                if j:verts=verts[:,cand_ix]
                prop=s[sl,None,:3,3]+np.einsum('tij,vj->tvi',s[sl,:3,:3],sword[lod])
                floor[j]=np.minimum(floor[j],[verts[:,:,1].min(),prop[:,:,1].min()])
                guard=sword[lod][(np.abs(sword[lod][:,0])>.065)&(sword[lod][:,1]<.3)]
                guard=s[sl,None,:3,3]+np.einsum('tij,vj->tvi',s[sl,:3,:3],guard)
                knees=(y>.52)&(y<.68)&np.array(['Calf' in n or 'Thigh' in n for n in dom])
                if knees.any():
                    for pp,kk in zip(guard,verts[:,knees]):knee_guard[j]=min(knee_guard[j],cKDTree(kk).query(pp)[0].min())
                for name,ids in masks.items():vals[j].setdefault(name,[]).append(verts[:,ids].mean(1))
                if clip in gaits:
                    for side,sel in feet.items():foot_tracks[j][side].append(verts[:,sel])
        row=dict(mesh_pose_max_delta_mm=float(sdelta*1000),landmark_delta_mm=landmark_delta,body_sword_floor_mm=floor*1000,guard_knee_vertex_gap_mm=knee_guard*1000)
        if lod==0 or clip in gaits:
            for j,label in enumerate(['before','after']):
                series={k:np.concatenate(vv) for k,vv in vals[j].items()}
                landmarks={}
                for k,values in series.items():
                    metrics=dict(xyz_excursion_mm=excursion(values),endpoint_mm=np.linalg.norm(values[0]-values[-1])*1000)
                    rates=gaits.get(clip,{'authored':1.})
                    speed={}
                    for key,r in rates.items():
                        # Uniform playback grid includes the loop wrap; one-shots clamp at their endpoints.
                        dt=r/48;tc=np.linspace(0,duration,481);tt=tc[:,None]+dt*np.arange(-1,3)
                        tt=tt%duration if clip in gaits or clip=='Standing' else np.clip(tt,0,duration)
                        a=np.stack([np.interp(tt,t,col) for col in values.T],axis=-1)
                        jerk=np.linalg.norm(np.diff(a,n=3,axis=1),axis=2).ravel()*48**3
                        speed[key]=dict(peak_jerk_at_s=tc[jerk.argmax()],max_step_mm=np.linalg.norm(a[:,2]-a[:,1],axis=1).max()*1000,
                                        jerk48_m_s3=np.linalg.norm(np.diff(a,n=3,axis=1),axis=2).max()*48**3)
                    metrics['playback']=speed;landmarks[k]=metrics
                row[label]=dict(landmarks=landmarks)
                if clip in gaits:
                    stride={'Walking':1.45,'Jog':2.6519,'Sprint':4.4893}[clip]
                    for s in feet:
                        pts=np.concatenate(foot_tracks[j][s]);rest=z[feet[s]];heel=rest<np.quantile(rest,.25);toe=rest>np.quantile(rest,.75)
                        h=pts[:,:,1].min(1);ground=max(.003,float(h.min())+.003)
                        row[label][s]=dict(absolute_floor_mm=h.min()*1000,recovery_mm=h.max()*1000,
                            heel_contact_fraction=np.mean(pts[:,heel,1].min(1)<ground),
                            toe_only_fraction=np.mean((pts[:,toe,1].min(1)<ground)&(pts[:,heel,1].min(1)>=ground)),
                            heel_loaded_drift_mm=drift(pts[:,heel],phase,stride,ground),
                            toe_loaded_drift_mm=drift(pts[:,toe],phase,stride,ground))
        entry['lods'].append(row)
    save(ROOT/'review/dense.json',out);print(clip,len(t),flush=True)
