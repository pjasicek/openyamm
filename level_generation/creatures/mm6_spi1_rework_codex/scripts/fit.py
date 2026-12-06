"""Fit LoMM displacement to MM6's segmented exoskeleton without moving its bind joints or its gait plants."""
from common import *
from donors import landmarks, PchipInterpolator
from surface import *
from scipy.spatial.transform import Rotation as R
import yaml
sys.path.insert(0,str(REPO/'tools'))
from cook_model_geometry import Writer

m=Model(Glb(OLD)); g=m.glb
surface=surfaces(m)[0]
names=[n['name'] for n in g.json['nodes']]
ix=names.index; root=ix('Thorax')
sockets=yaml.safe_load((OLD.parent/'actors.yml').read_text())[0]['animation']['sockets']
legs=[s+str(i) for s in 'LR' for i in range(1,5)]
def unit(v):return v/max(np.linalg.norm(v),1e-10)
def turn(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b)
    return R.from_rotvec(unit(v)*np.arctan2(np.linalg.norm(v),np.dot(a,b)))
def solve(hip,knee,ankle,goal,pole):
    a=np.linalg.norm(knee-hip);b=np.linalg.norm(ankle-knee);axis=unit(goal-hip)
    d=np.clip(np.linalg.norm(goal-hip),abs(a-b)+.0001,a+b-.0001)
    along=(a*a-b*b+d*d)/(2*d)
    return hip+axis*along+unit(pole-axis*np.dot(axis,pole))*np.sqrt(max(0,a*a-along*along)), hip+axis*d
def world_angles(w):return R.from_matrix(w[:,:3,:3])
def curve(stem,action):
    times,tracks,_,_=landmarks(stem,action)
    return {k:PchipInterpolator(times,v,axis=0) for k,v in tracks.items()},times
donor,dt=curve('SPIDER','Hattack1')
recoil,rt=curve('SPIDER','Wince1')
def offset(tr,n,t):return tr[n](t)-tr[n](0)

def fit(clip,t):
    native_t=np.interp(t,[0,.27,.442,.55,.75],[0,.25,.42,.55,.75]) if clip=='Attack' else t
    src=m.sample(clip,native_t)
    world=m.world(src); wr=world_angles(world)
    loc=np.array([src.get(i,m.rest[i])[0] for i in range(len(names))])
    rot=R.from_quat([src.get(i,m.rest[i])[1] for i in range(len(names))])
    if clip=='Attack':
        d=np.interp(t,[0,.19,.272,.375,.442,.48,.75],[0,.26,.36,.56,.64,.68,1.2])
        curves=donor
        # The wide donor jaw and the separate leg stations each keep their own trajectory.
        reach_time=np.interp(t,[0,.19,.272,.375,.442,.55,.75],[0,.26,.36,.56,.68,.84,1.2])
        dz=offset(curves,'Head',reach_time)[2]
        motion=offset(curves,'Thorax',d)
        gain=np.sin(np.pi*t/.75)**.55
        root_shift=np.array([0,motion[1]*.010,dz*.025])*gain
        root_shift[2]+=.073*np.exp(-((t-.442)/.070)**2)*gain
        body_pitch=-np.radians(7)*gain*(motion[1]/4)
    else:
        d=t*rt[-1]/.75;curves=recoil;gain=np.sin(np.pi*t/.75)**1.3
        motion=offset(curves,'Thorax',d)
        root_shift=np.clip(motion*.012,-.055,.055)*gain
        body_pitch=np.radians(4)*gain
    # Carry the thorax in model space. Solve the rear legs back to their native loaded footholds.
    change=R.from_rotvec([body_pitch,0,0]);loc[root]+=root_shift
    rot[root]=change*rot[root]
    newroot=change*wr[root]
    for leg in legs:
        ids=[ix(s+'_'+leg) for s in ['Femur','Tibia','Tarsus']]
        i,j,k=ids;oh,ok,oa=world[ids,:3,3]
        hip=world[root,:3,3]+root_shift+change.apply(oh-world[root,:3,3])
        v=offset(curves,'tip_'+leg,d)
        front=leg[1]=='1'; second=leg[1]=='2'
        # Use the donor's front lifting arc and knee plane, with the accepted poses supplying the planted contacts.
        ankle=oa+gain*np.array([v[0]*.004,v[1]*(.018 if front else .006),v[2]*.008])*(1 if front else .55 if second else 0)
        pole=(ok-oh)+np.array([.008*(1 if leg[0]=='L' else -1),.012,0])*gain+offset(curves,'knee_'+leg,d)*.003*gain
        knee,ankle=solve(hip,ok+(hip-oh),oa+(hip-oh),ankle,pole)
        fem=turn(ok-oh,knee-hip)*wr[i];tib=turn(oa-ok,ankle-knee)*wr[j]
        rot[i]=newroot.inv()*fem
        rot[j]=fem.inv()*tib
        rot[k]=tib.inv()*wr[k]
    if clip=='Attack':
        sep=lambda a:np.linalg.norm(curves['Fang_L'](a)-curves['Fang_R'](a))
        for side,sign in [('L',1),('R',-1)]:
            j=ix('Fang_'+side)
            spread=(sep(d)-sep(0))*.06*gain
            rot[j]=wr[root].inv()*R.from_rotvec([0,sign*spread,0])*wr[root]*rot[j]
    return loc,rot

