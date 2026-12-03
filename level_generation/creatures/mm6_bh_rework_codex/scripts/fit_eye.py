"""Fit Box01, Box02 and six hanging chain branches to the approved Flying Eye in glTF (+Y up, +Z forward)."""
from pathlib import Path
import copy
import json
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
from glb import Glb as Edit
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
sys.path.insert(0,str(P.parents[2]/'tools'))
from glb_pose import Model,Glb
from cook_model_geometry import Writer

src=P/'work/repacked.glb'
old=Model(Glb(src))
donor=Model(Glb(P.parent/'mm9_eye_claude/source/tier1/orbus1.glb'))
g=Edit(src)
doc=g.doc
ref=donor.world(donor.sample('standair',0))
names=[n['name'] for n in donor.glb.json['nodes']]
nodes=doc['nodes']; fit=list(old.world({}))
head,jaw,bridge=3,1,2
pupil=np.load(P/'work/pupil.npy')
# The chin fringe is a continuous piece of the native lower face. Its common root follows the jaw.
nodes[head]['children'].remove(bridge)
nodes[jaw]['children']=[bridge]
nodes[bridge]['translation']=(np.linalg.inv(fit[jaw])@fit[bridge])[:3,3].tolist()
nodes[bridge]['rotation']=R.from_matrix((np.linalg.inv(fit[jaw])@fit[bridge])[:3,:3]).as_quat().tolist()
driven={head:(1,1.),jaw:(8,.82)}
branches=[]
for x,tip,chain in [(-.108,.138,['Box42','Box43']),(-.073,.094,['Box33','Box34']),
                    (-.020,.002,['Box15','Box22','Box23']),(.013,.000,['Box28','Box25','Box26']),
                    (.068,.095,['Box29','Box30']),(.103,.139,['Box37','Box38'])]:
    heights=np.linspace(.202,tip,len(chain)+1)[:-1]; parent=bridge
    branch=[]
    for j,(label,y) in enumerate(zip(chain,heights)):
        world=np.eye(4); world[:3,3]=[x,y,.357-.027*((y-tip)/(.202-tip))**2]
        mat=np.linalg.inv(fit[parent])@world
        i=len(nodes); nodes.append({'name':'Tendril_'+label,'translation':mat[:3,3].tolist(),
            'rotation':R.from_matrix(mat[:3,:3]).as_quat().tolist()})
        nodes[parent].setdefault('children',[]).append(i); fit.append(world)
        driven[i]=(names.index(label),.53); branch.append(i); parent=i
    branches.append((x,tip,branch))
for i,(d,gain) in driven.items(): nodes[i]['extras']={'mm9_joint':names[d],'rotation_gain':gain}
joints=old.joints+list(range(7,len(nodes)))
palette={node:i for i,node in enumerate(joints)}
fit=np.stack(fit)
par=[-1]*len(nodes)
for i,n in enumerate(nodes):
    for child in n.get('children',[]): par[child]=i
def smooth(x):
    x=np.clip(x,0,1); return x*x*(3-2*x)
for mesh in doc['meshes']:
    a=mesh['primitives'][0]['attributes']
    p=g.accessor(a['POSITION']); jj=g.accessor(a['JOINTS_0']); ww=g.accessor(a['WEIGHTS_0'])
    assert ww.dtype==np.float32
    W=np.zeros((len(p),len(joints)))
    np.add.at(W,(np.arange(len(p))[:,None],jj),ww)
    tend=W[:,4].copy(); W[:,4]=0
    front=smooth((p[:,2]-.235)/.06)
    W[:,3]+=tend*front; W[:,1]+=tend*(1-front)
    # At the joined bases share the neighbouring branch. Below the fork each tip follows its own chain.
    xs=np.array([b[0] for b in branches])
    distances=abs(p[:,0,None]-xs)
    near=np.argsort(distances,axis=1)[:,:2]
    band=.003+.025*smooth((p[:,1]-.08)/.10)
    adjacent=.5*smooth(1-(np.take_along_axis(distances,near[:,1:],axis=1)[:,0]-
                           np.take_along_axis(distances,near[:,:1],axis=1)[:,0])/band)
    jaw_mass=W[:,3].copy()
    for k,(x,tip,branch) in enumerate(branches):
        u=(.202-p[:,1])/(.202-tip)
        influence=(near[:,0]==k)*(1-adjacent)+(near[:,1]==k)*adjacent
        amount=jaw_mass*smooth(u/.43)*front*influence
        W[:,3]-=amount
        depth=np.clip(u*len(branch)-.55,0,len(branch)-1)
        for j,node in enumerate(branch):
            W[:,palette[node]]+=amount*np.maximum(0,1-abs(depth-j))
    idx=np.argsort(-W,axis=1,kind='stable')[:,:4]
    w=np.take_along_axis(W,idx,axis=1)
    # glTF uses four influences. Fold the small fifth share into a retained neighbouring joint.
    for vi in np.flatnonzero(w.sum(1)<.99999):
        for ji in np.flatnonzero(W[vi]>0):
            if ji in idx[vi]: continue
            dst=min(range(4),key=lambda k:np.linalg.norm(fit[joints[idx[vi,k]],:3,3]-fit[joints[ji],:3,3]))
            w[vi,dst]+=W[vi,ji]
    assert np.allclose(w.sum(1),1,atol=.0002)
    g.set_accessor(a['JOINTS_0'],idx); g.set_accessor(a['WEIGHTS_0'],w/w.sum(1,keepdims=True))
