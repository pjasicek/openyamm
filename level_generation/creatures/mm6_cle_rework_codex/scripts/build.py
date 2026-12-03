"""Bake fitted MM9 motion, MM6 cloth and staff corrections into the preserved game LODs and materials."""
import hashlib
import arm_fit
import feet_fit
import shutil
import yaml
from rig import *
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import PchipInterpolator

def mix(a,b,f):
    first=Rot.from_matrix(a)
    rotation=(first.inv()*Rot.from_matrix(b)).as_quat()
    rotation=np.atleast_2d(rotation)
    if rotation[0,3]<0:rotation[0]*=-1
    for i in range(1,len(rotation)):
        if rotation[i-1]@rotation[i]<0:rotation[i]*=-1
    length=np.linalg.norm(rotation[:,:3],axis=1)
    angle=2*np.arctan2(length,rotation[:,3])
    vec=rotation[:,:3]*(angle/np.maximum(length,1e-10))[:,None]
    return (first*Rot.from_rotvec(vec*np.asarray(f).reshape(-1,1))).as_matrix()
def swing(a,b):
    a=unit(a);b=unit(b);c=np.cross(a,b)
    return Rot.from_rotvec(unit(c)*np.arctan2(np.linalg.norm(c),a@b)).as_matrix() if np.linalg.norm(c)>1e-8 else np.eye(3)
def pose_at(src,role,times):
    anim=next(a for a in src.doc['animations'] if a['name']==role)
    return gates.C.T@src.pose(anim,times)
def duration(src,role):
    return next(float(e) for n,a,b,e in src.clips() if n==role)
