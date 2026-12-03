"""Smooth the fitted gaze in time, checking actual crest and snout jerk against both installed and fitted meshes."""
from common import *
from scipy.spatial.transform import Slerp
from scipy.ndimage import gaussian_filter1d
from merge_head_material import compact
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
clip='Fidget';src=ROOT/'work/recoil.glb';trial=ROOT/'work/fidget-trial.glb'
def motion(path):
    g=Glb(path);m=Model(g);rig=gg.Glb(path);a=next(v for v in rig.doc['animations'] if v['name']==clip)
    t=np.linspace(0,m.clip_times(clip)[-1],481)
    # Evaluate all four points of each 48 Hz difference by engine interpolation.
    tt=np.clip(t[:,None]+np.arange(-1,3)/48,0,t[-1]);times,inv=np.unique(tt,return_inverse=True)
    w=np.linalg.inv(gg.C)@rig.pose(a,times);pal=w[:,m.joints]@m.inverse_binds
    pr=g.json['meshes'][0]['primitives'][0];at=pr['attributes'];pos=g.accessor(at['POSITION']);js=g.accessor(at['JOINTS_0']).astype(int);ws=g.accessor(at['WEIGHTS_0']);ws/=ws.sum(1)[:,None]
    uniq=np.unique(pos.round(6),axis=0,return_index=True)[1];result={}
    for name,use in [('crest',pos[:,1]>1.86),('snout',(pos[:,2]>.114)&(pos[:,1]>1.62))]:
        ix=uniq[use[uniq]];v=np.c_[pos[ix],np.ones(len(ix))]
        co=np.zeros((len(m.joints),4))
        for jj,ww in zip(js[ix].T,ws[ix].T):np.add.at(co,jj,v*ww[:,None])
        avg=np.einsum('tjik,jk->ti',pal[:,:,:3,:],co)/len(ix);samples=avg[inv.reshape(tt.shape)]
        jerk=np.linalg.norm(np.diff(samples,n=3,axis=1),axis=2).ravel()*48**3
        result[name]=dict(jerk=float(jerk.max()),peak_s=float(t[jerk.argmax()]),xyz_mm=np.ptp(avg,axis=0)*1000)
    return result
before=motion(BODY);base=motion(src);trials={}
for sigma in (.024,.04,.06,.085):
    g=Glb(src);m=Model(g);a=next(v for v in g.json['animations'] if v['name']==clip)
    tt=np.linspace(0,m.clip_times(clip)[-1],169);poses=[m.sample(clip,t) for t in tt];ti=g.append_accessor(tt,'SCALAR')
    for ch in a['channels']:
        i=ch['target']['node']
        if ch['target']['path']!='rotation' or g.json['nodes'][i]['name'] not in ('Neck_A','Neck_B','B_Neck','B_Head'):continue
        qq=R.from_quat([p[i][1] for p in poses]);v=(qq[0].inv()*qq).as_rotvec()
        v=gaussian_filter1d(v,sigma/(tt[1]-tt[0]),axis=0,mode='nearest')
        v-=v[0]*(1-tt[:,None]/tt[-1])+(v[-1]-(qq[0].inv()*qq[-1]).as_rotvec())*(tt[:,None]/tt[-1])
        q=(qq[0]*R.from_rotvec(v)).as_quat()
        a['samplers'][ch['sampler']]=dict(input=ti,output=g.append_accessor(q,'VEC4'),interpolation='LINEAR')
    g.json,g.bin=compact(g.json,g.bin);g.write(trial);val=motion(trial);trials[sigma]=val
    if all(val[k]['jerk']<=min(base[k]['jerk'],before[k]['jerk']) for k in val):break
else:
    sigma=None
ease=None
if sigma is None:
    # Preserve coordinated limbs, guard and tail by easing the clock of the entire one-shot at rest.
    for width in (.10,.14,.18,.22,.26,.30,.36):
        g=Glb(src);m=Model(g);a=next(v for v in g.json['animations'] if v['name']==clip)
        paths={c['sampler']:c['target']['path'] for c in a['channels']}
        end=m.clip_times(clip)[-1]
        for j,s in enumerate(a['samplers']):
            t=g.accessor(s['input']).ravel();old=g.accessor(s['output'])
            tt=np.unique(np.r_[t,np.linspace(0,width,33),end-np.linspace(0,width,33)]).astype('float32');tt=np.unique(tt)
            f=lambda u:u**3*(6+u*(-8+3*u))
            at=np.where(tt<width,width*f(np.clip(tt/width,0,1)),np.where(tt>end-width,end-width*f(np.clip((end-tt)/width,0,1)),tt))
            at=np.clip(at,t[0],t[-1])
            if len(t)==1:v=np.repeat(old,len(tt),axis=0)
            elif paths[j]=='rotation':v=Slerp(t,R.from_quat(old))(at).as_quat()
            else:v=np.stack([np.interp(at,t,col) for col in old.T],axis=1)
            s.update(input=g.append_accessor(tt,'SCALAR'),output=g.append_accessor(v,g.json['accessors'][s['output']]['type']))
        g.json,g.bin=compact(g.json,g.bin);g.write(trial);val=motion(trial);trials['ease_'+str(width)]=val
        if all(val[k]['jerk']<=min(base[k]['jerk'],before[k]['jerk']) for k in val):ease=width;break
import shutil
shutil.copyfile(trial if sigma or ease else src,EXPORT)
save(ROOT/'review/fidget-fit.json',dict(installed=before,initial_fit=base,trial_seconds=trials,selected_sigma=sigma,selected_ease=ease))
