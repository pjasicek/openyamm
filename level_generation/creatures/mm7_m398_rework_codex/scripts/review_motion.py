"""Constrain the MM9 retarget on the original MM7 joint axes, in glTF coordinates."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from review_mesh import Model, P
from boots import boot_data

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)

def continuous(q):
    signs=np.where(np.sum(q[1:]*q[:-1],axis=1)<0,-1.,1.)
    return q*np.r_[1.,np.cumprod(signs)][:,None]

def smooth(q,sigma,loop):
    q=continuous(q)
    if loop:
        q=unit(gaussian_filter1d(q[:-1],sigma,axis=0,mode='wrap'))
        return np.vstack([q,q[0]])
    return unit(gaussian_filter1d(q,sigma,axis=0,mode='nearest'))

def limited_twist(q,rest,axis,maximum):
    relative=(R.from_quat(rest).inv()*R.from_quat(q)).as_quat()
    angle=2*np.arctan2(relative[:,:3]@axis,relative[:,3])
    angle=(angle+np.pi)%(2*np.pi)-np.pi
    cap=np.radians(maximum)
    target=cap*np.tanh(angle/cap)
    return (R.from_quat(q)*R.from_rotvec((target-angle)[:,None]*axis)).as_quat()

class Clip:
    def __init__(self,m,name):
        self.m=m
        self.name=name
        self.time=np.linspace(0,m.clip_times(name)[-1],round(m.clip_times(name)[-1]*48)+1)
        if name=='Sprint':
            self.time=np.r_[np.arange(0,self.time[-1]-.00001,1/48),self.time[-1]]
        self.names={n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
        self.t=np.tile(np.array([t for t,q,s in m.rest]),(len(self.time),1,1))
        self.q=np.tile(np.array([q for t,q,s in m.rest]),(len(self.time),1,1))
        for k,t in enumerate(self.time):
            for i,(p,q,s) in m.sample(name,float(t)).items():
                self.t[k,i],self.q[k,i]=p,q
    def world(self):
        local=R.from_quat(self.q.reshape(-1,4)).as_matrix().reshape(*self.q.shape[:2],3,3)
        rot=local.copy(); pos=self.t.copy()
        for i in self.m.order:
            p=self.m.parent[i]
            if p>=0:
                rot[:,i]=rot[:,p]@local[:,i]
                pos[:,i]=pos[:,p]+np.einsum('tij,tj->ti',rot[:,p],self.t[:,i])
        return rot,pos
    def put_world(self,i,world,rot):
        self.q[:,i]=R.from_matrix(rot[:,self.m.parent[i]].transpose(0,2,1)@world).as_quat()
    def write(self,g):
        a={'name':self.name,'samplers':[],'channels':[]}; ti=g.append_accessor(self.time,'SCALAR')
        for i in self.m.joints:
            for path,array,rest,typ in [('translation',self.t[:,i],self.m.rest[i][0],'VEC3'),('rotation',continuous(self.q[:,i]),self.m.rest[i][1],'VEC4')]:
                if np.allclose(array,rest,atol=2e-6) or path=='rotation' and np.allclose(array,-rest,atol=2e-6): continue
                a['channels'].append({'sampler':len(a['samplers']),'target':dict(node=i,path=path)})
                a['samplers'].append(dict(input=ti,output=g.append_accessor(array,typ),interpolation='LINEAR'))
        return a

def arm_fit(c):
    rest=c.m.world({}); loop=c.name in ('Walking','Jog','Sprint','Running','Standing')
    sigma={'Standing':0,'Walking':2.8,'Jog':2.7,'Running':2.7,'Sprint':3.,'Hit':2.5,
           'Attack':2.4,'Death':2.65,'Fidget':1.,'FidgetLong':1.}[c.name]
    for name,i in c.names.items():
        if not name.startswith('Bip01') or not sigma: continue
        if c.name in ('Fidget','FidgetLong'): continue
        if c.name=='Hit' and name!='Bip01 L Hand': continue
        if name=='Bip01 Spine' or any(s in name for s in ('Thigh','Calf','Foot','Toe','Pelvis')): continue
        c.q[:,i]=smooth(c.q[:,i],sigma,loop)
    for side in 'LR':
        prefix='Bip01 '+side+' '
        u,f,h=[c.names[prefix+n] for n in ('UpperArm','Forearm','Hand')]
        axis=unit(rest[u,:3,:3].T@(rest[f,:3,3]-rest[u,:3,3]))
        if c.name=='Attack' or (side=='R' and c.name in ('Hit','Fidget','FidgetLong')) or (side=='L' and c.name=='Death'):
            c.q[:,u]=limited_twist(c.q[:,u],c.m.rest[u][1],axis,55)
    for side in 'LR':
        helper=c.names['Bip01 '+side+' Finger0']
        # The ABC mitten helper has no vertex weights; the fitted 15 MM7 phalanges carry each hand.
        if c.name=='Attack':
            slot=c.m.joints.index(helper)
            assert all(not np.any((p['joints']==slot)&(p['weights']>0)) for p in c.m.primitives)
            c.q[:,helper]=c.m.rest[helper][1]
    if c.name=='Walking':
        palm_fit(c)

def palm_fit(c):
    rest=c.m.world({}); side='Bip01 L '
    f,h=[c.names[side+n] for n in ('Forearm','Hand')]
    fingers=[c.names[side+n] for n in ('Thumb','Index','Middle','Ring','Pinky')]
    normal=unit(-np.cross(rest[fingers[1],:3,3]-rest[h,:3,3],rest[fingers[-1],:3,3]-rest[h,:3,3]))
    local=rest[h,:3,:3].T@normal
    for joint in [f,h]:
        rot,pos=c.world()
        n=unit(rot[:,h]@local); origin=(pos[:,h]+pos[:,fingers].mean(1))/2
        goal=pos[:,c.names[side+'Thigh']]-origin; goal[:,1]=0; goal=unit(goal)
        if joint==f:
            axis=unit(pos[:,h]-pos[:,f])
            a=unit(n-axis*(n*axis).sum(1)[:,None]); b=unit(goal-axis*(goal*axis).sum(1)[:,None])
            angle=np.arctan2((axis*np.cross(a,b)).sum(1),(a*b).sum(1))
            delta=axis*np.clip(angle,-.48,.48)[:,None]
        else:
            axis=unit(np.cross(n,goal)); angle=np.arccos(np.clip((n*goal).sum(1),-1,1))
            delta=axis*np.maximum(0,angle-np.radians(22))[:,None]
        c.put_world(joint,R.from_rotvec(delta).as_matrix()@rot[:,joint],rot)

def soles(c):
    if c.name not in ('Running','Jog','Sprint'): return
    m=c.m; rot,pos=c.world(); boots=boot_data(m)
    for side,(u,l,foot,toe,level,height) in boots.items():
        direction=rot[:,foot]@level.T@[0.,0.,1.]
        pitch=np.arctan2(-direction[:,1],np.linalg.norm(direction[:,[0,2]],axis=1))
        # Restore toe-off only after the boot leaves its planted phase.
        other=boots['R' if side=='L' else 'L'][2]
        clearance=np.maximum(0,pos[:,foot,1]-pos[:,other,1])
        tilt=.18*np.tanh(pitch/.45)*np.clip(clearance/.11,0,1)
        c.put_world(foot,R.from_rotvec(tilt[:,None]*np.array([1.,0,0])).as_matrix()@level,rot)
        c.q[:,toe]=m.rest[toe][1]
    # Use both soles, including the coarse-mesh boot surface, for the landing height.
    rot,pos=c.world()
    for k in range(len(c.time)):
        w=np.tile(np.eye(4),(len(m.rest),1,1)); w[:,:3,:3]=rot[k]; w[:,:3,3]=pos[k]
        lo=m.skinned_positions(w)[0][0][:,1].min()
        c.t[k,c.names['Bip01 Pelvis'],1]+=.0038-lo

def fit_attack(c):
    rot,pos=c.world(); socket=c.names['Sword']; axes=rot[:,socket]; t=c.time
    direction=axes[:,:,1]; tip=pos[:,socket]+direction*.55
    speed=np.linalg.norm(np.diff(tip,axis=0),axis=1)/np.diff(t)
    mid=(t[:-1]+t[1:])/2; forward=unit(direction[1:]+direction[:-1])[:,2]
    selected=np.argmax(np.where(forward>np.cos(np.radians(66)),speed,0))
    blow=mid[selected]
    print('strike before retime',blow,speed[selected],speed.max(),flush=True)
    # Let the wind-up breathe, and accelerate the part of the donor stroke that faces the party.
    # Fit the timing against world-space arm speeds so no articulated digit needs to snap at the blow.
    from scipy.optimize import differential_evolution
    from scipy.spatial.transform import Slerp
    sample=np.unique(np.r_[np.arange(0,t[-1]-1e-8,1/48),t[-1]])
    watched=[c.names['Bip01 '+side+' '+part] for side in 'LR' for part in ('UpperArm','Forearm','Hand')]
    tracks=[Slerp(t,R.from_matrix(rot[:,i])) for i in [*watched,socket]]
    anchors=np.array([0,blow-.24,blow-.09,blow,blow+.09,blow+.26,t[-1]])
    def loss(params):
        a,b,hit,d,e=params
        y=np.array([0,a,b,hit,d,e,t[-1]])
        tt=np.interp(sample,PchipInterpolator(anchors,y)(t),t)
        spine=[interp(tt) for interp in tracks]
        at=spine[-1].as_matrix()
        p=np.column_stack([np.interp(tt,t,pos[:,socket,k]) for k in range(3)])+at[:,:,1]*.55
        dt=np.diff(sample)
        sp=np.linalg.norm(np.diff(p,axis=0),axis=1)/dt
        forward=unit(at[1:,:,1]+at[:-1,:,1])[:,2]
        i=np.argmax(np.where(forward>np.cos(np.radians(70)),sp,0))
        v=[]; acc=[]
        for r in spine:
            steps=(r[1:]*r[:-1].inv()).as_rotvec()*180/np.pi
            v.append(np.linalg.norm(steps,axis=1).max())
            acc.append((np.linalg.norm(np.diff(steps/dt[:,None],axis=0),axis=1)/((dt[1:]+dt[:-1])*.5)).max())
        errors=np.maximum(0,[max(v)/23.5-1,max(acc)/18000-1,.85-sp[i]/sp.max(),abs((sample[i]+sample[i+1])/2-.75)/.015-1])
        return errors@errors*100 + .015*(max(v)/24+max(acc)/20000)-.003*min(sp[i],15.)
    sol=differential_evolution(loss,[(.22,.47),(.47,.67),(.73,.81),(.84,.95),(1.02,1.22)],
                               seed=9,popsize=4,maxiter=13,polish=False,tol=.005)
    c.time=PchipInterpolator(anchors,[0,*sol.x,t[-1]])(t)
    print('strike timing fit',sol.fun,sol.x,flush=True)

def lunge(c):
    # The donor's lunge event drives an advancing lead boot and a planted rear boot.
    def ease(a,b):
        x=np.clip((c.time-a)/(b-a),0,1)
        return x*x*(3-2*x)
    advance=.29*(ease(.40,.79)-ease(.85,1.30))-.043*(ease(.05,.35)-ease(.35,.68))
    rot,pos=c.world()
    pelvis=c.names['Bip01 Pelvis']
    legs=[[c.names['Bip01 '+s+' '+part] for part in ('Thigh','Calf','Foot')] for s in 'LR']
    lead=np.argmax([pos[np.argmin(abs(c.time-.75)),f,2] for u,l,f in legs])
    root_shift=np.zeros((len(c.time),3));root_shift[:,2]=advance
    targets=[]
    for si,(u,l,f) in enumerate(legs):
        target=pos[:,f].copy()
        if si==lead:
            target[:,2]+=.30*(ease(.31,.73)-ease(.87,1.30))
            target[:,1]+=.055*np.sin(np.pi*ease(.31,.73))+.04*np.sin(np.pi*ease(.87,1.30))
        targets.append(target)
        a=np.linalg.norm(pos[:,l]-pos[:,u],axis=1); b=np.linalg.norm(pos[:,f]-pos[:,l],axis=1)
        horiz=np.linalg.norm((target-pos[:,u]-root_shift)[:,[0,2]],axis=1)
        reachable=np.sqrt(np.maximum(.001,(a+b-.001)**2-horiz**2))
        root_shift[:,1]=np.minimum(root_shift[:,1],target[:,1]+reachable-pos[:,u,1])
    c.t[:,pelvis]+=np.einsum('tji,tj->ti',rot[:,c.m.parent[pelvis]],root_shift)
    def swing(a,b):
        a,b=unit(a),unit(b);v=np.cross(a,b)
        return R.from_quat(unit(np.column_stack([v,1+(a*b).sum(1)]))).as_matrix()
    for (u,l,f),target in zip(legs,targets):
        hip=pos[:,u]+root_shift
        upper=pos[:,l]-pos[:,u];lower=pos[:,f]-pos[:,l]
        a=np.linalg.norm(upper,axis=1);b=np.linalg.norm(lower,axis=1)
        ray=unit(target-hip);d=np.clip(np.linalg.norm(target-hip,axis=1),abs(a-b)+1e-5,a+b-1e-5)
        pole=unit(upper-ray*(upper*ray).sum(1)[:,None])
        along=(a*a+d*d-b*b)/(2*d)
        knee=along[:,None]*ray+np.sqrt(np.maximum(0,a*a-along*along))[:,None]*pole
        ru=swing(upper,knee)@rot[:,u];rl=swing(lower,ray*d[:,None]-knee)@rot[:,l]
        c.q[:,u]=R.from_matrix(rot[:,c.m.parent[u]].transpose(0,2,1)@ru).as_quat()
        c.q[:,l]=R.from_matrix(ru.transpose(0,2,1)@rl).as_quat()
        c.q[:,f]=R.from_matrix(rl.transpose(0,2,1)@rot[:,f]).as_quat()
    print('attack advance',float(advance.max()),'lead',('L','R')[lead],flush=True)

def fit_edge(g,c):
    rot,pos=c.world(); sword=c.names['Sword']
    times=np.arange(0,c.time[-1],1/48)
    from scipy.spatial.transform import Slerp
    mat=Slerp(c.time,R.from_matrix(rot[:,sword]))(times).as_matrix()
    origin=np.column_stack([np.interp(times,c.time,pos[:,sword,k]) for k in range(3)])
    v=np.diff(origin+mat[:,:,1]*.55,axis=0)
    mid=mat[:-1]+mat[1:]
    i=np.argmax(np.where(unit(mid[:,:,1])[:,2]>np.cos(np.radians(70)),np.linalg.norm(v,axis=1),0))
    angle=np.arctan2(-v[i]@mid[i,:,2],v[i]@mid[i,:,0])
    node=g.json['nodes'][sword]
    node['rotation']=(R.from_quat(node['rotation'])*R.from_rotvec([0,angle,0])).as_quat().tolist()
    skin=g.json['skins'][0]; ib=g.accessor(skin['inverseBindMatrices']).reshape(-1,4,4)
    ib[skin['joints'].index(sword)]=np.linalg.inv(Model(g).world({})[sword]).T
    skin['inverseBindMatrices']=g.append_accessor(ib.reshape(-1,16),'MAT4')

def correct_motion(g):
    m=Model(g); actions=[]
    for name in m.clips:
        c=Clip(m,name)
        if name=='Dead':
            c.q[:]=death.q[-1]; c.t[:]=death.t[-1]
        else:
            arm_fit(c); soles(c)
            if name=='Attack':
                fit_attack(c); lunge(c); attack=c
            if name=='Death': death=c
        actions.append(c.write(g))
    fit_edge(g,attack)
    g.json['animations']=actions
