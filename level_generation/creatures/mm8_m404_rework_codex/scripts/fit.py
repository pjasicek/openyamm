"""Fit mirrored LoMM frames to the native pivots. Transfer sampled native TRS in the new parent/child frames."""
from common import *
import convert_abc_model as abc
from scipy.interpolate import CubicSpline
from merge_head_material import compact, append_accessor

donor=abc.read_abc(ROOT/'work/LoMM_LIZARDWARRIOR.abc')
donor_ids={n.name:n.index for n in donor.nodes}
assert len(donor.nodes)==61
mirror=np.diag([-1.,1.,1.])
def frame(name):
    matrix=donor.nodes[donor_ids[name]].bind_matrix[:3,:3]
    return R.from_matrix(mirror@matrix@mirror).as_matrix()

g=Glb(ROOT/'work/painted.glb')
m=Model(g)
doc=g.json
nodes=doc['nodes']
ids={n['name']:i for i,n in enumerate(nodes)}
rest=m.world({})
skin=doc['skins'][0]
old_joints=list(m.joints)
world={i:w.copy() for i,w in enumerate(rest)}
parent=dict(enumerate(m.parent))
source={}
def adopt(native,name,preserve_axes=False):
    i=ids[native]
    source[native]=name
    if not preserve_axes: world[i][:3,:3]=frame(name)
for native,name,keep in [('B_Pelvis','Bip01 Pelvis',True),('B_Spine','Bip01 Spine',True),
                         ('B_Spine1','Bip01 Spine1',False),('B_Spine2','Bip01 Spine3',False),
                         ('B_Neck','Xneckpiv',True),('B_Head','Xheadpiv',True),('B_Loincloth','Xskirtpiv',True)]:
    adopt(native,name,keep)
for k,j in enumerate([0,2,4,6]):
    adopt('Tail'+str(j),'Bip01 Tail'+(str(k) if k else ''))
for side in ('L','R'):
    for nat,raw in [('Thigh','Thigh'),('Calf','Calf'),('Foot','Foot'),('Toe0','Toe2'),('Clavicle','Clavicle'),
                    ('UpperArm','UpperArm'),('Forearm','Forearm'),('Hand','Hand')]:
        adopt(f'B_{side}_{nat}',f'Bip01 {side} {raw}',nat in ['Hand','Foot','Toe0'])
def insert(name,donor_name,base,position,child=None):
    i=len(nodes); ids[name]=i;nodes.append(dict(name=name));world[i]=np.eye(4)
    world[i][:3,3]=position;world[i][:3,:3]=frame(donor_name);parent[i]=ids[base]
    if child:parent[ids[child]]=i
    skin['joints'].append(i); source[name]=donor_name
def between(a,b,u):
    return rest[ids[a],:3,3]*(1-u)+rest[ids[b],:3,3]*u
insert('Neck_A','XneckA','B_Neck',between('B_Neck','B_Head',.34),'B_Head')
insert('Neck_B','XneckB','Neck_A',between('B_Neck','B_Head',.7),'B_Head')
insert('Jaw','Xjawpiv','B_Head',[-.009,1.671,-.058])
for s in ('L','R'):
    a,b=f'B_{s}_Calf',f'B_{s}_Foot'
    insert(f'{s}_HorseLink',f'Bip01 {s} HorseLink',a,between(a,b,.72),b)
for n in nodes:n.pop('children',None)
for i,pi in parent.items():
    if pi>=0:nodes[pi].setdefault('children',[]).append(i)
def rotation(a):return R.from_matrix(a[:3,:3])
pre={};post={}
for i in list(m.joints)[:len(old_joints)]+list(range(len(rest),len(nodes))):
    pi=parent[i]; local=np.linalg.inv(world[pi])@world[i]
    nodes[i].update(translation=local[:3,3].tolist(),rotation=rotation(local).as_quat().tolist())
    if i<len(rest):
        pre[i]=np.linalg.inv(world[pi])@rest[m.parent[i]]
        post[i]=np.linalg.inv(rest[i])@world[i]
    else:nodes[i]['scale']=[1,1,1]
# Preserve the literal runtime socket track and native hand basis (including the drop).
original=Glb(BODY)
nodes[ids['Socket_Sword']]=original.json['nodes'][ids['Socket_Sword']].copy()
ib=[]
for j,i in enumerate(skin['joints']):
    ib.append(np.linalg.inv(world[i])@(rest[i]@m.inverse_binds[j] if j<len(old_joints) else np.eye(4)))
skin['inverseBindMatrices']=g.append_accessor(np.array(ib).transpose(0,2,1).reshape(-1,16),'MAT4')
# Adding the same bind-space displacement on either side of SLERP commutes with interpolation.
for a in doc['animations']:
    for c in a['channels']:
        i=c['target']['node']; path=c['target']['path']
        if i not in pre or i==ids['Socket_Sword'] or path=='scale':continue
        sampler=a['samplers'][c['sampler']]
        arr=g.accessor(sampler['output'])
        if path=='rotation':
            vals=(rotation(pre[i])*R.from_quat(arr)*rotation(post[i])).as_quat()
            vals[1:]*=np.cumprod(np.where((vals[:-1]*vals[1:]).sum(1)<0,-1.,1.))[:,None]
        else:
            vals=arr@pre[i][:3,:3].T+pre[i][:3,3]
        # An animation may reuse a sampler across nodes. Keep each transformed channel independent.
        c['sampler']=len(a['samplers'])
        a['samplers'].append(dict(sampler,output=g.append_accessor(vals,'VEC4' if path=='rotation' else 'VEC3')))