# SPIDER2's walk and run each load the native alternating sets for half a cycle.
# Fit its body bob, knee sweep and swing lift to the MM6 stride and rigid ankle lengths.
gait_specs={'Walk2':(.4845,.55,.03,'walk'), 'Run2':(.6998,.45,.02,'run'), 'Sprint':(1.018,.32,.02,'run')}
group={'L1','R2','L3','R4'}
def gait_builder(clip):
    stride,duty,lead,donorclip=gait_specs[clip];tr,times=curve('SPIDER2',donorclip)
    end=m.clip_times(clip)[-1];dt=times[-1];anchors={};foot_index={};lane={}
    for l in legs:
        ids=np.flatnonzero(surface.j[:,0]==m.joints.index(ix('Tarsus_'+l)))
        vid=ids[surface.xyz[ids,1].argmin()];foot_index[l]=vid
        shift=(0 if l in group else .5)+lead*(int(l[1])-1)
        w=m.world(m.sample(clip,((duty*.5-shift)%1)*end))
        anchor=surface.skin(w[m.joints]@m.inverse_binds)[vid]
        hip=w[ix('Femur_'+l),:3,3]
        # Fan the middle tarsi into separate fore/aft lanes. Keep their standing reach.
        sign=1 if l[0]=='L' else -1
        lane[l]=R.from_rotvec([0,np.radians([-14,-7,11,10][int(l[1])-1]*sign),0])
        anchors[l]=hip+lane[l].apply(anchor-hip)
        anchors[l][0]-=sign*[.028,.060,.025,.025][int(l[1])-1]
        anchors[l][1]=.0015
    def pose(t):
        phase=(t/end)%1
        src=m.sample(clip,phase*end);world=m.world(src);wr=world_angles(world)
        loc=np.array([src.get(i,m.rest[i])[0] for i in range(len(names))])
        rot=R.from_quat([src.get(i,m.rest[i])[1] for i in range(len(names))])
        points=surface.skin(world[m.joints]@m.inverse_binds)
        shift_root=np.array([0.,float(offset(tr,'Thorax',phase*dt)[1])*.004,0.])
        loc[root]+=shift_root
        for l in legs:
            ids=[ix(s+'_'+l) for s in ('Femur','Tibia','Tarsus')];i,j,k=ids
            h,kn,ank=world[ids,:3,3];hip=h+shift_root
            base=anchors[l];shift=(0 if l in group else .5)+lead*(int(l[1])-1)
            q=(phase+shift)%1;tip=base.copy()
            if q<=duty:tip[2]+=stride*(duty/2-q)
            else:
                u=(q-duty)/(1-duty);ease=u*u*(3-2*u)
                tip[2]+=stride*duty*(ease-.5)
                tip[0]+=.009*(1 if l[0]=='L' else -1)*np.sin(np.pi*u)**2
                donor_phase=(.5+.5*u-(0 if l in group else .5))%1
                ray=tr['tip_'+l];lo=ray(times)[:,1].min();height=np.ptp(ray(times)[:,1])
                lift=np.clip((ray(donor_phase*dt)[1]-lo)/max(height,1e-8),0,1)
                tip[1]+=({'Walk2':.075,'Run2':.10,'Sprint':.10}[clip])*(.55*np.sin(np.pi*u)**1.4+.45*lift*np.sin(np.pi*u)**.5)
            foot=lane[l].apply(points[foot_index[l]]-ank)
            goal=tip-foot
            # At full extension, pivot the tarsus about its planted contact until the ankle is reachable.
            a,b=np.linalg.norm(kn-h),np.linalg.norm(ank-kn)
            desired=np.linalg.norm(goal-hip)
            reach=np.clip(desired,abs(a-b)+.009,a+b-.002)
            if abs(desired-reach)>1e-8:
                toward=hip-tip;distance=np.linalg.norm(toward);axis=unit(toward)
                length=np.linalg.norm(foot)
                along=np.clip((distance**2+length**2-reach**2)/(2*distance),-length,length)
                perp=unit(-foot+axis*np.dot(axis,foot))
                goal=tip+axis*along+perp*np.sqrt(max(0,length**2-along**2))
            dk=offset(tr,'knee_'+l,phase*dt)-offset(tr,'hip_'+l,phase*dt)
            pole=lane[l].apply(kn-h)+.006*dk
            knee,ankle=solve(hip,kn+shift_root,ank+shift_root,goal,pole)
            fem=turn(kn-h,knee-hip)*wr[i];tib=turn(ank-kn,ankle-knee)*wr[j]
            rot[i]=wr[root].inv()*fem;rot[j]=fem.inv()*tib;rot[k]=tib.inv()*turn(foot,tip-goal)*lane[l]*wr[k]
        return loc,rot
    return pose

