"""Resample the actual female donor uniformly, fit both skinned shoes to stance and preserve the MM7 skirt."""
from common import *
from scipy.ndimage import gaussian_filter1d
import yaml
m=model(P/'work/rig.glb');d=model(donorpath);g=Glb(P/'work/rig.glb')
names=[n['name'] for n in m.glb.json['nodes']];idx={b:i for i,b in enumerate(names)}
nd=len(d.joints);nb=len(m.joints);assert names[:nd]==[d.glb.json['nodes'][i]['name'] for i in d.joints]
rest=m.world({})[:nb];ps=m.parent[:nb];drest=d.world({})[:nd]
T0=np.array([p[0] for p in m.rest[:nb]]);Q0=np.array([p[1] for p in m.rest[:nb]])
D0=np.array([p[0] for p in d.rest[:nd]]);DQ0=np.array([p[1] for p in d.rest[:nd]])
k=(rest[idx['FHP Head'],1,3]-rest[idx['FHP L Toe0'],1,3])/(drest[idx['FHP Head'],1,3]-drest[idx['FHP L Toe0'],1,3])
asmat=lambda q:Rotation.from_quat(q.reshape(-1,4)).as_matrix().reshape(q.shape[:-1]+(3,3))
asquat=lambda a:Rotation.from_matrix(a.reshape(-1,3,3)).as_quat().reshape(a.shape[:-2]+(4,))
def hemisphere(v):
    a=v.copy()
    for i in range(1,len(a)):
        neg=np.sum(a[i]*a[i-1],axis=-1)<0;a[i,neg]*=-1
    return a
def fk(T,Q):
    rot=asmat(Q);p=T.copy()
    for j in range(1,nb):
        par=ps[j];p[:,j]=p[:,par]+np.einsum('tij,tj->ti',rot[:,par],T[:,j]);rot[:,j]=rot[:,par]@rot[:,j]
    return p,rot
def skin(T,Q):
    pos,rot=fk(T,Q);mat=np.zeros((len(T),nb,4,4));mat[:,:,:3,3]=pos;mat[:,:,:3,:3]=rot;mat[:,:,3,3]=1
    return np.array([m.skinned_positions(np.concatenate([w,np.eye(4)[None]]))[0][0] for w in mat])
pr=m.primitives[0];domin=pr['joints'][np.arange(len(pr['weights'])),pr['weights'].argmax(1)]
boots=[np.isin(domin,[idx['FHP '+s+' '+part] for part in ('Foot','Toe0')]) for s in 'LR']
sole_points=[np.where(mask&(pr['positions'][:,1]<.04))[0] for mask in boots]
stand_world=d.world(d.sample('stand1',0))
original=model(oldpath)
oi={b['name']:i for i,b in enumerate(original.glb.json['nodes'])}
oldrest=original.world({})
oldstand=original.world(original.sample('Standing',0))
def adopt_rotation(Q,j,target,mix,rot):
    local=rot[:,ps[j]].transpose(0,2,1)@target
    a=Rotation.from_quat(Q[:,j]);dq=(a.inv()*Rotation.from_matrix(local)).as_rotvec()
    Q[:,j]=(a*Rotation.from_rotvec(dq*np.broadcast_to(mix,(len(Q),))[:,None])).as_quat()
def original_target(w,b,j):
    z=oi[b];return w[...,z,:3,:3]@oldrest[z,:3,:3].T@rest[j,:3,:3]

rawmeta={a['name']:a for a in yaml.safe_load((C/'mm9_peasantf1_claude/source/mm9_lib/pfemale.model.yml').read_text())['animations']}
native={r['sprite_name'][-1]:sum(f['frame_length_raw'] for f in r['frames'])/16 for r in yaml.safe_load((R/'assets_dev/engine/rendering/sprite_frames/monsters/m373.yml').read_text())['sprites']}
configs={'Standing':('stand1',None),'Walk2':('Walk',native['w']),'Walking':('Walk',native['w']),
         'Jog':('run',None),'Hit':('Wince1',native['n']),'Fidget':('Fidget3',None),'Death':('Die1',None)}
