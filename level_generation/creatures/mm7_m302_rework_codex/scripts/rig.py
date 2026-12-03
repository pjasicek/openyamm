"""Fit the reflected ABC frames to the reviewed skin landmarks; graft the two original articulated hands."""
import argparse, hashlib, json, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import yaml

P=Path(__file__).resolve().parents[1]
C=P.parent
R=C.parents[1]
sys.path.insert(0,str(C/'claude_shared/floor'))
from glb_pose import Glb, Model

donor_dir=C/'mm9_peasantdm1_claude/source/mm9_lib'
sidecar=yaml.safe_load((donor_dir/'pmaledwarf.model.yml').read_text())
assert hashlib.sha256((R/sidecar['source']['path']).read_bytes()).hexdigest()==sidecar['source']['sha256']
d=Model(Glb(donor_dir/'pmaledwarf.glb'))
g=Glb(P/'work/repacked.glb')
old=Model(g)
nodes=g.json['nodes']
names=[n['name'] for n in nodes]
dn=[n['name'] for n in d.glb.json['nodes']]
def rot(m): return Rotation.from_matrix(m[...,:3,:3]).as_matrix()
def gain(m,k): return Rotation.from_rotvec(Rotation.from_matrix(m).as_rotvec()*k).as_matrix()
def align(a,b):
    a=a/np.linalg.norm(a,axis=1)[:,None]; b=b/np.linalg.norm(b,axis=1)[:,None]
    cross=np.cross(a,b)
    return Rotation.from_rotvec(cross*(np.arctan2(np.linalg.norm(cross,axis=1),(a*b).sum(1))/
        np.maximum(1e-10,np.linalg.norm(cross,axis=1)))[:,None]).as_matrix()
def unit_quats(m):
    q=Rotation.from_matrix(m).as_quat()
    for i in range(1,len(q)):
        if q[i-1]@q[i]<0: q[i]*=-1
    return q
mirror=np.diag([-1.,1.,1.,1.])
def reflected(w): return mirror@w@mirror