def export():
    native=gates.Glb(BASE);donor=gates.Glb(DONOR)
    g=Glb(P/'work/atlas_lods.glb')
    names,rest,parent,halfpairs=bind(g);doc=g.json
    nold=len(native.nodes); oldrest=gates.C.T@native.rest
    od=pose_at(native,'Standing',[0])[0]
    dd=pose_at(donor,'Standing',[0])[0]
    native_ref=oldrest[:,:3,:3].transpose(0,2,1)@rest[:nold,:3,:3]
    deck=yaml.safe_load((CROOT/'mm9_evilsorcerer_claude/source/es1/es1.model.yml').read_text())
    assert hashlib.sha256((CROOT.parents[1]/deck['source']['path']).read_bytes()).hexdigest()==deck['source']['sha256']
    bindings=yaml.safe_load((P/'work/before_rework/actors.yml').read_text())
    impact=bindings['actors'][0]['animation']['events']['attack_ranged']['impact']
    roles={'Standing':'Standing','Walking':'Walking','Jog':'Running','Running':'Running','Fidget':'Fidget',
           'Attack':'AttackRanged','Cast':'AttackMelee','Hit':'Hit','Death':'Death','Dead':'Dead'}
    doc['animations']=[]
    skeleton=Model(g)
    staff=names.index('Staff'); left=names.index('LeftHand'); right=names.index('RightHand')
    pelvis=names.index('Hips'); iroot=names.index('Scene Root')
    # Staff coordinates are read from the attachment, including its mesh-node transform.
    prop_model=Model(Glb(P/'work/before_rework/mm6_cle_staff.glb'))
    prop=prop_model.skinned_positions(prop_model.world({}))[0][0]
    outcome={}
    for role,clip in roles.items():
        end=duration(native,role)
        if role=='Walking':end=.75
        if role=='Jog':end=.50
        source_end=duration(donor,clip)
        times=np.unique(np.r_[np.linspace(0,end,round(end*48)+1),[impact] if role in ('Attack','Cast') else []])
        if role=='Jog':times=gates.sample_grid(0,end,96)
        phases=times/end
        nt=phases*duration(native,role)
        # Match the source contact key to the release required by the MM6 runtime.
        dt=np.interp(times,[0,impact,end],[0,.833 if role=='Attack' else .36,source_end]) if role in ('Attack','Cast') else phases*source_end
        if role=='Attack':
            dt=PchipInterpolator([0,.27,impact,.82,end],[0,.24,.833,1.30,source_end])(times)
        original=pose_at(native,role,nt)
        ds=pose_at(donor,clip,dt)
        nr=original[:,:,:3,:3]@native_ref
        nn=len(names);nf=len(times)
        world=np.broadcast_to(np.eye(4),(nf,nn,4,4)).copy()
        p0=rest[:,:3,3]
        local=np.linalg.inv(rest[np.maximum(parent,0)])@rest
        local[np.array(parent)<0]=rest[np.array(parent)<0]
        rot=world[:,:,:3,:3]
        for old,dname in MAP.items():
            i=names.index(old);j=donor.names[dname]
            delta=ds[:,j,:3,:3]@dd[j,:3,:3].T
            target=delta@(od[i,:3,:3]@native_ref[i])
            gain=1.
            if role in ('Death','Dead'):
                # The MM6 corpse is face down with the staff beside it. Preserve this silhouette and cloth settle.
                gain=.25*(1-phases)**2 if role=='Death' else 0.
            elif old.startswith('Left') and any(part in old for part in ('Arm','Hand','Shoulder')):
                # A casting donor has two free hands. Preserve our staff's authored carry and release.
                gain=.18 if role=='Attack' else .12
                if old=='LeftHand':gain=0.
            elif role=='Cast' and old.startswith('Right') and ('Arm' in old or 'Hand' in old):gain=.38
            elif role=='Attack' and old in ('Spine02','Spine01','Spine','neck','Head'):
                gain=.65 if old in ('Spine02','Spine01','Spine') else .42
            elif role in ('Attack','Hit') and old.startswith('Right') and any(part in old for part in ('Arm','Hand','Shoulder')):
                gain=.43 if role=='Attack' else .6
            elif role=='Standing':gain=.65
            if role in ('Attack','Cast','Hit','Jog','Running') and old.endswith(('Arm','Hand','Shoulder')):
                # Retain the native carry relative to the moving ribcage; a fixed world shoulder tears the mantle.
                chest=names.index('Spine')
                carry=rot[:,chest]@nr[:,chest].transpose(0,2,1)@nr[:,i]
                authored=mix(nr[:,i],carry,.62 if old!='LeftHand' else .12)
            else: authored=nr[:,i]
            rot[:,i]=mix(authored,target,gain)
        upper=names.index('Spine')
        if role not in ('Dead','Death','Standing'):
            # A free-handed sorcerer can cross his wrists. Keep the cleric's arms on their own side of the cloak.
            for full in ('Left','Right'):
                for seg in ('Shoulder','Arm','ForeArm','Hand'):
                    i=names.index(full+seg)
                    neutral=rot[:,upper]@rest[upper,:3,:3].T@oldrest[upper,:3,:3]@od[upper,:3,:3].T@od[i,:3,:3]@native_ref[i]
                    if full=='Left' and seg=='Hand':continue
                    gain=(.39 if role=='Attack' else .47 if role=='Fidget' else .64) if seg in ('Arm','ForeArm') else .82
                    rot[:,i]=mix(neutral,rot[:,i],gain)
        if role in ('Walking','Jog','Running'):
            # Increase sagittal thigh travel to match the faster MM6 approach speed.
            for s in ('Left','Right'):
                ii=names.index(s+'UpLeg')
                axis=unit(p0[names.index(s+'Leg')]-p0[ii])
                vec=rot[:,ii]@rest[ii,:3,:3].T@axis
                angle=np.unwrap(np.arctan2(-vec[:,2],-vec[:,1]))
                delta=Rot.from_rotvec(np.c_[(angle-angle.mean())*(.52 if role=='Jog' else .34),np.zeros(nf),np.zeros(nf)]).as_matrix()
                rot[:,ii]=delta@rot[:,ii]
        upper=names.index('Spine')
        ix=names.index('Bip01 Spine3');j=donor.names['Bip01 Spine3']
        rot[:,ix]=rot[:,upper]@rest[upper,:3,:3].T@rest[ix,:3,:3]
        rot[:,iroot]=rest[iroot,:3,:3]
        for i in [i for i in range(nn) if names[i].startswith('Cloak')]:
            # Keep the cloth solver's relative turns in the moving chest frame.
            rot[:,i]=rot[:,upper]@nr[:,upper].transpose(0,2,1)@original[:,i,:3,:3]
        for i in skeleton.order:
            par=parent[i]
            if names[i] in ('Cleric','Cleric_Rig'):rot[:,i]=rest[i,:3,:3]
            elif i not in (ix,iroot) and names[i] not in MAP and not names[i].startswith('Cloak'):
                rr=local[i,:3,:3]
                if names[i].startswith('Bip01 R ') and any(f in names[i] for f in FINGERS) and 'Tip' not in names[i]:
                    # Drive the relaxed hand from the donor's incremental knuckle flexion.
                    digit=names[i].split()[-1];dj=donor.names['Bip01 R '+digit+('1' if digit in FINGERS else '')]
                    dp=donor.parents[dj]
                    base=dd[dp,:3,:3].T@dd[dj,:3,:3]
                    turn=Rot.from_matrix(base.T@ds[:,dp,:3,:3].transpose(0,2,1)@ds[:,dj,:3,:3]).as_rotvec()
                    # MPFB flexion is local X; its sign depends on the donor's curl axis.
                    amp=np.linalg.norm(turn,axis=1).clip(0,.35)*.34
                    rr=rr@Rot.from_rotvec(amp[:,None]*np.array([1.,0,0])).as_matrix()
                rot[:,i]=rot[:,par]@rr if par>=0 else rr
            trans=local[i,:3,3]
            if par>=0:world[:,i,:3,3]=world[:,par,:3,3]+rot[:,par]@trans
            else:world[:,i,:3,3]=trans
            if i==pelvis:
                j=donor.names['Bip01 Pelvis']
                move=(ds[:,j,:3,3]-dd[j,:3,3])*.79
                ref=original[:,i,:3,3]-od[i,:3,3]
                gain=.8 if role not in ('Death','Dead') else 0.
                world[:,i,:3,3]=od[i,:3,3]+move*gain+ref*(1-gain)
        for i in [i for i in range(nn) if names[i].startswith('Cloak')]:
            offset=original[:,i,:3,3]-original[:,upper,:3,3]
            world[:,i,:3,3]=world[:,upper,:3,3]+(rot[:,upper]@nr[:,upper].transpose(0,2,1)@offset[:,:,None]).squeeze(2)
        # The old cape springs pulled adjacent hem chains apart during the fall. Keep their broad sweep
        # and carry a greater part of the mantle with the chest as the body rolls onto its front.
        for i in [i for i in range(nn) if names[i].startswith('Cloak')]:
            chestrot=rot[:,upper]@rest[upper,:3,:3].T
            rigid=chestrot@rest[i,:3,:3]
            ratio=(.5+.5*phases[:,None]) if role=='Death' else 1. if role=='Dead' else .85 if role in ('Running','Jog') else .94
            rot[:,i]=mix(rigid,rot[:,i],ratio)
            anchor=world[:,upper,:3,3]+chestrot@(p0[i]-p0[upper])
            world[:,i,:3,3]=anchor+ratio*(world[:,i,:3,3]-anchor)
        feet_fit.fit(world,rest,names,skeleton.primitives[0],skeleton.joints,phases,role)
        arm_fit.fit(world,rest,names,od,native_ref,role,phases)
        def twist_helpers():
            for helper,(a,b) in halfpairs.items():
                r0=rot[:,a]@rest[a,:3,:3].T@rest[b,:3,:3]
                rot[:,helper]=mix(r0,rot[:,b],.5)
                world[:,helper,:3,3]=world[:,b,:3,3]
        twist_helpers()
        # Plant the lowest sole (the whole lying mesh in the fall), then correct any pole angle that buries the butt.
        primitive=skeleton.primitives[0]
        jn=np.array([names[j] for j in skeleton.joints])[primitive['joints']]
        boot_joints=[s+n for s in ('Left','Right') for n in ('ToeBase','Foot','Leg')]
        feet=(primitive['positions'][:,1]<.18)&((np.isin(jn,boot_joints)*primitive['weights']).sum(1)>.55)
        cloak=np.array([i for i,n in enumerate(names) if n.startswith('Cloak')])
        factor=np.array([int(names[i][-1])/3 for i in cloak])
        by_joint=np.zeros(len(skeleton.joints))
        for i,k in zip(cloak,factor):by_joint[skeleton.joints.index(i)]=k
        hem_weight=(by_joint[primitive['joints']]*primitive['weights']).sum(1)
        hem=hem_weight>.3
        group=[left,staff,names.index('Socket_Staff_Head')]+[i for i in range(nold,nn) if names[i].startswith('Bip01 L ') and any(f in names[i] for f in FINGERS)]
        if role in ('Death','Dead'):
            # Recover the prone staff orientation progressively through the fall.
            phase=np.ones(nf) if role=='Dead' else np.clip((phases-.81)/.16,0,1)
            phase=phase*phase*(3-2*phase)
            desired=mix(rot[:,staff],original[:,staff,:3,:3],phase)
            adjust=desired@rot[:,staff].transpose(0,2,1)
            centre=world[:,left,:3,3].copy()
            for i in group:
                world[:,i,:3,3]=centre+(adjust@(world[:,i,:3,3]-centre)[:,:,None]).squeeze(2)
                rot[:,i]=adjust@rot[:,i]
        lowest=[]
        for t in range(nf):
            xyz=skeleton.skinned_positions(world[t])[0][0]
            isfall=role in ('Death','Dead')
            low=xyz[~hem,1].min() if isfall else xyz[feet,1].min()
            if not isfall:low-=.0015 if role=='Jog' else .00055
            world[t,iroot,:3,3]-=[0,low,0]
            for i in skeleton.order:
                if i not in (iroot,names.index('Cleric_Rig'),names.index('Cleric')):world[t,i,1,3]-=low
            if hem.any():
                lift=max(0.,np.max((low-xyz[hem,1]+.002)/hem_weight[hem]))
                world[t,cloak,1,3]+=lift*factor
            sp=world[t,staff];points=prop@sp[:3,:3].T+sp[:3,3];bottom=points[np.argmin(points[:,1])]
            locomotion=role in ('Walking','Jog','Running','Hit')
            if bottom[1]<.018 or locomotion:
                origin=world[t,left,:3,3];vec=bottom-origin
                height=min(max(origin[1]-.026,0),np.linalg.norm(vec))
                horizontal=vec[[0,2]]
                if locomotion:
                    # Carry the butt outboard at a consistent tilt, clear of the legs and floor.
                    horizontal=np.array([.70,-.82])
                    height=min(height,np.linalg.norm(vec)*.88)
                elif np.linalg.norm(horizontal)<.02:horizontal=np.array([.7,-1.])
                along=unit(horizontal)*np.sqrt(max(0.,vec@vec-height**2))
                adjust=swing(vec,np.array([along[0],-height,along[1]]))
                for i in group:
                    world[t,i,:3,3]=origin+adjust@(world[t,i,:3,3]-origin)
                    rot[t,i]=adjust@rot[t,i]
            lowest.append(low)
        if role in ('Walking','Attack','Jog'):
            raw=rot[:,left].copy()
            smooth=arm_fit.smooth(raw,2.1 if role=='Jog' else 1.05)
            delta=smooth@raw.transpose(0,2,1);centre=world[:,left,:3,3].copy()
            for i in group:
                world[:,i,:3,3]=centre+(delta@(world[:,i,:3,3]-centre)[:,:,None]).squeeze(2)
                rot[:,i]=delta@rot[:,i]
        twist_helpers()
        # Convert world-space keys back to the fitted parent frames, keeping the bind offsets of rigid links.
        lm=world.copy()
        for i,par in enumerate(parent):
            if par>=0:lm[:,i]=np.linalg.inv(world[:,par])@world[:,i]
        anim={'name':role,'channels':[],'samplers':[]}
        def channel(i,path,values,kind):
            baseline=np.asarray(doc['nodes'][i][path])
            if np.allclose(values,baseline,atol=1e-5):return
            key=tacc
            if np.max(abs(values-values[:1]))<1e-6:
                values=values[:1];key=tzero
            acc=g.append_accessor(values,kind)
            anim['channels'].append({'sampler':len(anim['samplers']),'target':{'node':i,'path':path}})
            anim['samplers'].append({'input':key,'output':acc,'interpolation':'LINEAR'})
        tacc=g.append_accessor(times,'SCALAR');tzero=g.append_accessor(np.array([0]),'SCALAR')
        for i in range(nn):
            q=Rot.from_matrix(lm[:,i,:3,:3]).as_quat()
            sign=np.r_[1,np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))]
            channel(i,'rotation',q*sign[:,None],'VEC4')
            channel(i,'translation',lm[:,i,:3,3],'VEC3')
        if all(s['input']!=tacc for s in anim['samplers']):
            i=iroot; chan=next((x for x in anim['channels'] if x['target']=={'node':i,'path':'translation'}),None)
            sampler={'input':tacc,'output':g.append_accessor(lm[:,i,:3,3],'VEC3'),'interpolation':'LINEAR'}
            if chan:anim['samplers'][chan['sampler']]=sampler
            else:
                anim['channels'].append({'sampler':len(anim['samplers']),'target':{'node':i,'path':'translation'}})
                anim['samplers'].append(sampler)
        doc['animations'].append(anim)
        outcome[role]=dict(donor=clip,duration=end,source_duration=source_end,floor_correction=list(map(float,[min(lowest),max(lowest)])))
    target=P/'export/mm6_cle.glb'
    g.write(target)
    shutil.copyfile(P/'work/before_rework/mm6_cle_staff.glb',P/'export/mm6_cle_staff.glb')
    (P/'work/roles.json').write_text(json.dumps(outcome,indent=2))
    print(target)
if __name__=='__main__':export()