def source_tracks(clip,n,loop):
    times=np.linspace(0,max(d.clip_times(clip)),n+1)
    T=[];Q=[]
    for t in times:
        p=d.sample(clip,t);T.append([p.get(j,d.rest[j])[0] for j in range(nd)]);Q.append([p.get(j,d.rest[j])[1] for j in range(nd)])
    T=np.array(T);Q=hemisphere(np.array(Q))
    if loop:
        for v in [T,Q]:v-=np.linspace(0,1,n+1)[:,None,None]*(v[-1]-v[0])
        intervals=np.diff(d.clip_times(clip));width=np.median(intervals)/max(times[-1],1e-8)*n
        sigma=np.clip(width*.66,1.05,2.4)
        for v in [T,Q]:v[:-1]=gaussian_filter1d(v[:-1],sigma,axis=0,mode='wrap');v[-1]=v[0]
    else:
        for v in [T,Q]:
            smooth_v=gaussian_filter1d(v,1.25,axis=0,mode='nearest')
            smooth_v[[0,-1]]=v[[0,-1]];v[:]=smooth_v
    return T,unit(Q)
def write(name,t,T,Q):
    a=dict(name=name,samplers=[],channels=[]);ia=g.add(t,5126,'SCALAR');g.j['accessors'][ia].update(min=[0],max=[float(t[-1])])
    for j in range(nb):
        for kind,values,ref in [('rotation',Q[:,j],Q0[j]),('translation',T[:,j],T0[j])]:
            if np.max(np.abs(values-ref))<1e-7:continue
            val=g.add(values,5126,'VEC4' if kind=='rotation' else 'VEC3');k=len(a['samplers'])
            a['samplers'].append(dict(input=ia,output=val,interpolation='LINEAR'))
            a['channels'].append(dict(sampler=k,target=dict(node=j,path=kind)))
    g.j['animations'].append(a)
