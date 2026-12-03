"""Fit the archived Goblin core in MM7 joint space, with the original five-finger branches and attachment."""
from common import *
from merge_head_material import compact
from scipy.spatial.transform import Slerp
import shutil
from gait import gait,GAITS
from arms import adjust
g=Glb(BODY);old=Model(Glb(BODY));control=gg.Glb(BODY);d=Model(Glb(DONOR))
nodes=g.json['nodes']; names=[n['name'] for n in nodes]; ix={n:i for i,n in enumerate(names)}
dn={n['name']:i for i,n in enumerate(d.glb.json['nodes'])}
drest=d.world({});rest=old.world({})
mapped={i:dn['Bip01 '+n[2:].replace('_',' ')] for i,n in enumerate(names) if n.startswith('B_') and 'Finger' not in n and 'Twist' not in n}
assert rest[ix['B_R_Hand'],0,3]<0<rest[ix['B_L_Hand'],0,3] and drest[dn['RHand1'],0,3]<0<drest[dn['LHand1'],0,3]
assert old.parent[ix['Sword']]==ix['B_R_Hand']
parents=list(old.parent)
for name in ['Scene Root','goblin main dummy','Bip01']:
    i=len(nodes);nodes.append({'name':name});names.append(name);ix[name]=i;mapped[i]=dn[name];parents.append(-1)
reverse={j:i for i,j in mapped.items()}
for i,j in mapped.items():parents[i]=reverse.get(d.parent[j],ix['Rig'])
bind=np.concatenate([rest,np.repeat(np.eye(4)[None],3,axis=0)])
for i,j in mapped.items():
    bind[i,:3,:3]=drest[j,:3,:3]
for side in 'LR':
    for start,end in [('Clavicle','UpperArm'),('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0'),('Hand','Finger2')]:
        i,k=[ix[f'B_{side}_{s}'] for s in (start,end)]
        j=mapped[i]; jj=mapped[k] if k in mapped else dn[f'Bip01 {side} Finger1']
        a=unit(drest[jj,:3,3]-drest[j,:3,3]);b=unit(rest[k,:3,3]-rest[i,:3,3])
        bind[i,:3,:3]=R.align_vectors([b],[a])[0].as_matrix()@drest[j,:3,:3]
for n in nodes:n.pop('children',None)
for i,parent in enumerate(parents):
    if parent<0:continue
    nodes[parent].setdefault('children',[]).append(i)
    if i in old.joints or i>=len(rest):
        v=np.linalg.solve(bind[parent],bind[i])
        nodes[i].update(translation=v[:3,3].tolist(),rotation=R.from_matrix(v[:3,:3]).as_quat().tolist())
        nodes[i].pop('scale',None)
g.json['skins'][0]['inverseBindMatrices']=g.append_accessor(np.linalg.inv(bind[old.joints]).transpose(0,2,1).reshape(-1,16),'MAT4')
g.json['animations']=[]
fit=Model(g);assert np.max(abs(fit.world({})[old.joints]@fit.inverse_binds-np.eye(4)))<1e-5
rebase=np.linalg.solve(rest,bind[:len(rest)])
donor_map={'Standing':('Stand',.24),'Hit':('Wince2',.52),'Fidget':('Fidget2',.55)}
def blend(a,b,f):
    qa=R.from_matrix(a);qb=R.from_matrix(b)
    return (qa*R.from_rotvec((qa.inv()*qb).as_rotvec()*np.asarray(f).reshape(-1,1))).as_matrix()
