"""Refit the loaded h16 foot to the moving floor and choreograph the free left claw and dropped blade."""
from common import *
from merge_head_material import compact
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
work=ROOT/'work/correction1'
g=Glb(work/'gripped.glb');rig=gg.Glb(work/'gripped.glb');mesh=gg.load_meshes(rig)[0]
ids=rig.names
out={}
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def set_track(anim,node,path,t,values):
    a=next(a for a in g.json['animations'] if a['name']==anim)
    target=dict(node=node,path=path)
    ch=next((x for x in a['channels'] if x['target']==target),None)
    if path=='rotation':
        values=R.from_matrix(values).as_quat()
        values[1:]*=np.cumprod(np.where((values[1:]*values[:-1]).sum(1)<0,-1.,1.))[:,None]
    s=dict(input=g.append_accessor(t,'SCALAR'),output=g.append_accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR')
    if ch is None:
        a['channels'].append(dict(target=target,sampler=len(a['samplers'])));a['samplers'].append(s)
    else:
        a['samplers'][ch['sampler']]=s
def align(a,b):
    a,b=unit(a),unit(b);v=np.cross(a,b)
    return R.from_rotvec(unit(v)*np.arctan2(np.linalg.norm(v,axis=1),(a*b).sum(1))[:,None]).as_matrix()
def turn(side,name,W,offset,t):
    h,k,f=[ids[f'B_{side}_{b}'] for b in ('Thigh','Calf','Foot')]
    hip,knee,ankle=[W[:,i,:3,3] for i in (h,k,f)]
    d=ankle+offset-hip;length=np.linalg.norm(d,axis=1);u=unit(d)
    top=knee-hip;bot=ankle-knee
    along=(length**2+(top*top).sum(1)-(bot*bot).sum(1))/(2*length)
    bend=unit(top-(top*u).sum(1)[:,None]*u)
    k1=hip+along[:,None]*u+bend*np.sqrt(np.maximum(0,(top*top).sum(1)-along**2))[:,None]
    D1=align(top,k1-hip);D2=align(bot,ankle+offset-k1)
    I=np.broadcast_to(np.eye(3),D1.shape)
    for idx,par,selfrot in [(h,I,D1),(k,D1,D2),(f,D2,I)]:
        pw=par@W[:,rig.parents[idx],:3,:3]
        set_track(name,idx,'rotation',t,np.linalg.solve(pw,selfrot@W[:,idx,:3,:3]))
    return float(np.max(np.maximum(0,length-np.linalg.norm(top,axis=1)-np.linalg.norm(bot,axis=1)))*1000)
for name,a,start,end in rig.clips():
    if name not in ('Jog','Sprint','Death','Dead'):continue
    key=np.unique(np.concatenate([rig.accessor(s['input']).ravel() for s in a['samplers']]))
    if name in ('Jog','Sprint'):
        stride={'Jog':2.6519,'Sprint':4.4893}[name];n=960
        t=np.linspace(start,end,n+1);zpose=rig.pose(a,t)
        W=np.linalg.inv(gg.C)@zpose
        # Freeze the same surface vertices over a continuous loaded interval, including the loop boundary.
        for side in 'LR':
            sel=(mesh.weight([f'B_{side}_Foot',f'B_{side}_Toe*'])>.5)&(mesh.rest[:,2]<.12)
            vi=np.unique(mesh.vertices[sel].round(6),axis=0,return_index=True)[1]
            ix=np.flatnonzero(sel)[vi];tracks=np.stack([mesh.posed(p)[ix] for p in zpose])
            heights=tracks[:,:,2];threshold=max(.003,heights.min()+.003)
            z=mesh.vertices[ix,2];heel=z<np.quantile(z,.25);toe=z>np.quantile(z,.75)
            loaded=heights[:-1]<threshold;active=loaded.any(1)
            offset=np.full((n,2),np.nan);world=tracks[:,:,[0,1]].copy()
            # Z-up forward is -Y after the basis conversion.
            world[:,:,1]-=stride*(t/end)[:,None]
            diff=np.diff(world,axis=0)
            for s in np.flatnonzero(active & ~np.roll(active,1)):
                run=(s+np.arange(n))%n
                run=run[:np.flatnonzero(~active[run])[0]]
                acc=[np.zeros(2)]
                for i,j in zip(run[:-1],run[1:]):
                    both=loaded[i]&loaded[j]
                    priority=next((grp for grp in [both&heel,both&toe,both] if grp.any()),None)
                    v=np.median(diff[i,priority],axis=0) if priority is not None else np.zeros(2)
                    acc.append(acc[-1]-v)
                acc=np.array(acc);offset[run]=acc-(acc.max(0)+acc.min(0))/2
            # Pose recovers smoothly through each unloaded interval. The pad is outside contact.
            ok=np.isfinite(offset[:,0]);assert ok.any() and not ok.all()
            air=~ok
            for s in np.flatnonzero(air&~np.roll(air,1)):
                r=(s+np.arange(n))%n;r=r[:np.flatnonzero(~air[r])[0]]
                u=np.arange(1,len(r)+1)/(len(r)+1)
                offset[r]=(1-smooth(u[:,None]))*offset[(s-1)%n]+smooth(u[:,None])*offset[(r[-1]+1)%n]
            offset=np.r_[offset,offset[:1]]
            ot=np.unique(np.r_[key,np.linspace(start,end,int(np.ceil(end*240))+1)].astype('f'))
            off=np.stack([np.interp(ot,t,offset[:,i]) for i in range(2)],axis=1)
            off=np.column_stack((off[:,0],np.zeros(len(ot)),-off[:,1]))
            wp=np.linalg.inv(gg.C)@rig.pose(a,ot)
            err=turn(side,name,wp,off,ot)
            out[name+side]=dict(max_offset_mm=np.linalg.norm(off,axis=1).max()*1000,unreachable_mm=err,loaded_fraction=ok.mean())
    else:
        t=np.unique(np.r_[key,np.linspace(.098,.175,42) if name=='Death' else []].astype('f'))
        W=np.linalg.inv(gg.C)@rig.pose(a,t)
        def local(i):return np.linalg.solve(W[:,rig.parents[i]],W[:,i])
        i=ids['Socket_Sword'];loc=local(i);settle=smooth((t-.805)/.13) if name=='Death' else np.ones(len(t))
        shift=np.column_stack((0*t,-.0078*settle,0*t))
        set_track(name,i,'translation',t,loc[:,:3,3]+np.linalg.solve(W[:,rig.parents[i],:3,:3],shift[:,:,None])[:,:,0])
        if name=='Death':
            h=ids['B_L_Hand'];sock=W[:,i];hand=np.linalg.solve(sock,W[:,h]);ref=np.argmin(abs(t-.10))
            native=R.from_matrix(hand[:,:3,:3]);held=native[ref]
            # Delay the sweeping rotation until the wrapped claws have slid past the shaft.
            mix=1-(1-smooth((t-.10)/.014))*(t>.100001)
            newrel=(held*R.from_rotvec((held.inv()*native).as_rotvec()*mix[:,None])).as_matrix()
            set_track(name,h,'rotation',t,np.linalg.solve(W[:,rig.parents[h],:3,:3],sock[:,:3,:3]@newrel))
            # Retract the palm toward its own radial side as it leaves the hilt; return to the native free-hand arc.
            radial=unit(np.array([hand[ref,0,3],0,hand[ref,2,3]]))
            amount=.008*smooth((t-.10)/.009)*(1-smooth((t-.111)/.012))
            displacement=sock[:,:3,:3]@(amount[:,None]*radial)[:,:,None]
            set_track(name,h,'translation',t,local(h)[:,:3,3]+np.linalg.solve(W[:,rig.parents[h],:3,:3],displacement)[:,:,0])
            for nm,idx in ids.items():
                if not nm.startswith('B_L_Finger'):continue
                rot=R.from_matrix(local(idx)[:,:3,:3]);relaxed=rot[np.argmin(abs(t-.27))]
                amt=.55*smooth((t-.10)/.015)*(1-smooth((t-.115)/.026))
                set_track(name,idx,'rotation',t,(rot*R.from_rotvec((rot.inv()*relaxed).as_rotvec()*amt[:,None])).as_matrix())
g.json,g.bin=compact(g.json,g.bin);g.write(work/'motion.glb');save(work/'motion-fit.json',out)
