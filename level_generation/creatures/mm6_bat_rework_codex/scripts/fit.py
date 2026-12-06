"""Fit LoMM world rotations across the different bind axes, at MM6's original joints and clip times."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared/floor'),str(P.parents[2]/'tools')]
from glb_pose import Model,Glb
from cook_model_geometry import Writer
m=Model(Glb(P/'work/before_rework/mm6_bat.glb'))
d=Model(Glb(P/'work/donor/bat.glb'))
names=[n['name'] for n in m.glb.json['nodes']]
donames=[n['name'] for n in d.glb.json['nodes']]
mapping={'Spine1':'Bcenter','Spine2':'Bback','Neck1':'Bneckbase','Head':'Bhead'}
for side,suf in [('L',''),('R','01')]:
    for k,j in [('Thigh','Blegpiv'),('Shin','Bankle'),('Ear','Bear01' if side=='L' else 'Bear'),
                ('UpperArm','Bneckbase'),('ForeArm','Bwingarm')]:
        mapping[k+'_'+side]=j if k in ['Ear','UpperArm'] else j+suf
    for i,ray in enumerate(('a','b','c'),1):
        for seg in 'ab':mapping[f'Finger{i}{seg}_{side}']='Bwfin'+ray+suf
def angles(w):return R.from_matrix(w[:,:3,:3])
rest=angles(m.world({}));drest=angles(d.world({}))
joint=np.array(m.joints);root=names.index('Spine1')
indices=np.array([donames.index(mapping[names[i]]) for i in joint])
# The first target wing segment hinges at the chest. The LoMM wrist and its three rays divide its motion.
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def blend(a,b,weight):return a*R.from_rotvec((a.inv()*b).as_rotvec()*np.asarray(weight).reshape(-1,1))
def times(role,t):
    if role=='Fly':return 'StandAir',t*.45/.75
    if role=='Attack':return 'HAttackAir1',np.interp(t,[0,.393,.75],[0,.622,1.2])
    if role=='Hit':return 'WinceAir1',t*1.1/.75
    if t<.44:return 'DieAir1',t/.44
    if t<.66:return 'Fall1',(t-.44)*.5/.22
    return 'FallDown1',(t-.66)*.9/.34
def rotpose(role,t):
    native=m.sample(role,t)
    tr=np.array([native.get(i,m.rest[i])[0] for i in range(len(names))])
    nq=R.from_quat([native.get(i,m.rest[i])[1] for i in range(len(names))])
    if role=='Dead':return nq,tr
    c,s=times(role,t);dw=d.world(d.sample(c,s));delta=angles(dw)*drest.inv()
    target=rest.as_quat()
    for i,ix in zip(joint,indices):
        n=names[i]; rot=delta[ix]
        if n.startswith('UpperArm'):rot=blend(delta[18],delta[27 if n.endswith('L') else 32],.73)[0]
        if n.startswith('ForeArm'):rot=blend(rot,delta[28 if n.endswith('L') else 33],.62)[0]
        if n.startswith('Finger') and n[7]=='a':
            rot=blend(delta[28 if n.endswith('L') else 33],rot,.75)[0]
        target[i]=(rot*rest[i]).as_quat()
    target=R.from_quat(target)
    lq=target[m.parent].inv()*target
    weights=np.zeros(len(names))
    for i in joint:
        n=names[i]; wing=n.startswith(('Upper','Fore','Finger'))
        weights[i]=(.82 if wing else .70) if role=='Fly' else (.65 if wing else .50) if role=='Attack' else (.63 if wing else .61) if role=='Hit' else .42
        # Keep the short native hind leg from twisting under the donor's long ankle recoil.
        if role=='Hit' and n.startswith(('Thigh','Shin')):weights[i]=.14
        # The mouth must reach the native release point during the head-first strike.
        if role=='Attack' and not wing:weights[i]*=1-.78*np.exp(-((t-.393)/.105)**2)
    if role in ('Attack','Hit','Death'):
        weights*=smooth(t/.075)
        if role=='Death':weights*=1-smooth((t-.28)/.45)
        else:weights*=smooth((.75-t)/.10)
    # The donor turns its back through 180 degrees in DieAir1. Hand that turn to
    # the native belly landing before the two root quaternions cross the antipode.
    if role=='Death':weights[root]*=1-smooth((t-.18)/.19)
    q=blend(nq,lq,weights)
    if role=='Death':
        # Leave clearance for the far wrist during the bank into the belly landing.
        bank=6.0*np.exp(-((t-.415)/.086)**2)
        q[root]=R.from_euler('z',bank,degrees=True)*q[root]
    if role!='Death':
        tr[root,1]-=.028
        tr[root,1]+=.012*(dw[1,1,3]+.41)
    else:tr[root,1]-=.028*(1-smooth(t/.35))
    return q,tr

def position(q,tr):
    loc={i:[tr[i],q[i],m.rest[i][2]] for i in range(len(tr))}
    return m.skinned_positions(m.world(loc))[0][0]
def settle_fall(keys,qs,ts):
    """Round the sampled donor hand-offs, then solve one supported rise and one descent."""
    from scipy.ndimage import gaussian_filter1d
    from scipy.optimize import minimize, LinearConstraint, Bounds
    # Average orientations on a continuous quaternion hemisphere. Pin the airborne and corpse endpoints.
    for i in range(1,len(qs)):
        qs[i]*=np.where((qs[i]*qs[i-1]).sum(1,keepdims=True)<0,-1.,1.)
    rotations=gaussian_filter1d(qs,3,axis=0,mode='nearest')
    mix=(smooth(keys/.075)*smooth((1-keys)/.075))[:,None,None]
    qs+=mix*(rotations-qs)
    qs/=np.linalg.norm(qs,axis=2,keepdims=True)
    y=ts[:,root,1].copy()
    bounds=np.array([[v[:,1].min(),v[:,1].max()] for v in (position(q,tr) for q,tr in zip(qs,ts))])
    # At contact the inherited corpse has a 0.31 mm belly overlap. The original upper envelope is 0.9573 m.
    low=y-bounds[:,0]+.0007*(1-smooth((keys-.87)/.13))-.00032
    high=y-bounds[:,1]+.9573
    low[[0,-1]]=y[[0,-1]];high[[0,-1]]=y[[0,-1]]
    delta=np.diff(np.eye(len(keys)),axis=0)
    curve=np.diff(delta,axis=0)
    # A single early crest clears the lower wrist without the old frame-by-frame root bounce.
    crest=np.argmax(low);signs=np.where(np.arange(len(delta))<crest,1.,-1.)
    weight=18000.
    H=np.eye(len(keys))+weight*curve.T@curve
    def objective(h):
        error=h-y;acc=curve@h
        return .5*(error@error+weight*(acc@acc))
    opt=minimize(objective,np.clip(y,low,high),jac=lambda h:H@h-y,method='SLSQP',
        bounds=Bounds(low,high),constraints=LinearConstraint(delta*signs[:,None],0,np.inf),
        options={'ftol':1e-10,'maxiter':600})
    if not np.all(np.isfinite(opt.x)) or np.any(opt.x<low-1e-6) or np.any(opt.x>high+1e-6) or np.any(signs*(delta@opt.x)< -1e-6):
        raise RuntimeError(f'Unsupported fall trajectory: {opt.message}')
    ts[:,root,1]=opt.x

g=m.glb
animations=[]
for role in m.clips:
    duration=m.clip_times(role)[-1]
    keys=np.unique(np.r_[np.linspace(0,duration,round(duration*96)+1),.393 if role=='Attack' else 0].astype('f4'))
    if role=='Dead':keys=np.array([0,1],dtype='f4')
    qs=[];ts=[]
    for t in keys:
        q,tr=rotpose(role,float(t))
        # Make every action start and recover at the same airborne pose.
        edge=min(smooth(t/.075),smooth((duration-t)/.10)) if role in ('Hit','Attack') else smooth(t/.075) if role=='Death' else 1
        if edge<1:
            fq,ft=rotpose('Fly',0)
            q=blend(fq,q,edge);tr=ft+(tr-ft)*edge
        qs.append(q.as_quat());ts.append(tr)
    qs=np.array(qs);ts=np.array(ts)
    if role=='Death':settle_fall(keys,qs,ts)
    verts=[position(q,tr) for q,tr in zip(qs,ts)]
    lo=np.array([v[:,1].min() for v in verts]);hi=np.array([v[:,1].max() for v in verts])
    print(role,'uncorrected Y',lo.min(),hi.max())
    if role not in ('Death','Dead'):
        # Only lift an intermediately banking wing as much as its floor envelope requires.
        correction=np.maximum(0,-lo+.0003)
        f=np.arange(len(keys))
        correction=np.max(correction[:,None]*np.exp(-.5*((f[:,None]-f)/2.5)**2),axis=0)
        ts[:,root,1]+=correction
    for k in range(1,len(qs)):qs[k]*=np.where((qs[k]*qs[k-1]).sum(1,keepdims=True)<0,-1.,1.)
    ti=g.append_accessor(keys,'SCALAR');anim=dict(name=role,channels=[],samplers=[])
    for i in joint:
        for path,values,base,typ in [('rotation',qs[:,i],m.rest[i][1],'VEC4'),('translation',ts[:,i],m.rest[i][0],'VEC3')]:
            if np.max(abs(values-base))<2e-7:continue
            si=len(anim['samplers']);out=g.append_accessor(values,typ)
            anim['samplers'].append(dict(input=ti,output=out,interpolation='LINEAR'))
            anim['channels'].append(dict(sampler=si,target=dict(node=int(i),path=path)))
    animations.append(anim)
g.json['animations']=animations;g.bin=Writer(g.json,g.bin).compact();g.write(P/'work/rig.glb')
(P/'review/donor-map.json').write_text(json.dumps(mapping,indent=2))