def write_channel(a,i,path,values,times):
    val=np.asarray(values).astype('f')
    if path=='rotation':
        val*=np.where(np.r_[False,np.sum(val[:-1]*val[1:],axis=1)<0].cumsum()%2,-1,1)[:,None]
        if val[0]@nodes[i]['rotation']<0:val*=-1
    if np.max(abs(val-nodes[i][path]))<2e-6:return
    if np.max(abs(val-val[0]))<2e-6:val=val[[0,-1]];times=times[[0,-1]]
    key=times.tobytes()
    if key not in ticks:ticks[key]=g.append_accessor(times,'SCALAR')
    a['channels'].append({'sampler':len(a['samplers']),'target':dict(node=i,path=path)})
    a['samplers'].append(dict(input=ticks[key],output=g.append_accessor(val,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
for c in old.clips:
    keys=old.clip_times(c);end=keys[-1]
    times=np.unique(np.r_[keys,np.linspace(0,end,int(np.ceil(end*60))+1)].astype('f'))
    w=world_at(control,c,times);ww=w.copy()
    if c=='Attack':
        # Engage the pelvis into the forward bend. Share thorax rotation progressively over the three lumbar pivots.
        pel,lo,mid,hi=[ix[n] for n in ('B_Pelvis','B_Spine','B_Spine1','B_Spine2')]
        delta=w[:,:,:3,:3]@rest[:,:3,:3].transpose(0,2,1)
        bend=(R.from_matrix(delta[:,pel]).inv()*R.from_matrix(delta[:,hi])).as_rotvec()
        f=np.clip((bend[:,0]-.08)/.37,0,1);f=f*f*(3-2*f)
        for i,k in [(pel,.37),(lo,.51),(mid,.78)]:
            progressive=(R.from_matrix(delta[:,pel])*R.from_rotvec(bend*k)).as_matrix()
            ww[:,i,:3,:3]=blend(delta[:,i],progressive,f)@rest[i,:3,:3]
    if c in donor_map:
        dc,amount=donor_map[c];phase=times/end;dd=max(d.clip_times(dc))
        dw=np.array([d.world(d.sample(dc,t*dd)) for t in phase]);start=dw[0]
        # Donor torso/gaze response over the accepted load-bearing stance. Leave recoil endpoints continuous.
        ease=np.sin(np.pi*phase)**2
        for n in ['B_Spine1','B_Spine2','B_Neck','B_Head','B_L_Clavicle','B_L_UpperArm','B_L_Forearm','B_L_Hand']:
            i=ix[n];j=mapped[i]
            desired=dw[:,j,:3,:3]@start[j,:3,:3].T@w[0,i,:3,:3]
            ww[:,i,:3,:3]=blend(w[:,i,:3,:3],desired,amount*ease)
        # Reconstruct the chain so the wrist, grafted fingers, and held sword travel with their parent.
        for i in old.order:
            par=old.parent[i]
            if par<0:continue
            local=np.linalg.solve(w[:,par],w[:,i])
            actual=ww[:,par]@local
            ww[:,i,:3,3]=actual[:,:3,3]
            if names[i] not in ('B_Spine1','B_Spine2','B_Neck','B_Head','B_L_Clavicle','B_L_UpperArm','B_L_Forearm','B_L_Hand'):
                ww[:,i,:3,:3]=actual[:,:3,:3]
    if c in GAITS:ww=gait(c,times,ww,old,ix,d,dn)
    # Leave the actual 1.1 s swipe intact: place resting soles by moving the soles, not the striking wrist.
    if c in ('Attack','Standing','Hit','Fidget'):
        mesh=old.primitives[0];ids=np.array(old.joints)[mesh['joints']]
        for side in 'LR':
            foot,toe=[ix[f'B_{side}_{part}'] for part in ('Foot','Toe0')]
            support=(mesh['weights']*np.isin(ids,[foot,toe])).sum(1)>.50
            js=mesh['joints'][support];weights=mesh['weights'][support]
            co=np.c_[mesh['positions'][support],np.ones(sum(support))]
            palette=ww[:,old.joints]@old.inverse_binds
            heights=sum(np.einsum('tvi,vi->tv',palette[:,js[:,j],1,:],co)*weights[:,j] for j in range(4)).min(1)
            offset=-np.minimum(heights,.0)
            for i in [foot,toe]:ww[:,i,1,3]+=offset
    ww=adjust(c,times,ww,old,ix)
    rebased=ww@rebase
    full=np.concatenate([rebased,np.broadcast_to(bind[len(rest):],(len(times),3,4,4))],axis=1)
    local=np.linalg.solve(full[:,parents],full)
    anim={'name':c,'channels':[],'samplers':[]};ticks={}
    for i in old.joints:
        write_channel(anim,i,'translation',local[:,i,:3,3],times)
        write_channel(anim,i,'rotation',R.from_matrix(local[:,i,:3,:3]).as_quat(),times)
    g.json['animations'].append(anim)
g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin)
g.write(EXPORT);shutil.copyfile(SWORD,ROOT/'export'/SWORD.name)
save(ROOT/'review/fit.json',dict(donor=sha(DONOR),abc=sha(ROOT/'work/LoMM_GOBLIN.abc'),source=sha(BODY),candidate=sha(EXPORT),parents={names[i]:names[parents[i]] for i in mapped},weighted_digits=[x for x in names if 'Finger' in x]))