before=old.world({})
stand=old.world(old.sample('Standing',0))
beard_touch=old.world(old.sample('Fidget',.25*max(old.clip_times('Fidget'))))
# Separate the MM9 shoulder/neck parent from the runtime look node so turning the head keeps both arms planted.
girdle=len(nodes)
nodes.append({'name':'B_ShoulderGirdle'})
names.append('B_ShoulderGirdle')
before=np.concatenate([before,before[[30]]])
stand=np.concatenate([stand,stand[[30]]])
# The approved cap is rigid on the head. Give its hanging tail the dwarf donor's hair helper.
head=names.index('B_Head')
tail=len(nodes)
nodes.append({'name':'B_CapTail','extras':{'mm9_joint':'Bip01 Ponytail1'}})
nodes[head].setdefault('children',[]).append(tail)
names.append('B_CapTail')
pivot=np.eye(4);pivot[:3,3]=[-.014,1.295,-.045]
before=np.concatenate([before,pivot[None]])
stand=np.concatenate([stand,(stand[head]@np.linalg.inv(before[head])@pivot)[None]])
skin=g.json['skins'][0]
head_slot=skin['joints'].index(head);tail_slot=len(skin['joints'])
skin['joints'].append(tail)
for mesh in g.json['meshes']:
    a=mesh['primitives'][0]['attributes']
    v=g.accessor(a['POSITION'])
    mask=(v[:,1]>1.13)&(v[:,2]<-.052)
    blend=np.clip((-.052-v[:,2])/.086,0,1)
    blend=blend**2*(3-2*blend)
    joints=g.accessor(a['JOINTS_0']).astype('uint8');wt=g.accessor(a['WEIGHTS_0'])
    mask&=(joints[:,0]==head_slot)&(wt[:,0]>.99999)
    wt[mask,0]=1-blend[mask];wt[mask,1]=blend[mask];joints[mask,1]=tail_slot
    # Thick boot soles bend with the foot and toes. Bleed calf influence back in above the outsole.
    for side in 'LR':
        ankle_slot=skin['joints'].index(names.index('B_'+side+'_Foot'))
        calf_slot=skin['joints'].index(names.index('B_'+side+'_Calf'))
        toe_slot=skin['joints'].index(names.index('B_'+side+'_Toe0'))
        shoe=(np.isin(joints,[ankle_slot,calf_slot,toe_slot])*wt).sum(1)>.75
        amount=np.clip((.102-v[:,1])/.075,0,1);amount=amount**2*(3-2*amount)
        for ix in np.flatnonzero(shoe&(amount>0)):
            weights={}
            for j,value in zip(joints[ix],wt[ix]):
                if value>0:weights[int(j)]=weights.get(int(j),0.)+float(value)
            transfer=weights.get(calf_slot,0)*amount[ix]
            weights[calf_slot]=weights.get(calf_slot,0)-transfer
            weights[ankle_slot]=weights.get(ankle_slot,0)+transfer
            pairs=sorted(((v,j) for j,v in weights.items() if v>1e-8),reverse=True)[:4]
            joints[ix]=0;wt[ix]=0
            wt[ix,:len(pairs)],joints[ix,:len(pairs)]=zip(*pairs)
            wt[ix]/=wt[ix].sum()
    # The upper vest and its fleece inherit thigh swing well above the waistband.
    # Return that influence to the pelvis, fading across the waist and out toward the sleeves.
    slots={n:skin['joints'].index(names.index(n)) for n in ('B_Pelvis','B_Spine','B_L_Thigh','B_R_Thigh')}
    torso=(np.isin(joints,[slots['B_Pelvis'],slots['B_Spine']])*wt).sum(1)
    vest=np.clip((v[:,1]-.65)/.10,0,1)*np.clip((.23-abs(v[:,0]))/.06,0,1)*np.clip(torso/.5,0,1)
    thigh=np.isin(joints,[slots['B_L_Thigh'],slots['B_R_Thigh']])
    for ix in np.flatnonzero((vest>0)&((wt*thigh).sum(1)>0)):
        values={}
        for j,amount,is_thigh in zip(joints[ix],wt[ix],thigh[ix]):
            moved=amount*vest[ix]*.82 if is_thigh else 0
            values[int(j)]=values.get(int(j),0.)+amount-moved
            h=slots['B_Pelvis'];values[h]=values.get(h,0.)+moved
        strongest=sorted(((amount,j) for j,amount in values.items() if amount>1e-8),reverse=True)[:4]
        joints[ix]=0;wt[ix]=0
        wt[ix,:len(strongest)],joints[ix,:len(strongest)]=zip(*strongest)
        wt[ix]/=wt[ix].sum()
    for attr,values in [('JOINTS_0',joints),('WEIGHTS_0',wt)]:
        acc=g.json['accessors'][a[attr]];view=g.json['bufferViews'][acc['bufferView']]
        assert not view.get('byteStride') and not acc.get('byteOffset') and values.nbytes==view['byteLength']
        start=view.get('byteOffset',0);g.bin[start:start+values.nbytes]=values.tobytes()
        if 'max' in acc: acc['max']=values.max(axis=0).tolist(); acc['min']=values.min(axis=0).tolist()
mapping={'Rig':'Scene Root','B_Pelvis':'Bip01 Spine','B_Spine':'Bip01 Spine1','B_Spine2':'Bip01 Spine2',
         'B_ShoulderGirdle':'Bip01 Neck','B_Head':'Bip01 Head'}
for side in 'LR':
    for part in ('Thigh','Calf','Foot','Toe0','Clavicle','UpperArm','Forearm','Hand'):
        mapping[f'B_{side}_{part}']=f'Bip01 {side} {part}'
linked={names.index(t):dn.index(v) for t,v in mapping.items()}
chest=names.index('B_Spine2')
shoulders=[names.index('B_'+v) for v in ['Neck','R_Clavicle','L_Clavicle']]
nodes[chest]['children']=[i for i in nodes[chest]['children'] if i not in shoulders]+[girdle]
nodes[girdle]['children']=shoulders
parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
order=[]
def traverse(i):
    order.append(i)
    for c in nodes[i].get('children',[]): traverse(c)
