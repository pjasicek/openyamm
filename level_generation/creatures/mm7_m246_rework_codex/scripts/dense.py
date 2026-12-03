"""Measure actual sole vertices, fixed-time velocity and jerk, floor, and socket travel through keys and seam."""
from common import *
from scipy.sparse import csr_matrix
from functools import lru_cache
import yaml
sys.path.insert(0,str(SHARED/'postprocess'))
import gait_audit, floor_audit, stride_audit
def skin_matrix(mesh):
    co=np.c_[mesh.vertices,np.ones(len(mesh.vertices))]
    k=mesh.joints[:,:,None]*4+np.arange(4);v=mesh.weights[:,:,None]*co[:,None,:]
    return csr_matrix((v.ravel(),(np.repeat(np.arange(len(co)),k.shape[1]*4),k.ravel())),shape=(len(co),len(mesh.skin_nodes)*4))
def animate(mesh,w,matrix):
    palette=w[:,mesh.skin_nodes]@mesh.bind
    v=matrix@palette[:,:,:3,:].transpose(1,3,0,2).reshape(-1,len(w)*3)
    return v.reshape(-1,len(w),3).transpose(1,0,2)
def contact(pts,t,stride):
    dur=t[-1];ph=np.r_[t[:-1]/dur,t/dur+1]
    pts=np.concatenate([pts[:-1],pts]);xz=pts[:,:,[0,2]].copy();xz[:,:,1]+=stride*ph[:,None]
    loaded=pts[:,:,1]<=.01;initial=xz[0].copy();begin=np.zeros(len(initial),int);worst={'slip_mm':0.}
    for i in range(1,len(xz)):
        keep=loaded[i]&loaded[i-1];initial[~keep]=xz[i,~keep];begin[~keep]=i
        slide=np.linalg.norm(xz[i]-initial,axis=1);slide[~keep]=0;j=slide.argmax()
        if slide[j]*1000>worst['slip_mm']:
            worst=dict(slip_mm=slide[j]*1000,start_phase=ph[begin[j]]%1,end_phase=ph[i]%1,loaded_s=(ph[i]-ph[begin[j]])*dur,local_vertex=int(j))
    flags=loaded[:len(t)].any(1)
    return dict(contact_fraction=float(np.diff(t)@((flags[:-1].astype(float)+flags[1:])*.5)/dur),**worst)
def run(side):
    path=BODY if side=='before' else EXPORT;dest=ROOT/'review'/side
    rows=yaml.safe_load((ROOT/'integration/mm7-actors.yml').read_text())
    rows=[r|dict(model=str(path)) for r in rows]
    for name in ('standing_sprite_scales','flying_descriptors'):setattr(floor_audit,name,lru_cache(None)(getattr(floor_audit,name)))
    rates={}
    for rule in ('standard','maw'):
        results=gait_audit.audit('mm7',None,rows,rule);save(dest/f'gait-{rule}.json',results)
        for tier,row in enumerate(results):
            for e in row['rows']:rates.setdefault(e['clip'],{})[f'{rule}/{tier+1}/{e["state"]}']=e['rate']
    save(dest/'stride.json',stride_audit.audit('mm7',None,.12,rows))
    save(dest/'floor.json',floor_audit.audit('mm7',None,2.5,.01,rows))
    rig=gg.Glb(path);m=Model(Glb(path));meshes=gg.load_meshes(rig);weapons=gg.load_meshes(gg.Glb(SWORD))
    strides={'Walking':1.748,'Jog':2.3131,'Sprint':3.7404,'Running':stride_audit.measure_feet(m,'Running')}
    result={}
    for c,anim,start,end in rig.clips():
        t=np.unique(np.r_[m.clip_times(c),np.linspace(start,end,481)])
        w=world_at(rig,c,t);entry={'length_s':end,'phases':len(t),'lods':[]};result[c]=entry
        for lod,mesh in enumerate(meshes):
            co=mesh.vertices;x,y,z=co.T
            feet={s:mesh.weight([f'B_{s}_Foot',f'B_{s}_Toe*'])>.5 for s in 'LR'}
            crown=(mesh.weight(['B_Head'])>.9)&(y>1.47)&(z>-.075)
            mesh.find_components();plume=mesh.components==mesh.components[y.argmax()]
            marks={'crown':crown,'plume':plume,'back_tip':plume&(y<y[plume].min()+.055)}
            matrix=skin_matrix(mesh);fl=[];land={k:[] for k in marks};tracks={s:[] for s in feet}
            for first in range(0,len(t),40):
                v=animate(mesh,w[first:first+40],matrix)
                fl.extend(v[:,:,1].min(1))
                if lod<4:
                    for k,mask in marks.items():land[k].extend(v[:,mask].mean(1) if mask.any() else np.full((len(v),3),np.nan))
                    if c in strides:
                        for s,mask in feet.items():tracks[s].append(v[:,mask])
            row={'body_floor_mm':1000*np.array([min(fl),max(fl)]),'floor_min_phase':t[np.argmin(fl)]/end}
            sw=weapons[lod%4];socket=w[:,rig.names['Sword']];sp=socket[:,None,:3,3]+np.einsum('tij,vj->tvi',socket[:,:3,:3],sw.vertices)
            row['prop_floor_mm']=1000*sp[:,:,1].min()
            if lod==0:
                for k,n in [('pelvis','B_Pelvis'),('chest','B_Spine2'),('head','B_Head'),('wrist','B_R_Hand')]:land[k]=w[:,rig.names[n],:3,3]
                row['landmarks']={}
                for n,path_xyz in land.items():
                    a=np.asarray(path_xyz);rec={'range_mm':np.ptp(a,axis=0)*1000,'playback':{}};row['landmarks'][n]=rec
                    for rate in sorted(set(rates.get(c,{'raw':1.}).values())):
                        ts=np.linspace(0,end,481)[:,None]+rate/48*np.arange(-1,3)
                        ts=ts%end if c in strides or c=='Standing' else np.clip(ts,0,end)
                        sample=np.stack([np.interp(ts,t,col) for col in a.T],axis=-1)
                        rec['playback'][str(rate)]=dict(speed_m_s=np.linalg.norm(np.diff(sample,axis=1)*48,axis=2).max(),jerk_m_s3=np.linalg.norm(np.diff(sample,axis=1,n=3)*48**3,axis=2).max())
            if c in strides and lod<4:
                row['stride_m']=strides[c];row['feet']={}
                for s in feet:
                    v=np.concatenate(tracks[s]);zz=z[feet[s]];base=y[feet[s]]<y[feet[s]].min()+.065
                    masks={'sole':base,'heel':base&(zz<=np.quantile(zz[base],.3)),'toe':base&(zz>=np.quantile(zz[base],.7))}
                    row['feet'][s]={n:contact(v[:,sel],t,strides[c]) for n,sel in masks.items()}
                    row['feet'][s]['floor_range_mm']=1000*np.array([v[:,:,1].min(),v[:,:,1].min(1).max()])
            entry['lods'].append(row)
        save(dest/'dense.json',{'sha256':sha(path),'clips':result})
        print(c,len(t),flush=True)
if __name__=='__main__':run(sys.argv[1])
