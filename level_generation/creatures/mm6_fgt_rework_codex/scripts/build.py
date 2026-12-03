"""Fit Highwayman's true-handed joint frames to the backed-up skin, including its accessory and twist joints."""
from common import *
from glb_pose import slerp
from scipy.interpolate import PchipInterpolator
import json
sys.path.insert(0,str(ROOT.parents[2]/'tools'))
from merge_head_material import compact

g=Glb(ROOT/'work/painted.glb'); m=Model(Glb(BODY)); d=Model(Glb(DONOR))
n=names(m.glb); dn=names(d.glb); old=m.world({}); dw=d.world({}); nodes=g.json['nodes']
joints=g.json['skins'][0]['joints']; original=list(joints)
mapped={k.replace('B_','Bip01 ',1).replace('_',' '):i for k,i in n.items() if k.startswith('B_') and 'Finger' not in k and 'Twist' not in k}
for k,i in n.items():
    if k.startswith('B_'): nodes[i]['name']=k.replace('B_','Bip01 ',1).replace('_',' ')
for k in ('Bip01 Spine3','Scene Root'):
    mapped[k]=len(nodes); nodes.append({'name':k});joints.append(mapped[k])
parents=list(m.parent)+[-1,-1]
for k,i in mapped.items():
    pi=d.parent[dn[k]]
    parents[i]=mapped[d.glb.json['nodes'][pi]['name']] if pi>=0 else n['Rig']
for side in 'LR': parents[mapped[f'Bip01 {side} Clavicle']]=mapped['Bip01 Spine3']
for node in nodes: node.pop('children',None)
for i,parent in enumerate(parents):
    if parent>=0: nodes[parent].setdefault('children',[]).append(i)
bind=np.concatenate([old,np.repeat(np.eye(4)[None],2,axis=0)])
chest=n['B_Spine2'];neck=n['B_Neck'];upper=mapped['Bip01 Spine3'];root=mapped['Scene Root']
bind[upper,:3,3]=(old[chest,:3,3]+old[neck,:3,3])*.5
for k,i in mapped.items(): bind[i,:3,:3]=dw[dn[k],:3,:3]
for side in 'LR':
    for start,end in [('Clavicle','UpperArm'),('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0')]:
        a,b=[f'Bip01 {side} {x}' for x in (start,end)]
        bind[mapped[a],:3,:3]=swing(dw[dn[b],:3,3]-dw[dn[a],:3,3],bind[mapped[b],:3,3]-bind[mapped[a],:3,3])@dw[dn[a],:3,:3]
    a=mapped[f'Bip01 {side} Hand']; source=dn[f'Bip01 {side} Hand']
    if side=='R':
        socket=n['Mace']; ds=dw[dn['Ybasesword']]
        align=basis(old[socket,:3,1],old[socket,:3,3]-old[a,:3,3])@basis(ds[:3,1],ds[:3,3]-dw[source,:3,3]).T
    else:
        align=swing(dw[dn['Bip01 L Finger1'],:3,3]-dw[source,:3,3],old[n['B_L_Finger2'],:3,3]-old[a,:3,3])
    bind[a,:3,:3]=align@dw[source,:3,:3]
for i,node in enumerate(nodes):
    if i in joints: trs(node,np.linalg.solve(bind[parents[i]],bind[i]))
g.json['skins'][0]['inverseBindMatrices']=g.append_accessor(np.linalg.inv(bind[joints]).transpose(0,2,1).reshape(-1,16),'MAT4')
g.json['animations']=[]; fitted=Model(g)
assert np.max(abs(fitted.world({})[joints]@fitted.inverse_binds-np.eye(4)))<1e-5
rebase=np.linalg.inv(old)@bind[:len(old)]; stand=m.world(m.sample('Standing',0)); dstand=d.world(d.sample('stand',0))
def blend(a,b,f):
    return Rotation.from_quat(slerp(Rotation.from_matrix(a).as_quat(),Rotation.from_matrix(b).as_quat(),f)).as_matrix()
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def pose_old(w):
    result=bind.copy();result[:len(old)]=w@rebase
    result[upper]=w[chest]@np.linalg.solve(old[chest],bind[upper]);return result
def local_of(w):
    a=np.linalg.inv(w[parents])@w
    return {i:[a[i,:3,3].copy(),Rotation.from_matrix(a[i,:3,:3]).as_quat(),np.ones(3)] for i in joints}
standing=pose_old(stand)
def arm_rotation(loc,i,rot):
    w=fitted.world(loc);loc[i][1]=Rotation.from_matrix(w[parents[i],:3,:3].T@rot).as_quat()
def aim(loc,i,j,ray,amt):
    w=fitted.world(loc);a=w[j,:3,3]-w[i,:3,3]
    delta=swing(a,ray)
    arm_rotation(loc,i,Rotation.from_rotvec(amt*Rotation.from_matrix(delta).as_rotvec()).as_matrix()@w[i,:3,:3])