metrics={};tracks={};durations={}
for role,(src,length) in configs.items():
    seconds=length or max(d.clip_times(src));durations[role]=seconds;n=round(seconds*60)
    loop=role in ('Standing','Walk2','Walking','Jog');move=role in ('Walk2','Walking','Jog')
    time=np.linspace(0,seconds,n+1);phase=np.arange(n+1)/n
    if role=='Walking':
        T,Q=tracks['Walk2'];tracks[role]=(T,Q);metrics[role]=metrics['Walk2'];write(role,time,T,Q);continue
    st,sq=source_tracks(src,n,loop);T=np.repeat(T0[None],n+1,axis=0);Q=np.repeat(Q0[None],n+1,axis=0)
    T[:,:nd]+=(st-D0)*k;Q[:,:nd]=sq
    for s,sgn in [('L',1),('R',-1)]:
        pre='FHP '+s+' '
        kn=idx[pre+'Calf'];pa=idx['FHP Pelvis'];b=rest[kn,:3,3].copy()
        b[[0,2]]=rest[pa,[0,2],3]+(drest[kn,[0,2],3]-drest[pa,[0,2],3])*k
        T[:,kn]+=rest[pa,:3,:3].T@(b-rest[kn,:3,3])
        wr=idx[pre+'Hand']
        wrist_delta=(Rotation.from_quat(Q0[wr]).inv()*Rotation.from_quat(Q[:,wr])).as_rotvec()
        theta=np.linalg.norm(wrist_delta,axis=1);limit,room=np.deg2rad([40,20])
        bounded=np.minimum(theta,limit)+room*np.tanh(np.maximum(theta-limit,0)/room)
        Q[:,wr]=(Rotation.from_quat(Q0[wr])*Rotation.from_rotvec(unit(wrist_delta)*bounded[:,None])).as_quat()
        # MPFB phalanges hinge across their individual knuckles. Share the donor mitten curl over three links.
        for f,name in enumerate(names5):
            j=idx[pre+('Finger0' if f==0 else 'Finger1')]
            rv=(Rotation.from_quat(DQ0[j]).inv()*Rotation.from_quat(sq[:,j])).as_rotvec()
            curl=np.linalg.norm(rv,axis=1)
            for seg,factor in enumerate((.42,.34,.24),1):
                i=idx[pre+name+str(seg)]
                amount=sgn*(np.deg2rad(3+f*1.6)+np.minimum(curl,1.5)*factor)
                Q[:,i]=(Rotation.from_quat(Q0[i])*Rotation.from_rotvec(np.c_[amount,0*amount,0*amount])).as_quat()
        # Skinning the original wrist and sleeve uses gradual axial roll over their length.
        for b,child,factor in [('UpperArm','Forearm',.20),('Forearm','Hand',.48)]:
            j=idx[pre+b+'Twist'];ci=idx[pre+child];axis=unit(T0[ci]);delta=(Rotation.from_quat(Q0[ci]).inv()*Rotation.from_quat(Q[:,ci])).as_rotvec()
            Q[:,j]=(Rotation.from_quat(Q0[j])*Rotation.from_rotvec((delta@axis*factor)[:,None]*axis)).as_quat()
    # Calibrate both shoe frames on the standing donor. Foot direction during walking comes from
    # the source's animated world rotation about that neutral sole, independent of the MM7 shin slope.
    _,fitted_rot=fk(T,Q)
    Dworld=asmat(sq)
    for j in range(1,nd):Dworld[:,j]=Dworld[:,d.parent[j]]@Dworld[:,j]
    for s in 'LR':
        for part in ('Foot','Toe0'):
            j=idx['FHP '+s+' '+part];par=ps[j]
            target=Dworld[:,j]@stand_world[j,:3,:3].T@rest[j,:3,:3]
            Q[:,j]=asquat(fitted_rot[:,par].transpose(0,2,1)@target);fitted_rot[:,j]=target
    # Transition one-shots to the actual standing pose.
    if not loop:
        ts,qs=tracks['Standing'];a=smooth(phase/.13)
        if role!='Death':a*=smooth((1-phase)/.13)
        T=ts[0]+(T-ts[0])*a[:,None,None];Q*=np.where((Q*qs[0]).sum(2,keepdims=True)<0,-1.,1.)
        Q=unit(qs[0]+(Q-qs[0])*a[:,None,None])
    if role=='Death':
        # The MM7 hair extends to the shoulder blades. Absorb part of the neck snap on the landing.
        for b in ('FHP Neck','FHP Head'):
            j=idx[b];r=(Rotation.from_quat(Q0[j]).inv()*Rotation.from_quat(Q[:,j])).as_rotvec()
            gain=1-.32*np.exp(-((phase-.47)/.23)**2);Q[:,j]=(Rotation.from_quat(Q0[j])*Rotation.from_rotvec(r*gain[:,None])).as_quat()
    if role in ('Hit','Fidget'):
        previous=np.array([original.world(original.sample(role,float(v*max(original.clip_times(role))))) for v in phase])
        envelope=smooth(phase/.14)*smooth((1-phase)/.16)
        for key in ('Spine2','Spine3','Neck','Head',*[s+' '+k for s in 'LR' for k in ('Clavicle','UpperArm','Forearm','Hand')]):
            b={'Spine2':'B_Spine1','Spine3':'B_Spine2'}.get(key,'B_'+key.replace(' ','_'))
            j=idx['FHP '+key];_,rots=fk(T,Q)
            adopt_rotation(Q,j,original_target(previous,b,j),envelope*(.72 if key.startswith('Spine') else .95),rots)
    if loop:
        for b,factor in [('Spine2',.30),('Neck',.88)]:
            j=idx['FHP '+b];_,rots=fk(T,Q);head=idx['FHP Head']
            forward=(rots[:,head]@rest[head,:3,:3].T)[:,:,2]
            pitch=np.arcsin(np.clip(forward[:,1],-1,1))*factor
            turn=Rotation.from_rotvec(np.c_[pitch,pitch*0,pitch*0]).as_matrix()
            adopt_rotation(Q,j,turn@rots[:,j],1.,rots)
    for side,sg in [('L',1),('R',-1)]:
        pre='FHP '+side+' ';oldpre='B_'+side+'_'
        _,rots=fk(T,Q);arm=idx[pre+'UpperArm']
        # The wide MM7 lining hangs clear of the skirt when the upper arm opens slightly.
        axis=(rots[:,idx['FHP Spine3']]@rest[idx['FHP Spine3'],:3,:3].T)[:,:,2]
        open_angle=.19 if side=='L' else .115
        if role=='Death':open_angle*=1-.60*smooth((phase-.35)/.32)
        turn=Rotation.from_rotvec(axis*np.broadcast_to(open_angle,(len(Q),))[:,None]*sg).as_matrix()
        adopt_rotation(Q,arm,turn@rots[:,arm],1.,rots)
        _,rots=fk(T,Q);hand=idx[pre+'Hand'];arm=idx[pre+'Forearm']
        reference=original_target(oldstand,oldpre+'Hand',hand)
        armold=original_target(oldstand,oldpre+'Forearm',arm)
        target=rots[:,arm]@armold.T@reference
        weight=np.full(len(Q),.85)
        if role in ('Hit','Fidget'):weight*=1-.84*envelope
        adopt_rotation(Q,hand,target,weight,rots)
    if role=='Death':
        resting=tracks['Standing'][1][0]
        for side in 'LR':
            for key,retained in [('UpperArm',.80),('Forearm',.44),('ForearmTwist',.38)]:
                j=idx['FHP '+side+' '+key]
                a=Rotation.from_quat(resting[j])
                dq=(a.inv()*Rotation.from_quat(Q[:,j])).as_rotvec()
                Q[:,j]=(a*Rotation.from_rotvec(dq*(1-(1-retained)*smooth(phase/.30))[:,None])).as_quat()
    # Obtain ankle goals and support phases from this donor/body pair. A rigid sole patch supplies the anchor.
    pos,rot=fk(T,Q);surface=skin(T,Q);floor=np.array([surface[:,mask,1].min(1) for mask in boots]).T
    if role!='Death':
        centre=-gaussian_filter1d(floor.min(1)[:-1],2.7,mode='wrap' if loop else 'nearest')
        lift=np.r_[centre,centre[0] if loop else centre[-1]]
        pelvis=idx['FHP Pelvis']
        if not move:
            for si,s in enumerate('LR'):
                j=idx['FHP '+s+' Calf'];pa=ps[j]
                dy=-floor[:,si]-lift
                T[:,j]+=rot[:,pa,1,:]*dy[:,None]
        if move:
            # Remove the bind pose's splayed stance. Keep the donor's measured hip-relative lateral excursion.
            for si,s in enumerate('LR'):
                foot=idx['FHP '+s+' Foot'];calf=idx['FHP '+s+' Calf'];toe=idx['FHP '+s+' Toe0']
                sole=surface[:,sole_points[si],:];marker=np.median(sole,axis=1)
                z=marker[:-1,2];dz=(np.roll(z,-1)-np.roll(z,1))*.5*n
                loaded=(floor[:-1,si]-floor[:-1,1-si]<.018)&(dz<-.12)
                if loaded.sum()<4:loaded=dz<np.quantile(dz,.32)
                # Center stance where the loaded shoe sweeps backwards, using circular mean to include the seam.
                center=(np.angle(np.exp(2j*np.pi*phase[:-1][loaded]).mean())/(2*np.pi))%1
                width=loaded.mean()*.5
                period=(phase-center+.5)%1-.5;inner=np.abs(period)<max(.115,width*.80)
                slope=-np.polyfit(period[inner],marker[inner,2],1)[0]
                metrics.setdefault(role,{})[s]=dict(centre=float(center),width=float(width),slope=float(slope))
        if move:
            estimates=[v['slope'] for v in metrics[role].values()]
            # Match travel over a support interval to one cycle at the actor's Standard wander or chase speed.

            stride=float(np.mean(estimates))
            assert .6 < stride < 3.5,(role,estimates)
            metrics[role]['stride']=stride
            goals=[]
            # Set both shoes' own sole height. While one leg supports the pelvis, the opposite shoe retains
            # the donor's measured clearance above its loaded position.
            for si,s in enumerate('LR'):
                pre='FHP '+s+' ';kn=idx[pre+'Calf'];ft=idx[pre+'Foot'];hi=idx[pre+'Thigh']
                marker=np.median(surface[:,sole_points[si],:],axis=1);r=metrics[role][s]
                period=(phase-r['centre']+.5)%1-.5;width=np.clip(r['width'],.14,.235);inner=np.abs(period)<=width*.8
                contact=smooth((width+.085-np.abs(period))/.085)
                goal=pos[:,ft].copy();goal[:,2]+=(np.median(marker[inner,2]+stride*period[inner])-stride*period-marker[:,2])*contact
                goal[:,0]+=(np.median(marker[inner,0])-marker[:,0])*contact
                # The last supporting toe and the next heel overlap during the transfer. Loading
                # is asymmetric when the two measured stance centres are more than half a cycle apart.
                other=metrics[role]['R' if s=='L' else 'L']['centre']
                extent=np.where(period<0,(r['centre']-other)%1,(other-r['centre'])%1)*.5+.013
                support=smooth((extent+.072-np.abs(period))/.072)
                target_y=np.maximum(0,floor[:,si]-np.min(floor[inner,si]))*(1-support)
                goal[:,1]+=target_y-floor[:,si];goals.append(goal)
                upper=np.linalg.norm(rest[kn,:3,3]-rest[hi,:3,3]);lower=np.linalg.norm(rest[ft,:3,3]-rest[kn,:3,3])
                # Keep 20 degrees of reserve for a well-conditioned knee at the furthest contact.
                reach=np.sqrt(upper**2+lower**2+2*upper*lower*np.cos(np.deg2rad(20)))
                lateral=np.linalg.norm((goal-pos[:,hi])[:,[0,2]],axis=1)
                lift=np.minimum(lift,goal[:,1]+np.sqrt(np.maximum(.001,reach**2-lateral**2))-pos[:,hi,1])
            lifted=gaussian_filter1d(lift[:-1],2.,mode='wrap');lift=np.r_[lifted,lifted[0]]-.007
            for si,s in enumerate('LR'):
                pre='FHP '+s+' ';kn=idx[pre+'Calf'];ft=idx[pre+'Foot'];hi=idx[pre+'Thigh']
                goal=goals[si].copy();goal[:,1]-=lift
                upper=np.linalg.norm(rest[kn,:3,3]-rest[hi,:3,3]);lower=np.linalg.norm(rest[ft,:3,3]-rest[kn,:3,3])
                for t in range(n+1):
                    H=pos[t,hi];K=pos[t,kn];A=pos[t,ft];v=goal[t]-H;axis=unit(v)
                    reach=np.clip(np.linalg.norm(v),abs(upper-lower)+.002,upper+lower-.001)
                    along=(upper**2-lower**2+reach**2)/(2*reach)
                    forward=rot[t,pelvis]@rest[pelvis,:3,:3].T@np.array([0.,0.,1.])
                    pole=unit(forward-axis*(forward@axis))
                    Knew=H+axis*along+pole*np.sqrt(max(0,upper**2-along**2));Anew=H+axis*reach
                    foot_frame=rot[t,ft]@rest[ft,:3,:3].T
                    shin_line=foot_frame@(rest[ft,:3,3]-rest[kn,:3,3])
                    Rk=swing(shin_line,Anew-Knew)@foot_frame@rest[kn,:3,:3]
                    par=ps[kn];T[t,kn]=rot[t,par].T@(Knew-pos[t,par])
                    Q[t,kn]=asquat(rot[t,par].T@Rk);Q[t,ft]=asquat(Rk.T@rot[t,ft])
        T[:,0,1]+=lift
    if role=='Death':
        # The fabric hangs from the MM7 belt. Carry its cut and circumference through the turn.
        pos,rot=fk(T,Q);pel=idx['FHP Pelvis']
        for j,b in enumerate(names[:nb]):
            if b!='XCOM_skirt' and not b.startswith(('xbk','xrt','xfr')):continue
            target=pos[:,pel]+(rot[:,pel]@rest[pel,:3,:3].T)@(rest[j,:3,3]-rest[pel,:3,3])
            nr=rot[:,pel]@rest[pel,:3,:3].T@rest[j,:3,:3];pa=ps[j]
            T[:,j]=np.einsum('tji,tj->ti',rot[:,pa],target-pos[:,pa])
            Q[:,j]=asquat(rot[:,pa].transpose(0,2,1)@nr);pos[:,j]=target;rot[:,j]=nr
        from settle import settle
        settle(T,Q,m,idx,ps,rest,fk,skin,phase)
    # The thigh follows the actual driven calf, including standing reactions and the final fallen pose.
    pos,rot=fk(T,Q)
    for s in 'LR':
        h=idx['FHP '+s+' Thigh'];kn=idx['FHP '+s+' Calf'];pa=ps[h]
        for t in range(n+1):
            line=rot[t,pa]@rest[pa,:3,:3].T@(rest[kn,:3,3]-rest[h,:3,3])
            diff=swing(line,pos[t,kn]-pos[t,h])
            Q[t,h]=asquat(rot[t,pa].T@diff@rot[t,h])
    if move:
        # Keep the width of the MM7 petticoat. Shape each ring of the bell as a unit around the
        # measured leg envelope, so the two layers keep their pleats and the skirt can clear a boot.
        pos,rot=fk(T,Q);skinpos=skin(T,Q);pel=idx['FHP Pelvis']
        # Let gravity keep the petticoat vertical. Rotate at the belt in yaw and translate with the hips.
        delta=rot[:,pel]@rest[pel,:3,:3].T;yaw=np.arctan2(delta[:,0,2],delta[:,2,2])
        basis=Rotation.from_rotvec(np.c_[0*yaw,yaw,0*yaw]).as_matrix()
        shin=np.isin(domin,[idx['FHP '+s+' '+k] for s in 'LR' for k in ('Foot','Calf','Toe0')])&(pr['positions'][:,1]>.155)
        rel=np.einsum('tji,tvj->tvi',basis,skinpos[:,shin]-pos[:,pel,None])
        plus=gaussian_filter1d(rel[:-1,:,2].max(1),2,mode='wrap')
        minus=gaussian_filter1d(-rel[:-1,:,2].min(1),2,mode='wrap')
        ext=np.c_[np.r_[plus,plus[0]],np.r_[minus,minus[0]]]
        front=np.clip((ext[:,0]-.12)/.77,-.08,.61);back=np.clip((ext[:,1]-.12)/.77,-.08,.61)
        for j,b in enumerate(names[:nb]):
            if b!='XCOM_skirt' and not b.startswith(('xbk','xrt','xfr')):continue
            local=rest[j,:3,3]-rest[pel,:3,3];h=np.clip((1.-rest[j,1,3])/.76,0,1)
            station=rest[j,:3,3]-rest[idx['XCOM_skirt'],:3,3]
            direction=station[2]/max(.001,np.linalg.norm(station[[0,2]]));f=(1+direction)*.5
            tilt=(back*(1-f)-front*f)*(.74 if role=='Jog' else 1.)
            turn=Rotation.from_rotvec(np.c_[tilt,0*tilt,0*tilt]).as_matrix()
            # The leading and trailing pleats swing from the waist. Each panel keeps its length and
            # carries both lining and skirt. The petticoat clears the running toes at the ends of the stride.
            pivot=rest[idx['XCOM_skirt'],:3,3]-rest[pel,:3,3]
            w=pivot+np.einsum('tij,j->ti',turn,local-pivot)
            w[:,1]+=(.19 if role=='Jog' else .072)*h*(.45+.55*abs(direction))
            new=pos[:,pel]+np.einsum('tij,tj->ti',basis,w)
            nr=basis@turn@rest[j,:3,:3];pa=ps[j]
            T[:,j]=np.einsum('tji,tj->ti',rot[:,pa],new-pos[:,pa])
            Q[:,j]=asquat(rot[:,pa].transpose(0,2,1)@nr);pos[:,j]=new;rot[:,j]=nr
    # Give the dropped lining a gravity response around its cuff. All three columns on a sleeve
    # rotate about the same wrist frame to keep the lining continuous at their shared edges.
    pos,rot=fk(T,Q)
    up=np.array([0.,1.,0.])
    for side in 'LR':
        arm=idx['FHP '+side+' Forearm']
        delta=rot[:,arm]@rest[arm,:3,:3].T
        cuff=idx[f'Sleeve_{side}1_0'];pivot=pos[:,cuff]
        low=skin(T,Q) if role=='Death' else None
        # The whole bell hangs from its cuff. Once the forearm reaches the floor, lay the
        # lining along the plane using its available drop from cuff to floor.
        goal=-np.einsum('tij,j->ti',delta,up)
        if role=='Death':
            base=low[:,np.isin(domin,[idx['FHP Head'],idx['FHP Spine2'],idx['FHP Spine3'],idx['FHP Pelvis']]),1].min(1)
            back=np.minimum(np.maximum(base,-.10),.12)
            hang=rest[cuff,1,3]-pr['positions'][np.char.startswith(np.array(names)[domin],'Sleeve_'+side),1].min()
            free=np.clip((pivot[:,1]-back-.025)/hang,0,1)
            away=pos[:,arm]-pos[:,idx['FHP Pelvis']];away[:,1]=0;away=unit(away)
            lying=smooth((phase-.34)/.20)
            folded=away*np.sqrt(1-free**2)[:,None]-free[:,None]*up
            goal=unit(goal*(1-lying[:,None])+folded*lying[:,None])
        else:
            gravity=.16 if move else .09
            goal=unit(goal*(1-gravity)-gravity*up)
        rv=np.array([Rotation.from_matrix(swing(-v@up,target)).as_rotvec() for v,target in zip(delta,goal)])
        rv=gaussian_filter1d(rv,2,axis=0,mode='wrap' if loop else 'nearest')
        if role=='Death':
            # Beyond this fold the inside and outside of the wide cuff collapse into each other.
            # The final floor fit uses the shoulder's reach to put the sleeve beside the body.
            rv*=np.minimum(1,np.deg2rad(40)/np.maximum(1e-8,np.linalg.norm(rv,axis=1)))[:,None]
        turn=Rotation.from_rotvec(rv).as_matrix()
        for col in range(3):
            j=idx[f'Sleeve_{side}{col}_0']
            nr=turn@delta@rest[j,:3,:3]
            Q[:,j]=asquat(rot[:,arm].transpose(0,2,1)@nr)
            goalpos=pivot+np.einsum('tij,tj->ti',turn,pos[:,j]-pivot)
            T[:,j]=np.einsum('tji,tj->ti',rot[:,arm],goalpos-pos[:,arm])
    veil=idx['Veil_End'];chest=idx['FHP Spine3'];hd=idx['FHP Head']
    rel=rot[:,chest].transpose(0,2,1)@rot[:,hd]@rest[hd,:3,:3].T@rest[chest,:3,:3]
    lag=gaussian_filter1d(Rotation.from_matrix(rel).as_rotvec(),3,axis=0,mode='wrap' if loop else 'nearest')
    Q[:,veil]=asquat(Rotation.from_rotvec(lag*.24).as_matrix()@asmat(Q0[veil]))
    from drape import drape
    drape(T,Q,m,idx,ps,rest,fk,skin,loop,role)
    if role=='Death':
        from settle import land
        land(T,Q,m,idx,ps,rest,fk,skin,phase)
    # Floor from evaluated skin. The lowest point moves from shoe to cloth/body as the death lands.
    surf=skin(T,Q);low=surf[:,:,1].min(1);T[:,0,1]-=low
    Q=hemisphere(Q)
    if loop:Q[-1]=Q[0];T[-1]=T[0]

    tracks[role]=(T,Q);write(role,time,T,Q)
    print(role,'seconds',round(seconds,3),'raw floor correction mm',(np.array([low.min(),low.max()])*1000).round(2).tolist(),flush=True)
T,Q=tracks['Death'];write('Dead',np.array([0.,1.]),T[[-1,-1]],Q[[-1,-1]])
for node in g.j['nodes']:
    node['name']={'FHP Spine1':'B_Spine','FHP Neck':'B_Neck','FHP Head':'B_Head'}.get(node['name'],node['name'])
g.compact();g.save(Path(sys.argv[1]) if len(sys.argv)>1 else P/'export/mm7_m372.glb')
(P/'work/motion_fit.json').write_text(json.dumps(metrics,indent=2))
receipt={}
for role,(src,_) in configs.items():
    a=rawmeta[src];receipt[role]=dict(donor=src,seconds=durations[role],events=[dict(event=e['event'],seconds=durations[role]*e['timeMs']/a['durationMs']) for e in a['events']])
receipt['Dead']=dict(donor='Die1 terminal pose',seconds=1.,events=[])
(P/'integration/clip_timings.json').write_text(json.dumps(receipt,indent=2))