traverse(names.index('Rig'))
dr=reflected(d.world({}))
ds=reflected(d.world(d.sample('stand',0)))
fitted=before.copy()
for i,j in linked.items():
    if names[i]!='Rig': fitted[i,:3,:3]=dr[j,:3,:3]
    nodes[i].setdefault('extras',{})['mm9_joint']=dn[j]
for i in order:
    local=np.linalg.inv(fitted[parent[i]])@fitted[i] if i in parent else fitted[i]
    nodes[i]['translation']=local[:3,3].tolist()
    nodes[i]['rotation']=Rotation.from_matrix(local[:3,:3]).as_quat().tolist()
    nodes[i].pop('scale',None)
skin=g.json['skins'][0]
skin['name']='PEASANTMALEDWARF fitted to m302'
skin['inverseBindMatrices']=g.append_accessor(np.linalg.inv(fitted[skin['joints']]).transpose(0,2,1).reshape(-1,16),'MAT4')
# Calibrate the carry on the original wrist and five knuckles.
ref=stand@np.linalg.inv(before)@fitted
reference_local=[np.linalg.inv(ref[parent[i]])@ref[i] if i in parent else ref[i] for i in range(len(nodes))]
grip=json.loads((P/'work/grip_fit.json').read_text())
socket=names.index('Sword')
socket_frame=reference_local[socket]
socket_frame[:3,3]+=socket_frame[:3,:3] @ (np.array(grip['socket_mm'])*.001)
socket_frame[:3,:3]=socket_frame[:3,:3] @ Rotation.from_rotvec(np.radians(grip['socket_rotvec_deg'])).as_matrix()
for digit,angles in enumerate(grip['digit_rotvec_deg']):
    root=reference_local[names.index(f'B_R_Finger{digit}')]
    root[:3,:3]=root[:3,:3] @ Rotation.from_rotvec(np.radians(angles)).as_matrix()
events={a['name']:a for a in sidecar['animations']}
native={s['sprite_name'][-1]:s['animation_length_raw']/16 for s in yaml.safe_load(
    (R/'assets_dev/engine/rendering/sprite_frames/monsters/m303.yml').read_text())['sprites']}
roles={'Standing':('stand',1.8),'Walking':('walk',native['w']),'Jog':('run',.7),
       'Hit':('wince',native['n']),'Fidget':('Rub_beard',native['f']),'Death':('die1',native['d']),
       'Dead':('die1',1.)}