g.save(P/'work/weighted.glb')
g=Glb(P/'work/weighted.glb'); doc=g.json
doc['skins'][0]['joints']=joints
doc['skins'][0]['inverseBindMatrices']=g.append_accessor(np.linalg.inv(fit[joints]).transpose(0,2,1).reshape(-1,16),'MAT4')
doc['animations']=[]
oldq=R.from_quat([n.get('rotation',[0,0,0,1]) for n in nodes])
oldt=np.array([n.get('translation',[0,0,0]) for n in nodes],float)
target_parent={i:R.from_matrix(fit[par[i],:3,:3]) for i in driven}
roles={'Standing':'standair','Walking':'Fly','Running':'Fly','Fidget':'fidgetair1','Attack':'HattackAir1',
       'Cast':'Rattack1','Hit':'winceAir1','Death':'DieAir1','Dead':'FallDown1'}
sources={}
def align(q):
    for k in range(1,len(q)):
        q[k]*=np.where((q[k]*q[k-1]).sum(-1,keepdims=True)<0,-1.,1.)
    return q
for clip in set(roles.values())|{'fall1'}:
    t=donor.clip_times(clip); ws=np.stack([donor.world(donor.sample(clip,v)) for v in t])
    q=[]
    for i,(d,gain) in driven.items():
        parent=donor.parent[d]
        # Donor local deviation in the aerial reference axes. Independently fit each shorter target branch.
        delta=R.from_matrix(ref[parent,:3,:3])*R.from_matrix(ws[:,parent,:3,:3]).inv()*R.from_matrix(ws[:,d,:3,:3])*R.from_matrix(ref[d,:3,:3]).inv()
        amplitude=gain*.22 if i>=7 and clip in ('DieAir1','fall1','FallDown1') else gain
        rot=target_parent[i].inv()*R.from_rotvec(amplitude*delta.as_rotvec())*target_parent[i]*oldq[i]
        q.append(rot.as_quat())
    qs=align(np.stack(q,axis=1))
    sources[clip]=(t[-1],PchipInterpolator(t,qs),PchipInterpolator(t,ws[:,1,:3,3]-ref[1,:3,3]))
def sample(src,t):
    _,q,l=sources[src]; return R.from_quat(q(t)),l(t)
def mix(a,b,u): return a*R.from_rotvec((a.inv()*b).as_rotvec()*u)
def pose(role,v,t,d):
    src=roles[role]; s=v*sources[src][0]
    if role in ('Attack','Cast'):
        native,marker=(.421,.471) if role=='Attack' else (.411,.330)
        s=np.interp(t,[0,native,d],[0,marker,sources[src][0]])
    if role in ('Death','Dead'):
        sec=v*2.5 if role=='Death' else 2.5
        src,s=('DieAir1',sec) if sec<.7 else ('fall1',sec-.7) if sec<1.7 else ('FallDown1',sec-1.7)
    rot,loc=sample(src,min(s,sources[src][0]))
    if role=='Death' and src!='DieAir1' and s<.20:
        prev='DieAir1' if src=='fall1' else 'fall1'
        end,el=sample(prev,sources[prev][0]); start,sl=sample(src,0)
        f=1-smooth(s/.2); rot=R.from_rotvec((end*start.inv()).as_rotvec()*f)*rot; loc=loc+(el-sl)*f
    if role in ('Standing','Walking','Running','Fidget'):
        a,al=sample(src,0); b,bl=sample(src,sources[src][0])
        rot=R.from_rotvec((a*b.inv()).as_rotvec()*smooth(v))*rot; loc=loc+(al-bl)*smooth(v)
    if role=='Fidget':
        # The donor's fidget repeats its idle on the homologous joints. Retain the native glancing head yaw.
        native=old.world(old.sample('Fidget',t))[4,:3,:3]
        yaw=np.arctan2(native[0,2],native[2,2])
        r=rot.as_quat(); r[0]=(R.from_euler('y',yaw)*rot[0]).as_quat(); rot=R.from_quat(r)
    if role=='Running':
        neutral=oldq[list(driven)]
        rot=mix(neutral,rot,1.15); loc=loc*1.15
    # Vertical travel uses the target's small native hover envelope. The motor owns altitude.
    scale=[.30,.105,.36] if role not in ('Death','Dead') else [.30,.19,.36]
    return rot,loc*scale