# Split the existing influences only on the fitted anatomical structures. Native claws stay on their original chains.
joint={nodes[i]['name']:j for j,i in enumerate(skin['joints'])}
def smooth(x):
    v=np.clip(x,0,1);return v*v*(3-2*v)
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        at=pr['attributes']; xyz=g.accessor(at['POSITION']);js=g.accessor(at['JOINTS_0']).astype(int);ws=g.accessor(at['WEIGHTS_0'])
        dense=np.zeros((len(js),len(joint)));np.add.at(dense,(np.arange(len(js))[:,None],js),ws)
        x,y,z=xyz.T
        def split(src,dst,fraction):
            q=dense[:,joint[src]]*fraction
            dense[:,joint[src]]-=q;dense[:,joint[dst]]+=q
        jawline=1.685-.17*(z+.045)
        split('B_Head','Jaw',smooth((z+.07)/.06)*smooth((jawline-y)/.016))
        original_neck=dense[:,joint['B_Neck']].copy()
        t=smooth((y-1.54)/.09)
        dense[:,joint['Neck_A']]+=original_neck*2*t*(1-t)
        dense[:,joint['Neck_B']]+=original_neck*t*t
        dense[:,joint['B_Neck']]=original_neck*(1-t)**2
        for s in ('L','R'):split(f'B_{s}_Calf',f'{s}_HorseLink',smooth((.39-y)/.18))
        # Fold overflow split influences into their original chain. Preserve native motion on high-valence seams.
        js2=np.argsort(-dense,axis=1,kind='stable')[:,:4]
        ws2=np.take_along_axis(dense,js2,axis=1)
        overflow=ws2.sum(1)<.99999
        js2[overflow]=js[overflow];ws2[overflow]=ws[overflow]
        at['JOINTS_0']=append_accessor(doc,g.bin,js2.astype('uint8'),dict(type='VEC4',componentType=5121),34962)
        at['WEIGHTS_0']=g.append_accessor(ws2/ws2.sum(1)[:,None],'VEC4')
# Fidget2 is the closed-mouth look-around. Fidget1 throws the jaw ~48 degrees; fidget3 turns the neck ~101.
# Extract local motion relative to the first donor key, mirror its axial rotations, ease once at each end.
for role,clip,gains in [('Fidget','fidget2',{'Neck_A':.43,'Neck_B':.43,'Jaw':.32}),
                        ('Hit','wince1',{'Neck_A':.18,'Neck_B':.18,'Jaw':.11}),
                        ('Standing','stand',{'Jaw':.2})]:
    a=next(a for a in doc['animations'] if a['name']==role)
    anim=next(a for a in donor.animations if a.name==clip)
    tt=np.array([k.time_ms for k in anim.keyframes],float);tt/=tt[-1]
    duration=max(m.clip_times(role))
    times=np.linspace(0,duration,int(np.ceil(duration*60))+1);u=times/duration
    times_acc=g.append_accessor(times,'SCALAR')
    for name,gain in gains.items():
        i=ids[name]; j=donor_ids[source[name]]
        rots=R.from_quat([t.rotation for t in anim.node_transforms[j]])
        rv=(rots[0].inv()*rots).as_rotvec()@(-mirror)
        # Match the first pose at the seam even for a non-looping source take.
        rv-=tt[:,None]*rv[-1]
        q=CubicSpline(tt,rv,bc_type='clamped')(u)*gain
        if role=='Hit':q*=smooth((times-.06)/.035)[:,None]
        vals=(R.from_quat(nodes[i]['rotation'])*R.from_rotvec(q)).as_quat()
        a['channels'].append(dict(target=dict(node=i,path='rotation'),sampler=len(a['samplers'])))
        a['samplers'].append(dict(input=times_acc,output=g.append_accessor(vals,'VEC4'),interpolation='LINEAR'))
    if role in ('Fidget','Hit'):
        for c in a['channels']:
            i=c['target']['node']
            if i not in (ids['B_Head'],ids['B_Neck']) or c['target']['path']!='rotation':continue
            samp=a['samplers'][c['sampler']];rots=R.from_quat(g.accessor(samp['output']))
            weight=.19 if role=='Fidget' else 1-.52*smooth((g.accessor(samp['input'])-.06)/.035)
            samp['output']=g.append_accessor((rots[0]*R.from_rotvec((rots[0].inv()*rots).as_rotvec()*weight)).as_quat(),'VEC4')
# Discard samplers superseded by the frame conversion and pack referenced data only.
for a in doc['animations']:
    used=sorted({c['sampler'] for c in a['channels']});remap={s:i for i,s in enumerate(used)}
    a['samplers']=[a['samplers'][s] for s in used]
    for c in a['channels']:c['sampler']=remap[c['sampler']]
g.json,g.bin=compact(doc,g.bin)
g.write(EXPORT)
save(ROOT/'review/fit.json',dict(donor='LoMM_LIZARDWARRIOR.abc',mapping={n:dict(donor=d,pivot=world[ids[n]][:3,3]) for n,d in source.items()}))