pelvis=names.index('B_Pelvis')
foot=names.index('B_L_Toe0')
height_gain=(before[pelvis,1,3]-before[foot,1,3])/(dr[1,1,3]-dr[27,1,3])
report={}
g.json['animations']=[]
newmodel=Model(g)
club=Model(Glb(R/'assets_source/worlds/mm7/models/mm7_m302_club.glb'))
club_xyz=club.skinned_positions(club.world({}))[0][0]
socket=names.index('Sword')
for role,(src,dur) in roles.items():
    ad=events[src]['durationMs']/1000
    times=np.linspace(0,dur,round(dur*48)+1) if role!='Dead' else np.array([0.,dur])
    st=np.full_like(times,ad) if role=='Dead' else times/dur*ad
    # Resample continuous donor keys through their own MM9 poses (as in clips_mm9.py).
    local=[{} for _ in times]
    a=d.glb.json['animations'][d.clips[src]]
    for chan in a['channels']:
        samp=a['samplers'][chan['sampler']]
        t=d.glb.accessor(samp['input'])[:,0]
        v=d.glb.accessor(samp['output']).astype(float)
        j=chan['target']['node']; path=chan['target']['path']
        if path=='rotation':
            for k in range(1,len(v)):
                if v[k]@v[k-1]<0: v[k]*=-1
        vs=PchipInterpolator(t,v,axis=0)(np.clip(st,t[0],t[-1])) if len(t)>1 else np.repeat(v,len(st),axis=0)
        if role in ('Walking','Hit','Jog','Death','Fidget'):
            width={'Walking':1.15,'Hit':1.45,'Jog':.85,'Death':.8,'Fidget':.7}[role]
            if role in ('Walking','Jog'):
                smooth=gaussian_filter1d(vs[:-1],width,axis=0,mode='wrap')
                vs=np.concatenate([smooth,smooth[:1]])
            else:
                smooth=gaussian_filter1d(vs,width,axis=0,mode='nearest')
                for edge in (0,-1):
                    falloff=np.exp(-((times-times[edge])/.05)**2)
                    smooth+=(vs[edge]-smooth[edge])*falloff[:,None]
                vs=smooth
        if path=='rotation': vs/=np.linalg.norm(vs,axis=1)[:,None]
        for k,frm in enumerate(local):
            frm.setdefault(j,list(d.rest[j]))[['translation','rotation','scale'].index(path)]=vs[k]
    world=reflected(np.array([d.world(v) for v in local]))
    # Match the donor's relative gesture to the existing dwarf's neutral stance and club carry.
    delta={i:rot(world[:,j])@rot(ds[j]).T for i,j in linked.items()}
    if role in ('Death','Dead'):
        # The donor twists sharply against its hips at impact. The MM7 beard is skinned to both head and vest.
        # Keep the whole-body fall and attenuate that counter-rotation in the pelvis frame.
        root_turn=delta[pelvis]
        for i in linked:
            if i!=pelvis:
                delta[i]=root_turn@gain(root_turn.transpose(0,2,1)@delta[i],.35)
    offsets=world[:,1,:3,3]-ds[1,:3,3]
    if role in ('Death','Dead'): offsets[:,[0,2]]*=.28
    count=len(times)
    qs=np.zeros((count,len(nodes),4)); ts=np.zeros((count,len(nodes),3))
    W=np.tile(np.eye(4),(count,len(nodes),1,1))
    for i in order:
        p=parent.get(i)
        par=W[:,p] if p is not None else np.tile(np.eye(4),(count,1,1))
        l=reference_local[i]
        Q=np.repeat(l[None,:3,:3],count,axis=0)
        T=np.repeat(l[None,:3,3],count,axis=0)
        if i in linked and i!=names.index('Rig'):
            # Compress a gesture around its parent's motion, retaining the donor's fall and overall heading.
            base=rot(par)@rot(ref[p]).T
            swing=np.transpose(base,(0,2,1))@delta[i]
            name=names[i]
            amount=1.
            if any(k in name for k in ('Clavicle','UpperArm','Forearm','Hand')):
                amount=.65 if '_L_' in name else .48
                if role=='Fidget' and '_L_' in name: amount=.72
                if role=='Jog' and '_L_' in name: amount=.48
                if role in ('Death','Dead'): amount=.53
                if 'Hand' in name: amount=.24
            if name in ('B_Spine','B_Spine2','B_ShoulderGirdle','B_Head'): amount=.58
            if name in ('B_L_Thigh','B_R_Thigh','B_L_Calf','B_R_Calf') and role=='Walking': amount=1.04
            target=base@gain(swing,amount)@rot(ref[i])
            Q=rot(par).transpose(0,2,1)@target
            if i==pelvis: T+=offsets*height_gain
        if i==tail and role in ('Death','Dead'):
            fold=np.ones(count) if role=='Dead' else np.clip((times/dur-.29)/.39,0.,1.)
            Q=Q@Rotation.from_euler('y',102*fold**2*(3-2*fold),degrees=True).as_matrix()
        if names[i]=='Rig':
            Q[:]=np.eye(3);T[:]=0
        L=np.tile(np.eye(4),(count,1,1));L[:,:3,:3]=Q;L[:,:3,3]=T
        W[:,i]=par@L
        qs[:,i]=unit_quats(Q);ts[:,i]=T
    if role in ('Standing','Walking','Jog'):
        solutions=[]; ceiling=[]
        pr=newmodel.primitives[0]; vertices=pr['positions']
        for side in 'LR':
            hip,knee,ankle,toe=[names.index(f'B_{side}_{part}') for part in ('Thigh','Calf','Foot','Toe0')]
            group=(np.isin(np.asarray(newmodel.joints)[pr['joints']],[ankle,toe])*pr['weights']).sum(1)>.30
            mask=group&(vertices[:,1]<=vertices[group,1].min()+.005)
            sole=np.unique(vertices[mask].round(6),axis=0)
            axial=sole[:,2]
            forward=sole[axial>=np.quantile(axial,.7)].mean(0)-sole[axial<=np.quantile(axial,.3)].mean(0)
            normal=np.linalg.svd(sole-sole.mean(0),full_matrices=False)[2][-1]
            if normal[1]<0:normal=-normal
            lateral=np.cross(normal,forward);lateral/=np.linalg.norm(lateral)
            flat=np.stack([lateral,normal,np.cross(lateral,normal)])
            length=[np.linalg.norm(before[a,:3,3]-before[b,:3,3]) for a,b in [(hip,knee),(knee,ankle)]]
            phase=(times/dur-({'L':.732,'R':.244} if role=='Walking' else {'L':.2075,'R':.58625})[side])%1
            if role=='Standing':
                z=np.full(count,ref[ankle,2,3])
                lift=np.zeros(count);pitch=np.zeros(count)
            else:
                stance=.50 if role=='Walking' else .42
                speed=1.22 if role=='Walking' else 1.73
                swing=np.clip((phase-stance)/(1-stance),0,1)
                hermite=swing*swing*(3-2*swing)
                z=ref[hip,2,3]+speed*(stance*.5-phase+hermite)
                if role=='Walking':
                    # The trailing boot clears the floor early in swing while the opposite leg takes weight.
                    # Hold the trailing boot back during toe-off, then carry it forward.
                    # Both ends match the planted foot's velocity and the lift eases down to zero.
                    z-=2*speed*(swing*(1-swing))**2
                    rise=np.clip(swing/.30,0,1)
                    fall=np.clip((swing-.30)/.70,0,1)
                    lift=.25*(1-np.cos(np.pi*rise))*(1+np.cos(np.pi*fall))
                    lift*=(.092 if side=='L' else .0815)/max(lift.max(),.001)
                    pitch=.13*np.sin(2*np.pi*swing)*np.sin(np.pi*swing)
                else:
                    lift=.115*np.sin(np.pi*swing)**2
                    pitch=.30*np.sin(2*np.pi*swing)*np.sin(np.pi*swing)
            orientation=Rotation.from_rotvec(np.c_[pitch,np.zeros((count,2))]).as_matrix()@flat
            offsets=np.einsum('tij,vj->tvi',orientation,sole-before[ankle,:3,3])
            dest=np.c_[np.full(count,ref[ankle,0,3]),lift-offsets[:,:,1].min(1),z]
            h=W[:,hip,:3,3]; horizontal=np.linalg.norm((dest-h)[:,[0,2]],axis=1)
            ceiling.append(dest[:,1]+np.sqrt(np.maximum(.001,(sum(length)*.993)**2-horizontal**2))-h[:,1])
            solutions.append((hip,knee,ankle,toe,dest,length,orientation))
        # Smooth the reach envelope before solving both legs. Leave enough clearance for the longer stride.
        limit=np.minimum(*ceiling)
        if role=='Standing': shift=np.minimum(limit,0)
        elif role=='Walking':
            # Spread the weight transfer over a full step. Both planted legs must reach the sole
            # targets after lowering the pelvis, including where the supporting foot changes.
            # The first four harmonics fit the donor's step timing to these short legs.
            # Values are measured head heights in metres and respect reach at both toe-offs.
            phase=2*np.pi*times/dur
            sin_amp=[.005870,-.005213,.002196,.000293]
            cos_amp=[.013378,.027771,-.003333,-.000274]
            height=np.full(count,.96805)
            for harmonic,(a,b) in enumerate(zip(sin_amp,cos_amp),1):
                height+=a*np.sin(harmonic*phase)+b*np.cos(harmonic*phase)
            shift=height-W[:,head,1,3]
            assert np.max(shift-limit)<.001, 'Walking pelvis exceeds boot reach'
        else:
            cycle=limit[:-1]; smooth=gaussian_filter1d(cycle,2.1,mode='wrap')
            shift=np.r_[smooth,smooth[0]]-max(0,(smooth-cycle).max())-.002
            # Limit the rise between contacts on the pelvis before solving the planted legs.
            # A soft ceiling preserves a continuous velocity at the shoulder and head.
            peak=.966
            head_y=W[:,head,1,3]+shift
            shift-=.003*np.logaddexp(0,(head_y-peak)/.003)
        W[:,:,:3,3]+=np.array([0,1,0])[None,None,:]*shift[:,None,None]
        ts[:,pelvis,1]+=shift
        W[:,names.index('Rig'),1,3]-=shift
        for hip,knee,ankle,toe,dest,(thigh,calf),orientation in solutions:
            h=W[:,hip,:3,3].copy();k=W[:,knee,:3,3].copy();a=W[:,ankle,:3,3].copy()
            direction=dest-h; length=np.linalg.norm(direction,axis=1); direction/=length[:,None]
            bend=np.tile([.10 if hip==names.index('B_L_Thigh') else -.10,0.,1.],(count,1))
            bend-=direction*(direction*bend).sum(1)[:,None];bend/=np.linalg.norm(bend,axis=1)[:,None]
            along=(thigh**2-calf**2+length**2)/(2*length)
            kneepos=h+direction*along[:,None]+bend*np.sqrt(np.maximum(0,thigh**2-along**2))[:,None]
            W[:,hip,:3,:3]=align(k-h,kneepos-h)@W[:,hip,:3,:3]
            W[:,knee,:3,:3]=align(a-k,dest-kneepos)@W[:,knee,:3,:3]
            W[:,ankle,:3,:3]=orientation@rot(fitted[ankle])
            W[:,toe,:3,:3]=orientation@rot(fitted[toe])
            W[:,toe,:3,3]=dest+np.einsum('nij,j->ni',orientation,before[toe,:3,3]-before[ankle,:3,3])
            W[:,knee,:3,3]=kneepos;W[:,ankle,:3,3]=dest
            for i in (hip,knee,ankle,toe):
                qs[:,i]=unit_quats(rot(W[:,parent[i]]).transpose(0,2,1)@rot(W[:,i]))
    if role in ('Walking','Jog'):
        # Swing the complete arm and club out of the boot path while keeping the solved wrist and fist.
        for side,angle in [('R',-12 if role=='Walking' else -16),('L',9 if role=='Walking' else 13)]:
            arm=names.index(f'B_{side}_UpperArm')
            pivot=W[:,arm,:3,3].copy()
            swing=Rotation.from_euler('z',angle,degrees=True).as_matrix()
            stack=[arm]
            while stack:
                i=stack.pop()
                W[:,i,:3,3]=pivot+(W[:,i,:3,3]-pivot)@swing.T
                W[:,i,:3,:3]=swing@W[:,i,:3,:3]
                stack.extend(nodes[i].get('children',[]))
            qs[:,arm]=unit_quats(rot(W[:,parent[arm]]).transpose(0,2,1)@rot(W[:,arm]))
        # Turn the forearm about its own long axis so the club passes outside the advancing right boot.
        fore=names.index('B_R_Forearm'); hand=names.index('B_R_Hand')
        pivot=W[:,fore,:3,3].copy()
        axis=W[:,hand,:3,3]-pivot; axis/=np.linalg.norm(axis,axis=1)[:,None]
        swing=Rotation.from_rotvec(axis*np.radians(30 if role=='Walking' else 36)).as_matrix()
        stack=[fore]
        while stack:
            i=stack.pop()
            W[:,i,:3,3]=pivot+np.einsum('nij,nj->ni',swing,W[:,i,:3,3]-pivot)
            W[:,i,:3,:3]=swing@W[:,i,:3,:3]
            stack.extend(nodes[i].get('children',[]))
        qs[:,fore]=unit_quats(rot(W[:,parent[fore]]).transpose(0,2,1)@rot(W[:,fore]))
    if role=='Fidget':
        # Retain the donor lift and withdraw. At the top of the stroke fit the free fingertips to the MM7 beard.
        arm,fore,hand=[names.index('B_L_'+n) for n in ('UpperArm','Forearm','Hand')]
        envelope=np.minimum(np.clip((times/dur-.035)/.215,0,1),np.clip((.985-times/dur)/.195,0,1))
        envelope=envelope**2*(3-2*envelope)
        h,k,a=[W[:,i,:3,3].copy() for i in (arm,fore,hand)]
        touch_pose=beard_touch[hand]@np.linalg.inv(before[hand])@fitted[hand]
        chest_ref=beard_touch[chest]@np.linalg.inv(before[chest])@fitted[chest]
        target=W[:,chest]@np.linalg.inv(chest_ref)@touch_pose
        target[:,:3,3]+=np.array([.089,.008,.035])+.15*(a-a[count//2])
        dest=a+(target[:,:3,3]-a)*envelope[:,None]
        axis=dest-h; length=np.linalg.norm(axis,axis=1);axis/=length[:,None]
        bend=k-h; bend-=axis*(axis*bend).sum(1)[:,None];bend/=np.linalg.norm(bend,axis=1)[:,None]
        upper=np.linalg.norm(k-h,axis=1);lower=np.linalg.norm(a-k,axis=1)
        along=(upper**2-lower**2+length**2)/(2*length)
        elbow=h+axis*along[:,None]+bend*np.sqrt(np.maximum(0,upper**2-along**2))[:,None]
        for joint,original,nextpos in [(arm,k-h,elbow-h),(fore,a-k,dest-elbow)]:
            W[:,joint,:3,:3]=align(original,nextpos)@W[:,joint,:3,:3]
        W[:,fore,:3,3]=elbow; W[:,hand,:3,3]=dest
        desired=rot(target)@rot(W[:,hand]).transpose(0,2,1)
        W[:,hand,:3,:3]=gain(desired,envelope[:,None])@W[:,hand,:3,:3]
        for i in order:
            if i in (arm,fore,hand):
                qs[:,i]=unit_quats(rot(W[:,parent[i]]).transpose(0,2,1)@rot(W[:,i]))
            elif names[i].startswith('B_L_Finger') or names[i].startswith('B_L_') and names[i].endswith('Twist'):
                par=parent[i]
                local_q=Rotation.from_quat(qs[:,i]).as_matrix()
                if names[i].startswith('B_L_Finger'):
                    touch_q=rot(beard_touch[par]@np.linalg.inv(before[par])@fitted[par]).T@rot(beard_touch[i]@np.linalg.inv(before[i])@fitted[i])
                    local_q=gain(touch_q@local_q.transpose(0,2,1),envelope[:,None])@local_q
                    qs[:,i]=unit_quats(local_q)
                W[:,i,:3,:3]=rot(W[:,par])@local_q
                W[:,i,:3,3]=W[:,par,:3,3]+np.einsum('nij,nj->ni',rot(W[:,par]),ts[:,i])
    # Resolve lateral elbow drift in the upper-arm roll first, then project the forearm onto its hinge.
    # Rotate the entire forearm branch, keeping the wrist, articulated fingers and held club together.
    for side in 'LR':
        arm,fore,hand=[names.index(f'B_{side}_{n}') for n in ('UpperArm','Forearm','Hand')]
        u=W[:,fore,:3,3]-W[:,arm,:3,3];u/=np.linalg.norm(u,axis=1)[:,None]
        f=W[:,hand,:3,3]-W[:,fore,:3,3];f/=np.linalg.norm(f,axis=1)[:,None]
        hinge=np.cross(before[fore,:3,3]-before[arm,:3,3],[0,0,1.]);hinge/=np.linalg.norm(hinge)
        h=rot(W[:,arm])@(rot(fitted[arm]).T@hinge)
        angle=np.arctan2(-(h*f).sum(1),(np.cross(u,h)*f).sum(1))
        angle=(angle+np.pi/2)%np.pi-np.pi/2
        twist=Rotation.from_rotvec(u*np.clip(angle,-.23,.23)[:,None]).as_matrix()
        W[:,arm,:3,:3]=twist@rot(W[:,arm]);h=np.einsum('tij,tj->ti',twist,h)
        projected=f-h*(f*h).sum(1)[:,None]
        turn=align(f,projected);pivot=W[:,fore,:3,3].copy()
        stack=[fore]
        while stack:
            i=stack.pop();W[:,i,:3,3]=pivot+np.einsum('tij,tj->ti',turn,W[:,i,:3,3]-pivot)
            W[:,i,:3,:3]=turn@rot(W[:,i]);stack.extend(nodes[i].get('children',[]))
        for i in [arm,fore]:qs[:,i]=unit_quats(rot(W[:,parent[i]]).transpose(0,2,1)@rot(W[:,i]))
    # Ground actual skinned soles and the rigid club at each key; retain the run's limited flight.
    floor=[]
    for w in W:
        points=newmodel.skinned_positions(w)[0][0]
        floor.append(min(points[:,1].min(),(club_xyz@w[socket,:3,:3].T+w[socket,:3,3])[:,1].min()))
    lift=-np.asarray(floor)
    if role=='Jog':
        lift+=.001+np.minimum(np.maximum(0,np.asarray(floor)),.018)
    ts[:,pelvis,1]+=lift
    clip={'name':role,'channels':[],'samplers':[]}
    if role=='Fidget':
        # The MM9 withdrawal is quick when compressed to MM7 timing. Allocate the same total duration
        # across poses so the fingertips can complete the turn without a one-frame snap.
        joints=[j for j in order if names[j].startswith('B_L_')]
        frames=W[:,joints,:3,:3]
        delta=frames[1:]@frames[:-1].swapaxes(-1,-2)
        step=np.degrees(Rotation.from_matrix(delta.reshape(-1,3,3)).magnitude()).reshape(len(times)-1,-1).max(1)
        required=np.maximum(step,gaussian_filter1d(step,.85))/(20*48)
        assert required.sum()<dur
        low,high=0.,dur/(len(times)-1)
        for _ in range(40):
            mid=(low+high)*.5
            if np.maximum(required,mid).sum()>dur: high=mid
            else: low=mid
        times=np.r_[0,np.cumsum(np.maximum(required,(low+high)*.5))]
        times[-1]=dur
    ti=g.append_accessor(times,'SCALAR')
    for i in order:
        if names[i] in ('Rig','Dwarf'): continue
        for path,values,kind in [('rotation',qs[:,i],'VEC4'),('translation',ts[:,i],'VEC3')]:
            rest=np.array(nodes[i][path])
            if np.allclose(values,rest,atol=1e-6) or path=='rotation' and np.allclose(values,-rest,atol=1e-6): continue
            constant=np.max(abs(values-values[:1]))<1e-7
            tacc=ti if not constant else g.append_accessor([0,dur],'SCALAR')
            val=g.append_accessor(values if not constant else values[[0,-1]],kind)
            clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':i,'path':path}})
            clip['samplers'].append({'input':tacc,'output':val,'interpolation':'LINEAR'})
    report[role]={'source':src,'duration':dur,'source_seconds':ad,'events':[] if role=='Dead' else [
        {'name':e['event'],'source_ms':e['timeMs'],'seconds':round(e['timeMs']/1000/ad*dur,6)} for e in events[src]['events']]}
    g.json['animations'].append(clip)
    print(role,dur,'floor correction',np.round([min(lift),max(lift)],3),flush=True)
(P/'review/donor_fit.json').write_text(json.dumps({'donor_sha256':sidecar['source']['sha256'],'frames':mapping,
    'pelvis_to_toe_ratio':height_gain,'native_seconds':native,'clips':report},indent=2))
sys.path.insert(0,str(R/'tools'))
from cook_model_geometry import Writer
g.bin=Writer(g.json,g.bin).compact()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=P/'export/mm7_m302.glb')
g.write(parser.parse_args().output)