# Evaluate the new palette directly, so the floor comes from the actual teeth, horns and tendrils.
weighted=Edit(P/'work/weighted.glb'); att=weighted.doc['meshes'][0]['primitives'][0]['attributes']
pos=weighted.accessor(att['POSITION']); vh=np.c_[pos,np.ones(len(pos))]
weights=weighted.accessor(att['WEIGHTS_0']); indices=np.array(joints)[weighted.accessor(att['JOINTS_0'])]
order=old.order[:]
order.extend(range(7,len(nodes)))
# Reparenting Tendrils moved it below Jaw, which the original traversal already visits first.
assert all(par[i]<0 or order.index(par[i])<order.index(i) for i in order)
def lowest(qs,ts):
    m=np.repeat(np.eye(4)[None],len(nodes),0); m[:,:3,:3]=R.from_quat(qs).as_matrix(); m[:,:3,3]=ts
    for i in order:
        if par[i]>=0: m[i]=m[par[i]]@m[i]
    rows=(m@inv)[:,1,:]
    return np.einsum('vk,vkj,vj->v',weights,rows[indices],vh).min()
inv=np.linalg.inv(fit)
curves={}; hmin={}
for role in roles:
    d=old.clip_times(role)[-1]
    times=np.linspace(0,d,round(60*d)+1)
    if role in ('Attack','Cast'): times=np.unique(np.append(times,.421 if role=='Attack' else .411))
    if role=='Dead': times=np.array([0,d])
    qs=[]; ls=[]
    for t in times:
        rot,offset=pose(role,t/d,t,d)
        q=oldq.as_quat().copy(); q[list(driven)]=rot.as_quat()
        l=oldt.copy(); l[head]+=offset
        qs.append(q); ls.append(l)
    curves[role]=times,align(np.array(qs)),np.array(ls)
    hmin[role]=np.array([lowest(q,l) for q,l in zip(qs,ls)])
reference_clearance=np.median([old.lowest('Standing',t) for t in np.linspace(0,2,31)])
clear=reference_clearance-np.median(hmin['Standing'])
for role,(times,qs,ls) in curves.items():
    if role=='Dead': shift=.001-hmin[role]
    elif role=='Death':
        phase=times/times[-1]
        rest=clear*(1-smooth((phase-.15)/.55))
        floor=.001-hmin[role]
        shift=np.maximum(rest,floor)*(1-smooth((phase-.68)/.25))+floor*smooth((phase-.68)/.25)
    else:
        # Keep idle at its native height; arrest just the lowest arc of the diving bite.
        shift=np.full(len(times),clear)
        deficit=np.maximum(0,.002-hmin[role]-clear)
        spread=(times[:,None]-times[None,:])/.064
        shift+=np.max(deficit[:,None]*np.exp(-.5*spread**2),axis=0)
    if role in ('Death','Dead'):
        ls[:,4,1]+=shift
    else:
        ls[:,4,1]+=clear
        ls[:,head,1]+=shift-clear  # the upper-body attack layer must carry the diving bite's floor correction
    a={'name':role,'channels':[],'samplers':[]}; ti=g.append_accessor(times,'SCALAR')
    for i in range(len(nodes)):
        for path,kind,values,rest in [('rotation','VEC4',qs[:,i],oldq[i].as_quat()),('translation','VEC3',ls[:,i],oldt[i])]:
            if path=='rotation' and np.dot(values[0],rest)<0: values=-values
            if abs(values-rest).max()<1e-6: continue
            si=len(a['samplers']); a['samplers'].append({'input':ti,'output':g.append_accessor(values,kind),'interpolation':'LINEAR'})
            a['channels'].append({'sampler':si,'target':{'node':i,'path':path}})
    doc['animations'].append(a)
    print(role,'height range of lowest vertex',np.min(hmin[role]+shift),np.max(hmin[role]+shift))
g.bin=Writer(doc,g.bin).compact()
g.write(P/'export/mm6_bh.glb')
print('clearance',clear,'pupil local',(np.linalg.inv(fit[head])@np.r_[pupil,1])[:3])
