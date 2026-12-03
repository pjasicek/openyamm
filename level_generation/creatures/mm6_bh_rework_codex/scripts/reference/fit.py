"""Fit the converted MM9 WYVERN hierarchy in flight space, retaining the approved body's skinned landmarks."""
from pathlib import Path
import copy
import json
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

P = Path(__file__).resolve().parents[1]
C = P.parent
sys.path.insert(0, str(C / 'claude_shared/floor'))
sys.path.insert(0, str(C.parents[1] / 'tools'))
from glb_pose import Glb, Model
from cook_model_geometry import Writer

DONOR = Model(Glb(P / 'work/donor/wyvern.glb'))
old = Model(Glb(P / 'work/before_rework/mm7_m434.glb'))
names = [n['name'] for n in old.glb.json['nodes']]
old_world = old.world({})
old_dead = old.world(old.sample('Dead', 0))
donor_names = [n['name'] for n in DONOR.glb.json['nodes'][:80]]
ref = DONOR.world(DONOR.sample('fly', 0))[:80]
ref_rot = R.from_matrix(ref[:, :3, :3])
parent = DONOR.parent[:80].copy()
pos = (ref[:, :3, 3] - ref[1, :3, 3]) * .0045 + old_world[names.index('Spine1'), :3, 3]
aliases = {}
helpers = {}

def anchor(i, name):
    pos[i] = old_world[names.index(name), :3, 3]
    aliases[name] = i

def subjoint(i, a, b, weight):
    pos[i] = pos[a] * (1 - weight) + pos[b] * weight

def helper(name, parent_node, distal, fraction):
    global pos
    i = len(pos)
    pos = np.vstack([pos, old_world[names.index(name), :3, 3]])
    aliases[name] = i
    parent.append(parent_node)
    helpers[i] = (parent_node, distal, fraction)

for i, name in {1:'Spine1', 46:'Spine2', 2:'Tail1', 3:'Tail2', 4:'Tail3', 5:'Tail4',
                6:'Tail6', 7:'Tail7', 8:'Tail9', 47:'Neck1', 49:'Neck2', 51:'Neck3',
                53:'Neck4', 55:'Neck5', 57:'Head', 59:'Jaw'}.items():
    anchor(i, name)
pos[0] = 0
for i in [48, 50, 52, 54]:
    subjoint(i, i-1, i+1, .5)
subjoint(45, 1, 46, .5)
pos[56], pos[58] = pos[57].copy(), pos[59].copy()
helper('Tail5', 5, 6, .5)
helper('Tail8', 7, 8, .5)
for wing, leg, side in [(60,9,'R'),(70,27,'L')]:
    for k, name in [(0,'UpperWing'),(1,'ForeWing'),(3,'Wing1a'),(5,'Wing1b'),(7,'Wing4a'),
                    (8,'Wing4b'),(9,'Wing2a')]:
        anchor(wing+k, name+'_'+side)
    subjoint(wing+2, wing+1, wing+3, .50)
    subjoint(wing+4, wing+3, wing+5, .50)
    pos[wing+6] = pos[wing+5] + .8*(pos[wing+5]-pos[wing+3])
    helper('Wing2b_'+side, wing+9, wing+5, .22)
    helper('Wing3a_'+side, wing+3, wing+8, .38)
    helper('Wing3b_'+side, aliases['Wing3a_'+side], wing+8, .55)
    for k,name in [(0,'Thigh'),(2,'Shin'),(4,'Foot')]:
        anchor(leg+k, name+'_'+side)
    subjoint(leg+1,leg,leg+2,.5)
    subjoint(leg+3,leg+2,leg+4,.5)
    pos[leg+5:leg+18] = pos[leg+4] + (ref[leg+5:leg+18,:3,3] - ref[leg+4,:3,3]) * .0032
assert set(aliases) == {names[j] for j in old.joints}
# The extra target membrane rays follow adjacent native spars, with their own approved pivots.
fit = np.tile(np.eye(4), (len(pos),1,1))
fit[:80,:3,:3] = ref_rot.as_matrix()
fit[:,:3,3] = pos
for i,(a,b,f) in helpers.items():
    fit[i,:3,:3] = fit[a,:3,:3]
n = len(pos)
par = np.array(parent)
def local(world):
    out = world.copy()
    out[1:] = np.linalg.inv(world[par[1:]]) @ world[1:]
    return out

