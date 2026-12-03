"""Fit the authored HARPY hierarchy to MM6 landmarks and preserve the approved native combat actions."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
sys.path[:0]=[str(repo/'tools/mm9_import_discovery'),str(repo/'tools'),str(P.parent/'claude_shared/floor')]
from convert_abc_model import read_abc
from glb_pose import Model,Glb
from cook_model_geometry import Writer
abc=read_abc(P/'work/HARPY.abc')
src=Model(Glb(P/'work/before_rework/mm6_hrp.glb'))
g=Glb(Path(sys.argv[1]) if len(sys.argv)>1 else P/'work/reduced.glb')
old=g.json['nodes']; names=[n['name'] for n in old]
ow=src.world({}); ow_inv=np.linalg.inv(ow)
def continuous(q):
    q=q.copy()
    for i in range(1,len(q)):q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1.,1.)
    return q
tracks={};study={}
for a in abc.animations:
    keys=np.array([k.time_ms/1000 for k in a.keyframes])
    qs=continuous(np.array([[t.rotation for t in chain] for chain in a.node_transforms]).transpose(1,0,2))
    ts=np.array([[t.translation for t in chain] for chain in a.node_transforms]).transpose(1,0,2)
    if len(keys)<2:continue
    if a.name in ('StandAir','Fly','FidgetAir','Glide'):
        period=keys[-1]
        qs[-1]=qs[0]*np.where((qs[-1]*qs[0]).sum(-1,keepdims=True)<0,-1.,1.)
        ts[-1]=ts[0]
        tracks[a.name]=(period,PchipInterpolator(np.r_[keys[-2]-period,keys,period+keys[1]],continuous(np.concatenate((qs[-2:-1],qs,qs[1:2])))),
                        PchipInterpolator(np.r_[keys[-2]-period,keys,period+keys[1]],np.concatenate((ts[-2:-1],ts,ts[1:2]))))
    else:
        tracks[a.name]=(keys[-1],PchipInterpolator(keys,qs),PchipInterpolator(keys,ts))
    study[a.name]=dict(duration=keys[-1],events=[(k.time_ms,k.event) for k in a.keyframes if k.event])
par=[n.parent_index if n.parent_index is not None else -1 for n in abc.nodes]
def sourcepose(name,u):
    end,q,t=tracks[name]
    return R.from_quat(q(end*np.clip(u,0,1))),t(end*np.clip(u,0,1))
def worlds(q,t,par):
    mats=np.tile(np.eye(4),(len(t),1,1))
    mats[:,:3,3]=t;mats[:,:3,:3]=q.as_matrix()
    for i,parent in enumerate(par):
        if parent>=0:mats[i]=mats[parent]@mats[i]
    return mats
rq,rt=sourcepose('StandAir',0)
dw=worlds(rq,rt,par)
db=np.array([n.bind_matrix for n in abc.nodes])
fit=db.copy()
fit[:,:3,:3]=dw[:,:3,:3]
aliases={0:'Root',1:'Hips',2:'Spine',3:'Spine1',4:'Spine2',6:'Neck',7:'Head',49:'Tail0',51:'Tail1'}
for offset,side in [(15,'L'),(32,'R')]:
    aliases.update({offset:side+'Wing0',offset+2:side+'Wing1',offset+3:side+'Wing2'})
for offset,side in [(60,'R'),(75,'L')]:
    for j,s in [(0,'Thigh'),(1,'Shin'),(2,'Tarsus'),(3,'Foot'),(4,'Toe1'),(6,'Toe3'),(9,'Toe0'),(12,'Toe2')]:
        aliases[offset+j]=side+s
owners=[]
for i in range(90):
    if i in aliases:
        owner=names.index(aliases[i]);fit[i,:3,3]=ow[owner,:3,3]
    else:
        pa=par[i];owner=owners[pa]
        fit[i,:3,3]=fit[pa,:3,3]+(db[i,:3,3]-db[pa,:3,3])*np.array([.021,.020,.023])
    owners.append(owner)
fit[5,:3,3]=(fit[4,:3,3]+fit[6,:3,3])*.5
# Native shoulders, fingers and socket offsets retain their pivots on the upper spine or their native parent.
idx={name:i for i,name in aliases.items()}
for oi in src.order:
    name=names[oi]
    if name in idx or name in ('Rig','Body'):continue
    i=len(fit);idx[name]=i;aliases[i]=name
    par.append(idx[names[src.parent[oi]]]);owners.append(oi);fit=np.concatenate((fit,[ow[oi]]))
par=np.array(par);owners=np.array(owners)
def locals_at(w):
    out=w.copy();out[1:]=np.linalg.inv(w[par[1:]])@w[1:];return out
bind=locals_at(fit); invfit=np.linalg.inv(fit)
def native(role,t):
    native_world=src.world(src.sample(role,t))
    return locals_at((native_world@ow_inv)[owners]@fit)
def smooth(v):
    x=np.clip(v,0,1);return x*x*(3-2*x)
def mix(a,b,gain):
    return a*R.from_rotvec((a.inv()*b).as_rotvec()*np.asarray(gain).reshape(-1,1))
def flight(source,u,role,t,gain):
    q0,t0=sourcepose(source,0);q,txyz=sourcepose(source,u)
    base=native(role,t)
    baseq=R.from_matrix(base[:,:3,:3])
    if role in ('Standing','Walking','Running','Fidget'):
        # Keep the native arms and palms counterbalancing, and replace the old flapping with the authored beat.
        initial=native(role,0)
        base[:90]=initial[:90]
        baseq=R.from_matrix(base[:,:3,:3])
    gains=np.full(90,.58);gains[0]=0;gains[15:49]=.71;gains[49:60]=.65;gains[60:]=.48
    if role=='Walking':gains[15:49]=.62
    if role=='Running':gains[15:49]=.81
    gains*=gain
    base[:90,:3,:3]=(baseq[:90]*R.from_rotvec((q0.inv()*q).as_rotvec()*gains[:,None])).as_matrix()
    # Only the varying pelvis translation is transferred. Remove the donor's absolute flying altitude.
    base[1,:3,3]+=(txyz[1]-t0[1])*np.array([.012,.013,.012])*gain
    return base
def pose(role,t,end):
    u=t/end
    if role in ('Attack','Cast','Dead'):return native(role,t)
    if role=='Death':
        boundaries=[0,.36,.60,1.]
        seg=min(np.searchsorted(boundaries[1:],u,side='right'),2)
        f=(u-boundaries[seg])/(boundaries[seg+1]-boundaries[seg])
        # Each adjoining donor take meets the native fall on the same transform; fade into its folded corpse.
        out=flight(['DieAir1','Fall1','FallDown1'][seg],f,role,t,.58*smooth(f/.18)*smooth((1-f)/.24))
        if seg==2:
            landing=flight('Land',f,role,t,.44)
            brake=.42*smooth(f/.26)*smooth((1-f)/.29)
            out[1:90,:3,:3]=mix(R.from_matrix(out[1:90,:3,:3]),R.from_matrix(landing[1:90,:3,:3]),brake).as_matrix()
        for side in ('L','R'):
            for bone in ('Shoulder','Arm'):
                i=idx[side+bone]
                m=smooth((u-.22)/.17)*smooth((1-u)/.16)
                out[i,:3,:3]=mix(R.from_matrix(out[i,:3,:3]),R.from_matrix(bind[i,:3,:3]),.38*m).as_matrix()[0]
        return out
    take={'Standing':'StandAir','Walking':'Fly','Running':'Fly','Fidget':'FidgetAir','Hit':'WinceAir1'}[role]
    gain=.68*smooth(u/.15)*smooth((1-u)/.2) if role=='Hit' else 1.
    base=flight(take,u,role,t,gain)
    if role=='Walking':
        glide=flight('Glide',u,role,t,1.)
        weight=.38*np.sin(np.pi*u)**2
        base[15:49,:3,:3]=mix(R.from_matrix(base[15:49,:3,:3]),R.from_matrix(glide[15:49,:3,:3]),weight).as_matrix()
    if role in ('Walking','Running'):
        # Keep the body pitched into travel (stronger in a run), with legs trailing through the glide.
        tilt=np.radians(9 if role=='Walking' else 17)
        localq=R.from_matrix(base[1,:3,:3]); axis=fit[1,:3,:3].T@np.array([1.,0,0])
        base[1,:3,:3]=(localq*R.from_rotvec(axis*tilt)).as_matrix()
    return base
nodes=[]
for i,mat in enumerate(bind):
    node=dict(name=aliases.get(i,abc.nodes[i].name if i<90 else ''),translation=mat[:3,3].tolist(),
              rotation=R.from_matrix(mat[:3,:3]).as_quat().tolist())
    if i<90:node['extras']={'lomm_joint':abc.nodes[i].name,'lomm_index':i}
    kids=np.flatnonzero(par==i).tolist()
    if kids:node['children']=kids
    nodes.append(node)
n=len(nodes);nodes.extend([{'name':'Body','mesh':0,'skin':0},{'name':'Rig','children':[0,n]}])
d=g.json;d['nodes']=nodes;d['scenes'][0]['nodes']=[n+1]
joints=[idx[names[j]] for j in src.joints]
# Extra donor nodes have animation channels. Only deformation joints occupy renderer palette slots.
# Let the distal spars and trailing vanes flex independently on the donor's feather branches.
from glb import Glb as Editable
from tempfile import NamedTemporaryFile
eg=Editable(Path(sys.argv[1]) if len(sys.argv)>1 else P/'work/reduced.glb')
for offset,side in [(15,'L'),(32,'R')]:
    for j,label in [(offset+4,'WingDistal'),(offset+11,'WingVane')]:
        nodes[j]['name']=side+label;joints.append(j)
# The native head extends into a swept nape. Let its trailing end follow the actual donor hair track.
nodes[10]['name']='HairMid';joints.append(10)
for mesh in eg.doc['meshes']:
    for pr in mesh['primitives']:
        at=pr['attributes'];pos=eg.accessor(at['POSITION']);js=eg.accessor(at['JOINTS_0']);ws=eg.accessor(at['WEIGHTS_0'])
        more='JOINTS_1' in at
        if more:
            js=np.c_[js,eg.accessor(at['JOINTS_1'])];ws=np.c_[ws,eg.accessor(at['WEIGHTS_1'])]
        dense=np.zeros((len(pos),len(joints)));np.add.at(dense,(np.arange(len(pos))[:,None],js),ws)
        for offset,side in [(15,'L'),(32,'R')]:
            j=joints.index(idx[side+'Wing2']);w=dense[:,j].copy()
            distal=.55*smooth((abs(pos[:,0])-.81)/.33)
            trailing=.36*smooth((1.57-pos[:,1])/.30)*smooth((abs(pos[:,0])-.70)/.20)
            for donor,amount in [(offset+4,distal),(offset+11,trailing)]:
                dense[:,j]-=w*amount;dense[:,joints.index(donor)]+=w*amount
        head=joints.index(idx['Head'])
        hair=dense[:,head]*.72*smooth((-.018-pos[:,2])/.13)*smooth((pos[:,1]-1.32)/.14)
        dense[:,head]-=hair;dense[:,joints.index(10)]+=hair
        k=js.shape[1];newj=np.argsort(-dense,axis=1,kind='stable')[:,:k]
        neww=np.take_along_axis(dense,newj,axis=1);neww/=neww.sum(1,keepdims=True)
        for slot in range(k//4):
            for key,arr in [('JOINTS_',newj),('WEIGHTS_',neww)]:
                eg.set_accessor(at[key+str(slot)],arr[:,slot*4:slot*4+4])
eg.save(P/'work/feather_weights.glb')
# Keep the fitted hierarchy and rebuild on the reweighted accessor table.
new=Glb(P/'work/feather_weights.glb');new.json['nodes']=d['nodes'];new.json['scenes']=d['scenes'];g=new;d=g.json
d['skins']=[dict(name='HARPY_MM6',skeleton=0,joints=joints,inverseBindMatrices=g.append_accessor(invfit[joints].transpose(0,2,1).reshape(-1,16),'MAT4'))]
d['animations']=[]
# Talon and wing supports use real skin vertices on the final folded pose.
surf=[]
for pr in d['meshes'][0]['primitives']:
    at=pr['attributes'];pp=eg.accessor(at['POSITION']);js=eg.accessor(at['JOINTS_0']);ws=eg.accessor(at['WEIGHTS_0'])
    dom=np.array([nodes[joints[j]]['name'] for j in js[np.arange(len(js)),ws.argmax(1)]])
    surf.append((np.c_[pp,np.ones(len(pp))],js,ws,dom))
def supports(w):
    palette=(w@invfit)[joints];right=[];holder=[]
    for pp,js,ws,dom in surf:
        for keep,into in [(np.char.startswith(dom,'RToe'),right),((np.char.startswith(dom,'LToe')|np.char.startswith(dom,'LWing')),holder)]:
            if keep.any():
                into.append(np.einsum('vk,vkij,vj->vi',ws[keep],palette[js[keep]],pp[keep])[:,:3])
    return np.concatenate(right),np.concatenate(holder)
correction_file=P/'work/shoulder_corrections.json'
corrections=json.loads(correction_file.read_text()) if correction_file.exists() and '--uncorrected' not in sys.argv else {}
for role in src.clips:
    original=src.clip_times(role);end=original[-1]
    times=np.unique(np.r_[original,np.linspace(0,end,round(end*48)+1)].astype('f4'))
    if role=='Dead':times=np.array([0,end],dtype='f4')
    local=np.array([pose(role,float(t),end) for t in times])
    # Keep the balancing arms ahead of the back feathers. Solve in the trunk's frame so the
    # clearance carries through the recoil and the sideways fall.
    for frame,t in enumerate(times):
        u=float(t/end);m=local[frame]
        if role in ('Attack','Cast','Hit','Fidget','Death','Dead'):
            if role=='Attack':
                strength=np.sin(np.pi*u)**2*(1-smooth((t-.75)/.22)*smooth((1.45-t)/.18))
            elif role=='Cast':
                strength=np.sin(np.pi*u)**2*(1-smooth((t-.71)/.22)*smooth((1.4-t)/.19))
            elif role=='Hit':strength=smooth(u/.15)*smooth((1-u)/.15)
            elif role=='Fidget':strength=np.sin(np.pi*u)**2
            else:strength=smooth(u/.22) if role=='Death' else 1.
            for side,sign in [('L',1),('R',-1)]:
                arm=idx[side+'Arm']
                if role in ('Death','Dead'):
                    settled=smooth((u-.35)/.48) if role=='Death' else 1.
                    for suffix,gain in [('Arm',.72),('ForeArm',.60)]:
                        j=idx[side+suffix]
                        m[j,:3,:3]=mix(R.from_matrix(m[j,:3,:3]),R.from_matrix(bind[j,:3,:3]),gain*settled).as_matrix()[0]
                forward,spread={'Attack':(28,9),'Cast':(29,8),'Hit':(35,12),'Fidget':(0,13),'Death':(24,16),'Dead':(24,16)}[role]
                axis=fit[par[arm],:3,:3].T@np.radians([-forward,0,sign*spread])*strength
                m[arm,:3,:3]=R.from_rotvec(axis).as_matrix()@m[arm,:3,:3]
                if role=='Cast':
                    # Spread the independent digits in their native palm plane at release.
                    env=smooth((t-.65)/.36)*smooth((1.47-t)/.29)
                    knuckle=lambda dig:ow[names.index(side+'Finger'+str(dig)+'a'),:3,3]
                    forward_axis=ow[names.index(side+'Finger2b'),:3,3]-knuckle(2)
                    normal=np.cross(knuckle(1)-knuckle(4),forward_axis);normal/=np.linalg.norm(normal)
                    for digit,deg in [(0,-13),(1,-11),(2,-3),(3,5),(4,14)]:
                        j=idx[side+'Finger'+str(digit)+'a']
                        axis=fit[par[j],:3,:3].T@normal
                        m[j,:3,:3]=R.from_rotvec(axis*np.radians(deg)*env).as_matrix()@m[j,:3,:3]
        if role in ('Death','Dead'):
            settle=smooth((u-.49)/.43) if role=='Death' else 1.
            # Rest the near wing and the lower foot on the same support plane; lower the other leg onto its toes.
            up=np.array([-.06405133,.95353428,-.29439735])
            tip=R.align_vectors(np.array([[0.,1.,0.]]),np.array([up]))[0]
            rr=R.from_rotvec(tip.as_rotvec()*settle).as_matrix()
            m[0,:3,:3]=rr@m[0,:3,:3];m[0,:3,3]=rr@m[0,:3,3]
            # Rotate around the far hip in world space to lower the far forefoot without changing bone lengths.
            w=worlds(R.from_matrix(m[:,:3,:3]),m[:,:3,3],par)
            j=idx['RThigh'];start=w[j,:3,3];foot=w[idx['RToe1'],:3,3]
            lever=foot-start;h=np.linalg.norm(lever[[0,2]])
            if h>.01:
                axis=np.cross(lever,[0.,-1.,0.]);axis/=np.linalg.norm(axis)
                right,holder=supports(w)
                plane=holder[:,1].min()+.0015
                lo,hi=0.,np.radians(42.)
                for _ in range(12):
                    mid=(lo+hi)/2
                    low=(R.from_rotvec(axis*mid).apply(right-start)+start)[:,1].min()
                    if low>plane:lo=mid
                    else:hi=mid
                turn=R.from_rotvec(axis*hi*settle).as_matrix();parent=w[par[j],:3,:3]
                m[j,:3,:3]=parent.T@turn@parent@m[j,:3,:3]
            if '--fold-far' in sys.argv and settle>0:
                from distal import settle_wing
                w=worlds(R.from_matrix(m[:,:3,:3]),m[:,:3,3],par)
                _,holder=supports(w)
                settle_wing(m,w,idx,par,surf,joints,invfit,holder[:,1].min(),settle)
            # Fold the lower arm forward beside the head. It cannot support the corpse beneath the wing.
            for side,directions in [('L',([.38,.68,1.],[-.15,.22,1.])),('R',([-.30,-.42,1.],[-.25,-.28,1.]))]:
                for bone,child,direction in zip(('Arm','ForeArm'),('ForeArm','Hand'),directions):
                    j=idx[side+bone];k=idx[side+child]
                    w=worlds(R.from_matrix(m[:,:3,:3]),m[:,:3,3],par)
                    axis=w[k,:3,3]-w[j,:3,3];axis/=np.linalg.norm(axis)
                    direction=np.array(direction);direction/=np.linalg.norm(direction)
                    steer=R.align_vectors(direction[None],axis[None])[0]
                    turn=R.from_rotvec(steer.as_rotvec()*settle).as_matrix();parent=w[par[j],:3,:3]
                    m[j,:3,:3]=parent.T@turn@parent@m[j,:3,:3]
    for side,track in corrections.get(role,{}).items():
        arm=idx[side+'Arm']
        degrees=PchipInterpolator(track['time'],track['rotation'])(times)
        turn=R.from_rotvec(np.radians(degrees)@fit[par[arm],:3,:3])
        local[:,arm,:3,:3]=(turn*R.from_matrix(local[:,arm,:3,:3])).as_matrix()
    tr=local[:,:,:3,3];q=continuous(R.from_matrix(local[:,:,:3,:3].reshape(-1,3,3)).as_quat().reshape(len(times),n,4))
    if role in ('Standing','Walking','Running','Fidget'):
        # Remove the small source loop residual across the entire cycle, with zero endpoint easing velocity.
        for k,t in enumerate(times):
            q[k]=(R.from_quat(q[k])*R.from_rotvec((R.from_quat(q[-1]).inv()*R.from_quat(q[0])).as_rotvec()*smooth(t/end))).as_quat()
            tr[k]+=(tr[0]-tr[-1])*smooth(t/end)
        q=continuous(q)
        # Match the incoming and outgoing velocity at the loop seam, including the native counterbalancing arms.
        anchor=R.from_quat(q[0]);dt=.024
        early=np.argmin(abs(times-dt));late=np.argmin(abs(times-end+dt))
        velocity=((anchor.inv()*R.from_quat(q[early])).as_rotvec()/times[early]
                 -(anchor.inv()*R.from_quat(q[late])).as_rotvec()/(end-times[late]))*.5
        linear=((tr[early]-tr[0])/times[early]-(tr[late]-tr[0])/(end-times[late]))*.5
        for k,t in enumerate(times):
            offset=t if t<end/2 else t-end
            weight=1-smooth((abs(offset)-.023)/.067)
            if weight<=0:continue
            desired=anchor*R.from_rotvec(velocity*offset)
            q[k]=mix(R.from_quat(q[k]),desired,weight).as_quat()
            tr[k]=tr[k]*(1-weight)+(tr[0]+linear*offset)*weight
        q=continuous(q)
    # Only remove actual floor penetrations. The engine already supplies flight altitude.
    if role in ('Standing','Walking','Running','Fidget','Hit','Death','Dead'):
        lows=[]
        for qt,tt in zip(q,tr):
            posed=worlds(R.from_quat(qt),tt,par)
            y=(posed@invfit)[joints,1,:]
            low=1e5
            for pr in d['meshes'][0]['primitives']:
                at=pr['attributes'];v=eg.accessor(at['POSITION']);jj=eg.accessor(at['JOINTS_0']);ww=eg.accessor(at['WEIGHTS_0'])
                heights=np.einsum('vk,vkj,vj->v',ww,y[jj],np.c_[v,np.ones(len(v))]);low=min(low,heights.min())
            lows.append(low)
        # Settle down onto the floor as well as preventing floor penetration.
        if role in ('Death','Dead'):
            settle=smooth((times/end-.54)/.38) if role=='Death' else np.ones(len(times))
            downward=np.minimum(.0005-np.array(lows),0)*settle
            tr[:,0,1]+=downward;lows=np.array(lows)+downward
        deficit=np.maximum(.0005-np.array(lows),0)
        gaps=abs(times[:,None]-times)
        if role in ('Standing','Walking','Running','Fidget'):gaps=np.minimum(gaps,end-gaps)
        lift=np.max(deficit[:,None]*np.exp(-.5*(gaps/.032)**2),axis=0)
        if role=='Death':lift[-1]=deficit[-1]
        tr[:,0,1]+=lift
    time=g.append_accessor(times,'SCALAR');anim=dict(name=role,samplers=[],channels=[])
    for i in range(n):
        for path,arr,rest,kind in [('rotation',q[:,i,:],nodes[i]['rotation'],'VEC4'),('translation',tr[:,i,:],nodes[i]['translation'],'VEC3')]:
            if path=='rotation' and np.dot(arr[0],rest)<0:arr=-arr
            if np.max(np.abs(arr-rest))<2e-6:continue
            si=len(anim['samplers']);target=g.append_accessor(arr,kind)
            anim['samplers'].append(dict(input=time,output=target,interpolation='LINEAR'))
            anim['channels'].append(dict(sampler=si,target=dict(node=i,path=path)))
    d['animations'].append(anim)
g.bin=Writer(d,g.bin).compact();g.write(P/'export/mm6_hrp.glb')
(P/'review/motion/donor.json').write_text(json.dumps(dict(tracks=study,fit=[{'donor':a.name,'native':aliases.get(i),'parent':a.parent_index,'pivot':fit[i,:3,3].tolist()} for i,a in enumerate(abc.nodes)]),indent=2))
