"""Bake the free hand, wrist helpers, separated look hierarchy, native contact and floor on the fitted soldier."""
from common import *
from glb_pose import slerp
from scipy.ndimage import gaussian_filter1d
import json
import lunge
sys.path.insert(0,str(ROOT.parents[2]/'tools'))
from merge_head_material import compact
g=Glb(ROOT/'work/garment.glb'); m=Model(Glb(ROOT/'work/clips.glb')); ns=names(m.glb)
old=Model(Glb(BODY)); oldnames=names(old.glb); bind=m.world({}); target_rest=Model(g).world({})
pb=m.glb.json['nodes']; nodes=g.json['nodes']
def change_parent(i,src,dst):
    nodes[src]['children'].remove(i); nodes[dst].setdefault('children',[]).append(i); trs(nodes[i],np.linalg.solve(bind[dst],bind[i]))
neck=ns['Bip01 Neck']; chest=ns['Bip01 Spine3']
for side in ('L','R'): change_parent(ns['Bip01 '+side+' Clavicle'],neck,chest)
# The head-look overlay may turn the neck while both shoulders still follow the authored clavicle keys.
for n in nodes:
    n['name']=n['name'].replace('B_L_','Bip01 L ').replace('B_R_','Bip01 R ')
rc=Rotation.from_matrix
qmat=lambda q: Rotation.from_quat(q).as_matrix()
def turn(w,loc,i,D):
    loc[i][1]=rc(np.linalg.inv(w[m.parent[i],:3,:3])@D@w[i,:3,:3]).as_quat()
def blendrot(a,b,t): return qmat(slerp(rc(a).as_quat(),rc(b).as_quat(),t))
pre=old.world(old.sample('Standing',0)); oldbind=old.world({})
lup,lfore,lhand=(ns['Bip01 L '+x] for x in ('UpperArm','Forearm','Hand'))
sword=ns['Sword']; right=ns['Bip01 R Hand']; pelvis=ns['Bip01 Pelvis']
free_angles={}
for k,i in oldnames.items():
    if 'B_L_Finger' in k:
        pose=old.sample('Standing',0)[i][1]
        free_angles[i]=(Rotation.from_quat(old.rest[i][1]).inv()*Rotation.from_quat(pose)).as_rotvec()