bind = local(fit)
bindq = R.from_matrix(bind[:,:3,:3])
labels = {i:name for name,i in aliases.items()}
nodes = []
for i in range(n):
    node = {'name':labels.get(i,donor_names[i] if i<80 else ''), 'rotation':bindq[i].as_quat().tolist(),
            'translation':bind[i,:3,3].tolist()}
    if i < 80:
        node['extras'] = {'mm9_joint':donor_names[i]}
    kids = np.flatnonzero(par==i).tolist()
    if kids: node['children'] = kids
    nodes.append(node)
nodes += [{'name':'Wyvern', 'skin':0, 'mesh':0}, {'name':'Wyvern_Rig', 'children':[0,n]}]
joints = [aliases[names[i]] for i in old.joints]
joints += [i for i in range(n) if i not in joints]
# Preserve the accepted contact shape under the fitted skeleton at the end of landing.
old_indices = np.array([names.index(name) for name in aliases])
owner = np.argmin(np.linalg.norm(pos[:,None]-old_world[old_indices,:3,3],axis=2),axis=1)
owner = old_indices[owner]
for name,i in aliases.items(): owner[i] = names.index(name)
dead = (old_dead @ np.linalg.inv(old_world))[owner] @ fit
# Keep the yaw of the native touchdown when settling the approved folded wings onto the ground.
landing = DONOR.world(DONOR.sample('falldown1', .8))
axis = landing[57,:3,3] - landing[8,:3,3]
old_axis = dead[57,:3,3] - dead[8,:3,3]
yaw = np.arctan2(axis[0],axis[2]) - np.arctan2(old_axis[0],old_axis[2])
turn = np.eye(4)
turn[:3,:3] = R.from_euler('y',yaw).as_matrix()
pivot = dead[1,:3,3]
turn[:3,3] = pivot - turn[:3,:3]@pivot
dead = turn @ dead
dead[0] = fit[0]
deadlocal = local(dead)

def smooth(t):
    x = np.clip(t,0,1)
    return x*x*(3-2*x)

def mixq(a,b,f):
    return a * R.from_rotvec((a.inv()*b).as_rotvec()*np.asarray(f).reshape(-1,1))

def continuous(q):
    q = q.copy()
    for i in range(1,len(q)):
        q[i] *= np.where(np.sum(q[i-1]*q[i],axis=-1,keepdims=True)<0,-1.,1.)
    return q

# Independently retime wind-up and recovery, placing the native 533 ms bite on the bound impact.
def take(clip):
    ts = np.array(DONOR.clip_times(clip))
    sample = [DONOR.sample(clip,t) for t in ts]
    q = continuous(np.array([[s.get(i,DONOR.rest[i])[1] for i in range(80)] for s in sample]))
    t = np.array([[s.get(i,DONOR.rest[i])[0] for i in range(80)] for s in sample])
    return PchipInterpolator(ts,q), PchipInterpolator(ts,t)

sources = {c:take(c) for c in ['fly','HattackAir1','winceair1','dieair1','fall1','falldown1']}
qref = bindq[:80]
tref = sources['fly'][1](0)
gains = np.ones(80)
# The target has a broader wing fan, shorter lower legs and a shorter articulated jaw.
gains[9:45] = .68
gains[[58,59]] = .68
for w in (60,70): gains[w+3:w+10] = .72

def pose(clip,t):
    qf,tf = sources[clip]
    rel = mixq(qref, R.from_quat(qf(t)), gains)
    tr = bind[:,:3,3].copy()
    tr[:2] += (tf(t)[:2]-tref[:2])*.0045
    rots = list(rel)
    global_rot = []
    for i in range(n):
        if i in helpers:
            a,b,f = helpers[i]
            da = global_rot[a]*R.from_matrix(fit[a,:3,:3]).inv()
            db = global_rot[b]*R.from_matrix(fit[b,:3,:3]).inv()
            desired = mixq(da,db,f)[0]*R.from_matrix(fit[i,:3,:3])
            rots.append(global_rot[a].inv()*desired)
        global_rot.append(global_rot[parent[i]]*rots[i] if i else rots[i])
    return R.concatenate(rots),tr