def channel(anim,i,path,data,times):
    values=np.asarray(data).copy()
    if path=='rotation':
        values=unit(values)
        for t in range(1,len(values)):
            if values[t-1]@values[t]<0:values[t]*=-1
        if values[0]@nodes[i]['rotation']<0:values*=-1
    if np.max(abs(values-nodes[i][path]))<1e-6:return
    if np.max(abs(values-values[0]))<1e-6:values=values[[0,-1]];times=times[[0,-1]]
    key=times.tobytes()
    if key not in ticks:ticks[key]=g.append_accessor(times,'SCALAR')
    anim['channels'].append({'sampler':len(anim['samplers']),'target':dict(node=i,path=path)})
    anim['samplers'].append(dict(input=ticks[key],output=g.append_accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
# Hattack3's right-hand effect is at .300; its .450 event is the offhand attack. Stretch just the anticipation.
warp=PchipInterpolator([0,.27,.68,.853,1.02,1.34],[0,.055,.20,.30,.367,.9])
for c in m.clips:
    duration=max(m.clip_times(c)); target={'Hit':.75,'Death':.625,'Attack':1.34}.get(c,duration)
    times=np.unique(np.r_[np.linspace(0,target,round(target*48)+1),np.asarray(m.clip_times(c))/duration*target, .853 if c=='Attack' else 0])
    # Discard float32-equivalent ticks before writing the shared sampler.
    times=np.asarray(sorted(set(times.astype('float32'))),float)
    poses=[]
    for t in times:
        phase=np.clip(t/target,0,1); oldt=phase*duration
        loc=local_of(pose_old(m.world(m.sample(c,oldt))))
        if c in ('Attack','Hit'):
            atk=c=='Attack'; sec=float(warp(min(t,target))) if atk else phase*.9
            dc='Hattack3' if atk else 'wince1'; w=d.world(d.sample(dc,sec))
            weight=smooth(t/.17)*smooth((target-t)/(.26 if atk else .15))
            # The forward step and weight transfer are the fighter's. The torso, elbow and reach take the rogue's strike.
            ref=local_of(standing)
            for k in ('Bip01 Spine','Bip01 Spine1','Bip01 Spine2','Bip01 Spine3','Bip01 Neck','Bip01 Head'):
                i=mapped[k];j=dn[k];parent=d.parent[j]
                q0=dstand[parent,:3,:3].T@dstand[j,:3,:3]; q=w[parent,:3,:3].T@w[j,:3,:3]
                desired=Rotation.from_quat(ref[i][1]).as_matrix()@q0.T@q
                loc[i][1]=Rotation.from_matrix(blend(Rotation.from_quat(ref[i][1]).as_matrix(),desired,weight*(.92 if atk else .72))).as_quat()
            # Preserve the measured free-hand guard. The donor's left-hand dagger strike is absent.
            for side in 'LR':
                for part in ('Clavicle','UpperArm','Forearm','Hand','UpperArmTwist','ForearmTwist'):
                    i=n['B_'+side+'_'+part]; loc[i][1]=ref[i][1].copy()
                if atk and side=='R':
                    for a,b in [('UpperArm','Forearm'),('Forearm','Hand')]:
                        k,j=[f'Bip01 R {v}' for v in (a,b)]
                        ray=w[dn[j],:3,3]-w[dn[k],:3,3]
                        aim(loc,mapped[k],mapped[j],ray,weight)
                    # Preserve the closed glove/socket. Carry the head of the heavier mace through the front, then check it.
                    cur=fitted.world(loc);s=n['Mace'];i=n['B_R_Hand']
                    desired=w[dn['Ybasesword'],:3,1].copy()
                    desired[2]=max(desired[2],.30);desired[1]+= .22
                    delta=swing(cur[s,:3,1],desired)
                    arm_rotation(loc,i,Rotation.from_rotvec(Rotation.from_matrix(delta).as_rotvec()*.72*weight).as_matrix()@cur[i,:3,:3])
            # Ground the support boot through the weight transfer.
            cur=fitted.world(loc);p=fitted.skinned_positions(cur)[0][0]
            loc[root][0][1]-=p[:,1].min()
        if c in ('Standing','Fidget','Attack','Hit'):
            # The relaxed glove must swing outside the left-hip sheath even when the fighter crouches.
            w=fitted.world(loc); shoulder,hand=[n['B_L_'+name] for name in ('UpperArm','Hand')]
            lateral=unit(w[shoulder,:3,3]-w[n['B_R_UpperArm'],:3,3])
            ray=w[hand,:3,3]-w[shoulder,:3,3]
            extra=.032 if c!='Attack' else .032+.12*np.sin(np.pi*phase)**.7
            arm_rotation(loc,shoulder,swing(ray,ray+extra*lateral)@w[shoulder,:3,:3])
        if c=='Hit':
            w=fitted.world(loc);arm=n['B_R_UpperArm'];hand=n['B_R_Hand'];ray=w[hand,:3,3]-w[arm,:3,3]
            lateral=unit(w[arm,:3,3]-w[n['B_L_UpperArm'],:3,3])
            arm_rotation(loc,arm,swing(ray,ray+.058*np.sin(np.pi*phase)**.65*lateral)@w[arm,:3,:3])
        if c=='Attack':
            i=n['B_R_Hand']; restrot=Rotation.from_quat(fitted.rest[i][1])
            delta=(restrot.inv()*Rotation.from_quat(loc[i][1])).as_rotvec();mag=np.linalg.norm(delta)
            if mag>np.radians(49):
                limit=np.radians(49)+np.radians(9)*np.tanh((mag-np.radians(49))/np.radians(9))
                loc[i][1]=(restrot*Rotation.from_rotvec(delta*(limit/mag))).as_quat()
        poses.append(loc)
    anim={'name':c,'channels':[],'samplers':[]};ticks={}
    for i in joints:
        for idx,path in enumerate(('translation','rotation')):channel(anim,i,path,[p[i][idx] for p in poses],times)
    g.json['animations'].append(anim)
    print(c,len(times),flush=True)
g.json,g.bin=compact(g.json,g.bin);g.write(ROOT/'work/before-gait.glb')