weapon=Model(Glb(SWORD)).primitives[0]['positions']
out=Model(g); joints=out.joints
for c in m.clips:
    duration=max(m.clip_times(c))
    times=np.array(m.clip_times(c))
    T=[]; Q=[]; floor=[]
    for t in times:
        loc=m.sample(c,t); w=m.world(loc)
        if c=="Attack": w=lunge.apply(m,ns,loc,w,t,turn)
        # Free arm returns toward the unarmed neutral hang in guard poses. In a gait it counter-swings with the legs.
        amt={'Standing':.80,'Fidget':.40,'Walking':.78,'Jog':.65,'Running':.65,'Sprint':.65,'Attack':.52,'Hit':.30,'Death':0,'Dead':0}[c]
        if c in ('Attack','Fidget','Hit','Death'):
            fade=min(1.,t/.15,(duration-t)/.20 if c!='Death' else 1.)
            amt=.8+(amt-.8)*max(0,fade)
        for i,j,ko,kn in [(lup,lfore,'UpperArm','Forearm'),(lfore,lhand,'Forearm','Hand')]:
            vec=w[j,:3,3]-w[i,:3,3]
            dest=unit(pre[oldnames['B_L_'+kn],:3,3]-pre[oldnames['B_L_'+ko],:3,3])
            # Use the torso's change of facing but leave the arm free of the shield's centre grip.
            first=m.world(m.sample('Standing',0))
            dest=w[chest,:3,:3]@first[chest,:3,:3].T@dest
            if c in ('Walking','Jog','Running','Sprint'):
                prev=m.world(m.sample(c,float((t+duration/2)%duration)))
                donor_swing=prev[ns['Bip01 R '+kn],:3,3]-prev[ns['Bip01 R '+ko],:3,3]
                dest=unit(.5*dest+.5*unit(donor_swing)*[-1,1,1])
            D=Rotation.from_rotvec(rc(swing(vec,dest)).as_rotvec()*amt).as_matrix()
            turn(w,loc,i,D); w=m.world(loc)
        # Leave room for the length of the unshielded gauntlet beside the tabard, including the fall.
        lateral=unit(w[lup,:3,3]-w[ns['Bip01 R UpperArm'],:3,3])
        mid=(w[lup,:3,3]+w[ns['Bip01 R UpperArm'],:3,3])*.5
        wrist=w[lhand,:3,3]; elbow=w[lfore,:3,3]; shoulder=w[lup,:3,3]
        extra=max(0.,.325-(wrist-mid)@lateral,.28-(elbow-mid)@lateral)
        turn(w,loc,lup,swing(wrist-shoulder,wrist-shoulder+extra*lateral))
        w=m.world(loc)
        if c in ('Death','Dead'):
            # The soldier dies with his shield propped up. Let the empty arm settle beside him
            # and lay the sword hand down beyond the hip. Preserve the donor blade's flat roll.
            fall=1. if c=='Dead' else np.clip((t-.35)/.31,0,1)
            settle=fall**2*(3-2*fall)
            for side,elbow_ray,hand_ray in [('L',[.13,-.23,.09],[.19,-.085,.095]),('R',[-.20,-.06,.14],[-.18,-.065,-.14])]:
                upper,fore,hand=[ns['Bip01 '+side+' '+part] for part in ('UpperArm','Forearm','Hand')]
                original=w[hand,:3,:3].copy()
                for base,end,ray in [(upper,fore,elbow_ray),(fore,hand,hand_ray)]:
                    D=swing(w[end,:3,3]-w[base,:3,3],np.array(ray))
                    turn(w,loc,base,Rotation.from_rotvec(rc(D).as_rotvec()*settle).as_matrix()); w=m.world(loc)
                if side=='L':
                    knuckle=ns['B_L_Finger2']
                    hand_axis=w[knuckle,:3,3]-w[hand,:3,3]
                    D=swing(hand_axis,np.array([.8,-.12,.35]))
                    turn(w,loc,hand,Rotation.from_rotvec(rc(D).as_rotvec()*settle).as_matrix())
                else:
                    loc[hand][1]=rc(np.linalg.solve(w[fore,:3,:3],original)).as_quat()
                w=m.world(loc)
        # Ease open fingers around a loose half curl; no shield part or grip constraint.
        curl=.56+(.13*np.sin(2*np.pi*t/duration) if c in ('Fidget','Walking','Jog','Sprint','Running') else 0)
        for i,v in free_angles.items():
            loc[i][1]=(Rotation.from_quat(m.rest[i][1])*Rotation.from_rotvec(curl*v)).as_quat()
        w=m.world(loc)
        # Swivel in the forearm instead of shearing the skin at the wrist.
        for side in ('L','R'):
            fore=ns['Bip01 '+side+' Forearm']; hand=ns['Bip01 '+side+' Hand']; tw=ns['B_'+side+'_ForearmTwist']
            local=np.linalg.inv(w[fore,:3,:3])@w[hand,:3,:3]@np.linalg.inv(bind[hand,:3,:3])@bind[fore,:3,:3]
            q=rc(local).as_quat(); axis=unit(bind[fore,:3,:3].T@(bind[hand,:3,3]-bind[fore,:3,3]))
            twist=2*np.arctan2(np.dot(q[:3],axis),q[3]); twist=(twist+np.pi)%(2*np.pi)-np.pi
            # Roll the forearm about elbow-to-wrist without changing either endpoint or the sword's world transform.
            carry=np.clip(twist*.72,-1.32,1.32)
            wanted=w[hand,:3,:3].copy()
            foreq=Rotation.from_quat(loc[fore][1])*Rotation.from_rotvec(axis*carry)
            loc[fore][1]=foreq.as_quat(); w=m.world(loc)
            qgoal=rc(np.linalg.solve(w[fore,:3,:3],wanted))
            qrest=Rotation.from_quat(m.rest[hand][1])
            delta=(qrest.inv()*qgoal).as_rotvec(); mag=np.linalg.norm(delta)
            if mag>np.radians(50):
                limit=np.radians(50)+np.radians(9)*np.tanh((mag-np.radians(50))/np.radians(9))
                qgoal=qrest*Rotation.from_rotvec(delta*(limit/mag))
            loc[hand][1]=qgoal.as_quat()
            loc[tw][1]=(Rotation.from_rotvec(axis*(-.4*carry))*Rotation.from_quat(m.rest[tw][1])).as_quat()
            w=m.world(loc)
        if c=='Attack':
            # Lift the guard beyond the advancing left knee during recovery. Lunge, contact and tip arc stay authored.
            gain=np.sin(np.pi*np.clip((t-.395)/.35,0,1))**2
            arm=ns['Bip01 R UpperArm']; ray=w[right,:3,3]-w[arm,:3,3]
            turn(w,loc,arm,swing(ray,ray+np.array([-.02,.14,.12])*gain))
        w=m.world(loc); positions=m.skinned_positions(w)[0][0]
        if c in ('Death','Dead'):
            # The sword settles on its flat beside the right arm. Lift the arm about the shoulder only while
            # the full blade or crossguard would pass through the support plane of the lying body.
            points=weapon@w[sword,:3,:3].T+w[sword,:3,3]
            base=ns['Bip01 R UpperArm']; origin=w[base,:3,3]
            level=positions[:,1].min()+.014
            if points[:,1].min()<level:
                ray=points[points[:,1].argmin()]-origin; ray[1]=0
                axis=unit(np.cross(ray,[0,1,0]))
                low,high=0.,.65
                for _ in range(12):
                    mid=(low+high)*.5
                    moved=(points-origin)@Rotation.from_rotvec(axis*mid).as_matrix().T+origin
                    if moved[:,1].min()<level: low=mid
                    else: high=mid
                turn(w,loc,base,Rotation.from_rotvec(axis*high).as_matrix())
                w=m.world(loc); positions=m.skinned_positions(w)[0][0]
        floor.append(positions[:,1].min())
        tr=np.array([loc[i][0] for i in joints]); rot=np.array([loc[i][1] for i in joints])
        for side in ('L','R'):
            i=ns['Bip01 '+side+' Clavicle']; rel=np.linalg.solve(w[chest],w[i]); k=joints.index(i); tr[k]=rel[:3,3]; rot[k]=rc(rel[:3,:3]).as_quat()
        T.append(tr); Q.append(rot)
    T,Q=np.array(T),np.array(Q); lows=np.array(floor)
    # Keep authored flight between footfalls and flatten body penetration through the map floor.
    if c in ('Jog','Running','Sprint'):
        ideal=np.clip(lows,0,.045)
    elif c=='Death':
        ideal=np.clip(lows,0,.012); ideal[-1]=0
    else: ideal=np.zeros_like(lows)
    lift=ideal-lows; filtered=gaussian_filter1d(lift,.7,mode='wrap' if c in ('Standing','Walking','Jog','Running','Sprint') else 'nearest')
    lift=np.clip(filtered,lift-.002,lift+.002)
    if c in ('Standing','Walking','Dead','Death'): lift[0]=ideal[0]-lows[0]; lift[-1]=ideal[-1]-lows[-1]
    T[:,joints.index(ns['Scene Root']),1]+=lift
    if c in ('Hit','Death'): times=times/duration*.75
    if c=='Attack':
        # The donor strike occupies 320 ms before contact. Ease through its early wind-up before the native impact.
        times=times+np.minimum(times/.15,1)*.43
    if c=='Walking': times=times/duration*1.0
    anim={'name':c,'channels':[],'samplers':[]}; ti=g.append_accessor(times[:,None],'SCALAR')
    for k,i in enumerate(joints):
        for path,values in [('translation',T[:,k]),('rotation',Q[:,k])]:
            val=values.copy(); rest=nodes[i][path]
            if path=='rotation':
                val=unit(val)
                for f in range(1,len(val)):
                    if val[f]@val[f-1]<0: val[f]*=-1
                if val[0]@rest<0: val*=-1
            if np.max(np.abs(val-rest))<1e-5: continue
            ticks=ti
            if np.max(abs(val-val[0]))<1e-5:
                val=val[[0,-1]]; ticks=g.append_accessor(times[[0,-1],None],'SCALAR')
            vi=g.append_accessor(val,'VEC3' if path=='translation' else 'VEC4')
            anim['channels'].append({'sampler':len(anim['samplers']),'target':{'node':i,'path':path}})
            anim['samplers'].append({'input':ticks,'output':vi,'interpolation':'LINEAR'})
    g.json['animations'].append(anim)
g.json,g.bin=compact(g.json,g.bin); g.json['buffers'][0]['byteLength']=len(g.bin); g.write(Path(sys.argv[1]) if len(sys.argv)>1 else EXPORT)
