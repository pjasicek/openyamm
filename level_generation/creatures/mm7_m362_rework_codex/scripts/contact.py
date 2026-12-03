"""Constrain the fitted walk and jog against their skinned boots; keep the neck independent of the shoulders."""
from common import *
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
import json

g=Glb(P/'work/06_clips.glb')
m=Model(g)
names=[n['name'] for n in g.json['nodes']]
idx=names.index
pr=m.primitives[0]
lab=shells(pr)
assert [np.sum(lab==i) for i in [3,33,39,41]]==[210,240,134,1164]
soles=[lab==33,lab==3]
legs=[[idx(f'Bip01 {s} {k}') for k in ('Thigh','Calf','Foot','Toe0')] for s in 'LR']
neck=idx('Bip01 Neck');chest=m.parent[neck];root=idx('Scene Root')
clavs=[idx(f'Bip01 {s} Clavicle') for s in 'LR']
up=np.array([0.,1.,0.])
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def unit(v):
    return v/np.linalg.norm(v)
def align(a,b):
    a,b=unit(a),unit(b)
    return R.from_quat(np.r_[np.cross(a,b),1+np.dot(a,b)]).as_matrix()
def ik(w,chain,v):
    h,k,a,_=chain
    H,K,A=w[[h,k,a],:3,3]
    axis=unit(v)
    l1=np.linalg.norm(K-H);l2=np.linalg.norm(A-K)
    reach=np.clip(np.linalg.norm(v),abs(l1-l2)+1e-6,l1+l2-1e-6)
    along=(l1*l1-l2*l2+reach*reach)/(2*reach)
    # Near full extension the donor knee plane is ill-conditioned. Bias its own plane forward before projecting it.
    native=unit(A-H)
    bend=K-H-native*np.dot(K-H,native)+np.array([0.,0.,.025])
    pole=unit(bend-axis*np.dot(axis,bend))
    knee=axis*along+pole*np.sqrt(max(0,l1*l1-along*along))
    rh=align(K-H,knee)@w[h,:3,:3]
    rk=align(A-K,axis*reach-knee)@w[k,:3,:3]
    return [w[m.parent[h],:3,:3].T@rh,rh.T@rk,rk.T@w[a,:3,:3]]
def put(anim,node,kind,values):
    c=next(c for c in anim['channels'] if c['target']==dict(node=node,path=kind))
    sm=anim['samplers'][c['sampler']]
    a=g.json['accessors'][sm['output']]
    v=g.json['bufferViews'][a['bufferView']]
    off=v['byteOffset']+a.get('byteOffset',0)
    data=np.array(values,dtype='<f4')
    if kind=='rotation':
        for i in range(1,len(data)):
            if np.dot(data[i-1],data[i])<0: data[i]*=-1
    assert a['count']==len(data) and np.isfinite(data).all()
    g.bin[off:off+data.nbytes]=data.tobytes()
    if 'min' in a: a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
def quat(rot): return R.from_matrix(rot).as_quat()
def sole_y(w):
    pts=m.skinned_positions(w)[0][0]
    return np.array([pts[mask,1].min() for mask in soles])