for c in ['Attack','Hit','Fidget',*gait_specs]:
    if c=='Fidget':
        anim=g.json['animations'][m.clips[c]]
        for k in {s['input'] for s in anim['samplers']}:
            new=g.append_accessor(g.accessor(k)[:,0]*.75,'SCALAR')
            for sampler in anim['samplers']:
                if sampler['input']==k:sampler['input']=new
        continue
    gait=c in gait_specs
    if gait:
        end=m.clip_times(c)[-1];motion=gait_builder(c)
        _,duty,lead,_=gait_specs[c]
        contacts=[((v-(0 if l in group else .5)-lead*(int(l[1])-1))%1)*end for l in legs for v in [0,duty]]
        tm=np.unique(np.r_[np.linspace(0,end,145),contacts].astype('f4'))
    else:tm=np.unique(np.r_[np.linspace(0,.75,91),.442].astype('f4'))
    qs=[];ts=[]
    for t in tm:
        loc,r=motion(float(t)) if gait else fit(c,float(t))
        pose={i:(loc[i],r[i].as_quat(),m.rest[i][2]) for i in m.joints}
        w=m.world(pose)
        low=surface.skin(w[m.joints]@m.inverse_binds)[surface.used,1].min()
        if not gait:loc[root,1]+=max(0,.001-low)
        qs.append(r.as_quat());ts.append(loc)
    qs=np.array(qs);ts=np.array(ts)
    for k in range(1,len(qs)):qs[k]*=np.where((qs[k]*qs[k-1]).sum(1,keepdims=True)<0,-1.,1.)
    ti=g.append_accessor(tm,'SCALAR');anim=dict(name=c,channels=[],samplers=[])
    for j in m.joints:
        for path,values,base,typ in [('rotation',qs[:,j],m.rest[j][1],'VEC4'),('translation',ts[:,j],m.rest[j][0],'VEC3')]:
            if np.max(abs(values-base))<2e-7:continue
            si=len(anim['samplers']);out=g.append_accessor(values,typ)
            anim['samplers'].append(dict(input=ti,output=out,interpolation='LINEAR'))
            anim['channels'].append(dict(sampler=si,target=dict(node=j,path=path)))
    g.json['animations'][m.clips[c]]=anim
g.bin=Writer(g.json,g.bin).compact();g.write(P/'work/rig.glb')
