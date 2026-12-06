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
rows=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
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
for label,path,g,m,rig in zip(('before','after'),(BODY,EXPORT),glbs,models,rigs):
    if len(sys.argv)>1 and label not in sys.argv[1:]:continue
    dest=ROOT/'review'/label
    actors=[r|dict(model=str(path)) for r in rows];rates={};results={}
    for rule in ('standard','maw'):
        data=gait_audit.audit('mm7','Devil *',actors,rule);save(dest/f'gait-{rule}.json',data)
        for tier,item in enumerate(data):
            for e in item['rows']:rates.setdefault(e['clip'],{})[f'{rule}/{220+tier}/{e["state"]}']=e['rate']
    for clip in m.clips:
        keys=m.clip_times(clip);d=keys[-1]
        t=np.unique(np.r_[keys,np.linspace(0,d,541),.886 if clip=='Attack' else 0]);t=np.unique(np.r_[t,(t[:-1]+t[1:])*.5]);phase=t/d
        anim=next(a for a in rig.doc['animations'] if a['name']==clip)
        w=np.linalg.inv(gates.C)@rig.pose(anim,t)
        rec=dict(samples=len(t),stored_keys=len(keys),duration=d,lods={});results[clip]=rec
        if clip=='Attack':
            te=np.linspace(0,d,2401)
            for s in 'LR':
                hand=w[:,rig.names[f'B_{s}_Hand']];track=hand[:,:3,3]
                q=np.stack([np.interp(te,t,col) for col in track.T],axis=1);sp=np.linalg.norm(np.gradient(q,te,axis=0),axis=1)
                rec[s]=dict(peak_s=te[sp.argmax()],peak_m_s=sp.max(),at_impact_m_s=np.interp(.886,te,sp),socket_xyz=(hand[:,:3,3]+hand[:,:3,1]*.12)[np.argmin(abs(t-.886))])
        for l in range(8):
            v,dom,mat=geom(g,l);x,y,z=v.T
            feet=[np.isin(dom,[f'B_{s}_Toe0',f'B_{s}_Foot'])&(y<.12) for s in 'LR']
            sole=[np.flatnonzero(mask) for mask in feet];idxs={name:np.flatnonzero(mask) for name,mask in {
                'crown':(y>np.quantile(y,.995)), 'chest':(dom=='B_Spine2')&(abs(x)<.14),'pelvis':dom=='B_Pelvis','tail_tip':dom=='B_Tail7'}.items()}
            absolute=[];land={k:[] for k in idxs};ft=[[],[]]
            regions={'tail_root':np.isin(dom,['B_Tail','B_Tail0','B_Tail1']),'tail_tip':dom=='B_Tail7'}
            for s in 'LR':
                regions[s+'_claw']=np.char.startswith(dom.astype(str),'B_'+s+'_Finger')|(dom=='B_'+s+'_Hand')
                regions[s+'_hock']=dom=='B_'+s+'_Foot'
            floor_regions={n:[] for n,sel in regions.items() if sel.any()}
            for sl in np.array_split(np.arange(len(t)),max(1,len(t)//30)):
                mesh=deform(mat,w[sl],m)
                absolute.extend(mesh[:,:,1].min(1))
                for name,heights in floor_regions.items():heights.extend(mesh[:,regions[name],1].min(1))
                for k,idx in idxs.items():land[k].extend(mesh[:,idx].mean(1))
                for j,idx in enumerate(sole):ft[j].extend(mesh[:,idx])
            out=dict(floor_mm=min(absolute)*1000,floor_at=t[np.argmin(absolute)],foot={},landmarks={})
            out['regional_floor']={name:dict(min_mm=1000*min(hs),time_s=t[np.argmin(hs)],max_mm=1000*max(hs)) for name,hs in floor_regions.items()}
            rec['lods'][l]=out
            floor=[]
            for j,s in enumerate('LR'):
                pts=np.array(ft[j]);idx=sole[j];h=pts[:,:,1].min(1);floor.append(h)
                heel=z[idx]<np.quantile(z[idx],.25);toe=z[idx]>np.quantile(z[idx],.65);pad=~(heel|toe)
                f={k:np.column_stack([pts[:,a,1].min(1),pts[:,a,1].max(1)])[:,0] for k,a in [('heel',heel),('toe',toe),('pad',pad)]}
                out['foot'][s]={k:dict(min_mm=vs.min()*1000,max_mm=vs.max()*1000) for k,vs in f.items()}
                stride={'Walk2':2.1506,'Jog':2.9536,'Walking':1.878,'Running':2.063}.get(clip)
                if stride:out['foot'][s]['slip_mm']={k:drift(pts[:,a],phase,stride,.01) for k,a in [('heel',heel),('toe',toe),('pad',pad)]}
                # Fit transverse roll to actual low-rest pads, independent of digitigrade sagittal pitch.
                bottom=y[idx]<y[idx].min()+.025
                if bottom.sum()>=3:
                    centered=pts[:,bottom]-pts[:,bottom].mean(1,keepdims=True)
                    norm=np.linalg.svd(centered,full_matrices=False)[2][:,-1]
                    roll=np.rad2deg(np.arctan2(abs(norm[:,0]),np.maximum(abs(norm[:,1]),1e-12)))
                    loaded=h<.01
                    out['foot'][s]['loaded_roll_max_deg']=roll[loaded].max() if loaded.any() else None
            support=np.min(floor,axis=0);loaded=support<=.01
            out.update(worst_loaded_mm=support[loaded].max()*1000 if loaded.any() else None,transition_max_mm=support.max()*1000,transition_time=t[support.argmax()],both_lift_pct=(~loaded).mean()*100)
            if l==0:
                for k,vals in land.items():
                    a=np.array(vals);sub={}
                    for rate in sorted(set(rates.get(clip,{}).values())|{1.}):
                        ts=np.linspace(0,d,541);near=ts[:,None]+rate/48*np.arange(-1,2)
                        near=near%d if clip in ('Walking','Walk2','Jog','Running','Standing') else np.clip(near,0,d)
                        points=np.stack([np.interp(near,t,col) for col in a.T],axis=-1)
                        sub[str(rate)]=dict(accel_m_s2=np.linalg.norm(np.diff(points,n=2,axis=1)[:,0],axis=1).max()*48**2,max_step_mm=np.linalg.norm(np.diff(points,axis=1),axis=2).max()*1000)
                    out['landmarks'][k]=dict(excursion_mm=np.ptp(a,axis=0)*1000,seam_mm=np.linalg.norm(a[0]-a[-1])*1000,playback=sub)
                hn=rig.names['B_Head'];forward=np.linalg.solve(m.world({})[hn,:3,:3],[0,0,1]);fw=w[:,hn,:3,:3]@forward
                rec['head_pitch_deg']=[float(q) for q in np.percentile(np.degrees(np.arcsin(np.clip(unit(fw)[:,1],-1,1))),[0,100])]
        save(dest/'dense.json',results)
        print(label,clip,flush=True)
    save(dest/'stride.json',stride_audit.audit('mm7','Devil *',.1,actors))
    save(dest/'floor.json',floor_audit.audit('mm7','Devil *',2.5,.01,actors))