for anim in g.json['animations']:
    clip=anim['name'];ts=np.asarray(m.clip_times(clip));phase=ts/ts[-1]
    poses=[m.sample(clip,t) for t in ts]
    worlds=np.array([m.world(p) for p in poses])
    changes={}
    for j in clavs:
        loc=np.linalg.inv(worlds[:,chest])@worlds[:,j]
        changes[j,'translation']=loc[:,:3,3]
        changes[j,'rotation']=quat(loc[:,:3,:3])
    for s,sign in zip('LR',[1,-1]):
        h=idx('Bip01 '+s+' Hand')
        rq=R.from_quat(m.rest[h][1])
        vec=(rq.inv()*R.from_quat([p[h][1] for p in poses])).as_rotvec()
        ang=np.linalg.norm(vec,axis=1)
        base,room=np.radians([28,17])
        mag=np.minimum(ang,base)+room*np.tanh(np.maximum(ang-base,0)/room)
        changes[h,'rotation']=(rq*R.from_rotvec(vec*(mag/np.maximum(ang,1e-10))[:,None])).as_quat()
        # Abduct at the upper arm in the torso frame; shoulder rolls stay seated.
        arm=idx('Bip01 '+s+' UpperArm')
        abduction=(3 if s=='L' else 1) if clip!='Jog' else (7 if s=='L' else 1)
        delta=R.from_rotvec([0,0,sign*np.radians(abduction)]).as_matrix()
        wr=worlds[:,chest,:3,:3]
        adjusted=wr@delta@np.linalg.inv(wr)@worlds[:,arm,:3,:3]
        changes[arm,'rotation']=quat(np.linalg.inv(worlds[:,m.parent[arm],:3,:3])@adjusted)
    hanger=idx('Belt hanger')
    amount=np.ones(len(ts))*12 if clip in ('Walking','Jog','Hit','Death') else np.zeros(len(ts))
    if clip in ('Hit','Death'):
        amount*=smooth(phase/.20)*smooth((1-phase)/.16)
    changes[hanger,'rotation']=(R.from_quat(m.rest[hanger][1])*R.from_euler('z',amount,degrees=True)).as_quat()
    low=np.array([sole_y(w) for w in worlds]); lifts=-low.min(1)
    lateral=np.zeros(len(ts))
    if clip in ('Walking','Jog'):
        walk=clip=='Walking'
        # Level per-side calibration preserves the donor's alternating toe-off and flight.
        goal=low-low.min(axis=0)
        if walk:
            goal-=goal.min(1)[:,None]
            # Both soles share the floor through weight transfer; interpolating two isolated key contacts leaves a gap.
            free=np.maximum(goal-.010,0)
            goal=np.where(free<.006,free**2/.012,free-.003)
        else:
            goal=np.maximum(goal-.010,0)
        pelvis=worlds[:,idx('Bip01 Spine'),1,3]
        midphase=.06 if walk else .39
        wave=np.cos(4*np.pi*(phase-midphase))
        lifts=(pelvis[:-1]+lifts[:-1]).mean()-pelvis+(.0145 if walk else .022)*wave-(.033 if walk else .045)
        if not walk: lifts=np.full(len(ts),lifts[:-1].mean())
        lateral=(.024 if walk else .009)*np.cos(2*np.pi*(phase-midphase))
        for si,(s,chain) in enumerate(zip('LR',legs)):
            h,k,a,toe=chain
            d=(phase-midphase-.5*si+.5)%1-.5
            width=.18 if walk else .112
            weight=smooth((width+.11-abs(d))/.11)
            speed=1.53 if walk else 2.26
            anchor=np.median(worlds[abs(d)<width,toe,2,3]+speed*d[abs(d)<width])
            z=(anchor-speed*d-worlds[:,toe,2,3])*weight
            x0=np.median(worlds[abs(d)<width,toe,0,3])
            x=(x0-worlds[:,toe,0,3]-lateral)*weight
            dy=goal[:,si]-low[:,si]-lifts
            # The boot shaft shares calf weights. Correct measured sole residual on the actual skin.
            for iteration in range(4):
                sols=[];err=[]
                for i,w in enumerate(worlds):
                    rel=w[a,:3,3]-w[h,:3,3]+np.array([x[i],dy[i],z[i]])
                    sol=ik(w,chain,rel);sols.append(sol)
                    local=poses[i].copy()
                    for j,mat in zip(chain,sol): local[j]=[local[j][0],quat(mat),local[j][2]]
                    err.append(goal[i,si]-lifts[i]-sole_y(m.world(local))[si])
                if max(abs(np.asarray(err)))<.00015: break
                dy+=err
            for j,rot in zip(chain,np.asarray(sols).transpose(1,0,2,3)):
                changes[j,'rotation']=quat(rot)
    elif clip in ('Death','Dead'):
        # Ground the full falling mesh, including the belt furniture and head.
        lifts=np.zeros(len(ts))
    changes[root,'translation']=[p[root][0]+[dx,dy,0.] for p,dx,dy in zip(poses,lateral,lifts)]
    for (node,kind),values in changes.items(): put(anim,node,kind,values)
for j in clavs:
    loc=np.linalg.solve(m.world({})[chest],m.world({})[j])
    g.json['nodes'][neck]['children'].remove(j)
    g.json['nodes'][chest].setdefault('children',[]).append(j)
    g.json['nodes'][j].update(rotation=quat(loc[:3,:3]).tolist(),translation=loc[:3,3].tolist())
# Correct the interpolated fall against all visible geometry after the shoulder and hanger corrections.
final=Model(g)
for clip in ('Hit','Death','Dead'):
    anim=g.json['animations'][final.clips[clip]]
    keys=np.array(final.clip_times(clip));ts=np.unique(np.r_[keys,np.linspace(0,keys[-1],1+round(keys[-1]*240))].astype(np.float32)).astype(float)
    values=[]
    for t in ts:
        pose=final.sample(clip,t)
        points=final.skinned_positions(final.world(pose))[0][0]
        values.append(pose[root][0]-up*points[:,1].min())
    if clip=='Death':
        # The donor releases both boots during the fall. Find a smooth floor envelope without forcing an airborne body down.
        from scipy.optimize import minimize, LinearConstraint
        from scipy.interpolate import CubicSpline
        times=np.linspace(0,ts[-1],len(keys))
        basis=CubicSpline(times,np.eye(len(times)),bc_type='natural')(ts)
        required=np.array(values)[:,1]-np.array([final.sample(clip,t)[root][0][1] for t in ts])
        d2=np.diff(np.eye(len(times)),n=2,axis=0)
        D=np.eye(len(times))*.004+d2.T@d2*110
        boundary=np.eye(len(times))[[0,-1]]
        cons=[LinearConstraint(basis,required-.00008,np.inf),LinearConstraint(boundary,required[[0,-1]],required[[0,-1]])]
        sol=minimize(lambda x:x@D@x,np.interp(times,ts,required),jac=lambda x:2*D@x,
                     constraints=cons,method='SLSQP',options={'ftol':1e-12,'maxiter':500})
        assert sol.success,sol.message
        for i,v in enumerate(values): v[1]+=float(basis[i]@sol.x-required[i])
    ch=next(c for c in anim['channels'] if c['target']==dict(node=root,path='translation'))
    anim['samplers'][ch['sampler']]=dict(input=g.append_accessor(ts,'SCALAR'),output=g.append_accessor(values,'VEC3'),interpolation='LINEAR')
g.write(OUT)