duration = {'Fly':1.,'Attack':1.125,'Hit':.875,'Death':.75,'Dead':1.}
timelines = {}
for role,d in duration.items():
    sample_times = np.linspace(0, d, round((120 if role == "Death" else 48) * d) + 1)
    if role == 'Attack':
        sample_times = np.append(sample_times, 5 / 6)
    # glTF stores float32 times. Its contact key can coincide with a regular sample after rounding.
    keys = np.unique(sample_times.astype(np.float32)).astype(float)
    if role=='Dead': keys=np.array([0.,1.])
    qs,ts = [],[]
    for t in keys:
        v=t/d
        if role=='Dead':
            rot,tr=R.from_matrix(deadlocal[:,:3,:3]),deadlocal[:,:3,3].copy()
        else:
            if role=='Fly': c,s='fly',v*.7
            elif role=='Attack': c,s='HattackAir1',np.interp(t,[0,5/6,d],[0,.533,.8])
            elif role=='Hit': c,s='winceair1',v*.7
            else:
                tt=v*2.1
                c,s=('dieair1',tt) if tt<=.7 else ('fall1',tt-.7) if tt<=1.3 else ('falldown1',tt-1.3)
            rot,tr=pose(c,s)
            # All three actions enter from the same flight phase and living actions recover into it.
            edge = smooth(t/.12) if role=='Death' else min(smooth(t/.12),smooth((d-t)/.10))
            if role in ('Attack','Hit','Death') and edge<1:
                rot=mixq(bindq,rot,edge)
                tr=bind[:,:3,3]+(tr-bind[:,:3,3])*edge
            if role=='Death':
                land=smooth((v-.52)/.48)
                rot=mixq(rot,R.from_matrix(deadlocal[:,:3,:3]),land)
                tr=tr*(1-land)+deadlocal[:,:3,3]*land
        qs.append(rot.as_quat());ts.append(tr)
    if role=='Fly':
        qs[-1], ts[-1] = qs[0].copy(), ts[0].copy()
    timelines[role]=[keys,continuous(np.array(qs)),np.array(ts)]

# Solve a single clearance for living clips. The native wingbeat never pumps the root to clear the ground.
prim = old.primitives[0]
weighted = prim['weights']
palette_j = np.array(joints)[prim['joints']]
verts = np.c_[prim['positions'], np.ones(len(weighted))]
inv = np.linalg.inv(fit)
def lowest(qs,ts):
    result=[]
    for q,t in zip(qs,ts):
        mats=np.tile(np.eye(4),(n,1,1))
        mats[:,:3,:3]=R.from_quat(q).as_matrix()
        mats[:,:3,3]=t
        for i in range(1,n): mats[i]=mats[parent[i]]@mats[i]
        yp=(mats@inv)[:,1,:]
        height=np.einsum('vk,vkj,vj->v',weighted,yp[palette_j],verts)
        result.append(height.min())
    return np.array(result)

clearance=.002-min(lowest(q,t).min() for k,(_,q,t) in timelines.items() if k in ('Fly','Attack','Hit'))
for role,(keys,qs,ts) in timelines.items():
    if role in ('Fly','Attack','Hit'):
        ts[:,0,1]+=clearance
    elif role=='Death':
        ts[:,0,1]+=clearance*(1-smooth((keys/.75-.52)/.48))
        # Smooth the landing clearance envelope over neighbouring keys during the tumbling descent.
        low=lowest(qs,ts)
        deficit=np.maximum(.0005-low,0)
        x=np.arange(len(keys))
        lift=np.max(deficit[:,None]*np.exp(-.5*((x[:,None]-x)/4)**2),axis=0)
        settle=smooth((keys/.75-.72)/.28)
        lift=lift*(1-settle)+deficit*settle
        ts[:,0,1]+=lift
    print(role,'minY',lowest(qs,ts).min())
print('constant flight clearance',clearance)
for stem in ['mm7_m434','mm8_m560']:
    g=Glb(P/f'work/before_rework/{stem}.glb')
    d=g.json
    d['nodes']=copy.deepcopy(nodes)
    d['scenes'][0]['nodes']=[n+1]
    d['skins']=[{'name':'Wyvern_Rig','skeleton':0,'joints':joints,
                 'inverseBindMatrices':g.append_accessor(inv[joints].transpose(0,2,1).reshape(-1,16),'MAT4')}]
    d['animations']=[]
    for role,(times,qs,ts) in timelines.items():
        ti=g.append_accessor(times,'SCALAR')
        anim={'name':role,'channels':[],'samplers':[]}
        for i in range(n):
            for channel,values,rest in [('rotation',qs[:,i],bindq[i].as_quat()),('translation',ts[:,i],bind[i,:3,3])]:
                if channel=='rotation' and np.dot(values[0],rest)<0: values=-values
                if np.max(np.abs(values-rest))<1e-6: continue
                si=len(anim['samplers'])
                idx=g.append_accessor(values,'VEC4' if channel=='rotation' else 'VEC3')
                anim['samplers'].append({'input':ti,'output':idx,'interpolation':'LINEAR'})
                anim['channels'].append({'target':{'node':i,'path':channel},'sampler':si})
        d['animations'].append(anim)
    g.bin=Writer(d,g.bin).compact()
    g.write(P/f'work/{stem}_rig.glb')

