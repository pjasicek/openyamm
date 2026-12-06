"""Smooth the striking hand in world orientation and distribute the elbow hinge correction without moving its wrist."""
from revision_common import *
from scipy.ndimage import gaussian_filter1d
g=Glb(W/'gaits.glb');m=Model(g);names={n['name']:i for i,n in enumerate(g.json['nodes'])}
cfg=json.loads((V/'parent-gate-config.json').read_text())
bind=m.world({})
path=Path(sys.argv[1]) if len(sys.argv)>1 else V/'release-profile.json'
release=json.loads(path.read_text()) if path.exists() else {'end':1.120,'fade':.093,'outward':0}

def twist_adjust(neutral,posed,world_axis,local_axis,limit):
    # Solve signed swing/twist after rotation about a known world axis, keeping the distal joint in place.
    base=R.from_matrix(neutral.T@posed).as_quat()
    angle=(2*np.arctan2(base[:3]@local_axis,base[3])+np.pi)%(2*np.pi)-np.pi
    bound=np.radians(limit);width=np.radians(8)
    d=abs(angle)-(bound-width)
    if d<=0:goal=angle
    elif d>=2*width:goal=np.sign(angle)*bound
    else:goal=np.sign(angle)*(abs(angle)-d*d/(4*width))
    if abs(angle-goal)<1e-8:return 0.
    axis=neutral.T@world_axis
    orth=np.r_[base[3]*axis+np.cross(axis,base[:3]),-axis@base[:3]]
    def project(q):return np.cos(goal/2)*(q[:3]@local_axis)-np.sin(goal/2)*q[3]
    change=2*np.arctan2(-project(base),project(orth))
    return (change+np.pi)%(2*np.pi)-np.pi
def bump(t,c,width):
    v=np.clip(abs(t-c)/width,0,1);return 1-v*v*(3-2*v)
for a in g.json['animations']:
    clip=a['name']
    if clip not in ('Attack','Hit','Running','Jog','Walking','Walk2','Death','Dead'):continue
    dur=m.clip_times(clip)[-1];t=np.linspace(0,dur,max(3,int(np.ceil(dur*120))+1));ti=g.append_accessor(t,'SCALAR')
    world=np.array([m.world(m.sample(clip,sec)) for sec in t])
    for side in 'LR':
        U,F,H=[names['B_'+side+'_'+n] for n in ('UpperArm','Forearm','Hand')];parent=m.parent[U]
        axis=np.array(cfg['hands'][side]['elbow_hinge_axis'])
        orient=R.from_matrix(world[:,H,:3,:3]).as_quat()
        if clip=='Attack' and side=='R':
            orient[1:]*=np.cumprod(np.where((orient[1:]*orient[:-1]).sum(1)<0,-1.,1.))[:,None]
            smooth=gaussian_filter1d(orient,.061/(t[1]-t[0]),axis=0,mode='nearest')
            factor=np.ones(len(t))
            orient=unit(orient*(1-factor[:,None])+smooth*factor[:,None])
        upper_axis=unit(bind[U,:3,:3].T@(bind[F,:3,3]-bind[U,:3,3]))
        knuckles=[names['B_'+side+'_Finger'+str(j)] for j in range(4)]
        hand_axis=unit(bind[H,:3,:3].T@(bind[knuckles,:3,3].mean(0)-bind[H,:3,3]))
        mats=[[],[],[]];twists=[];tw=names['B_'+side+'_ForearmTwist']
        for i,(w,sec) in enumerate(zip(world,t)):
            upper,fore,hand=w[[U,F,H],:3,3];u=unit(fore-upper);f=unit(hand-fore);up=w[U,:3,:3]
            lat=unit(w[names['B_L_Thigh'],:3,3]-w[names['B_R_Thigh'],:3,3])*(1 if side=='L' else -1)
            delta=np.eye(3);deg=0.
            if clip=='Attack':
                if side=='R':deg=20*bump(sec,1.034,.143)+release['outward']*bump(sec,1.17,.145)
                else:deg=3*bump(sec,0,.15)
            elif clip in ('Walking','Walk2') and side=='L':
                deg=14*bump(sec/dur,.72,.24)
            elif clip=='Death' and side=='R':deg=12*bump(sec,.46,.39)
            elif clip=='Hit':deg=5+6*bump(sec,.34,.23)
            elif clip in ('Running','Jog'):deg=8 if side=='L' else 11
            if deg:delta=R.from_rotvec(unit(np.cross(hand-upper,lat))*np.radians(deg)).as_matrix()
            if clip=='Attack' and side=='R':
                # Raise the claw through the bottom of the blow after the timed release, about the shoulder.
                v=np.clip((sec-.887)/.112,0,1);u2=np.clip((release['end']-sec)/release['fade'],0,1)
                elevate=np.radians(14)*v*v*(3-2*v)*u2*u2*(3-2*u2)
                direction=delta@(hand-upper)
                delta=R.from_rotvec(unit(np.cross(direction,[0,1,0]))*elevate).as_matrix()@delta
            theta=0.
            if clip in ('Attack','Death','Dead'):
                h=up@axis;comp=u*(u@h);aa=(h-comp)@f;bb=np.cross(u,h)@f;cc=comp@f
                if np.hypot(aa,bb)>1e-6:
                    ang=np.arctan2(bb,aa);phi=np.arccos(np.clip(-cc/np.hypot(aa,bb),-1,1))
                    opts=(np.array([ang+phi,ang-phi])+np.pi)%(2*np.pi)-np.pi
                    theta=np.clip(opts[np.argmin(abs(opts))],-1.24,1.24)
            # Original forearm and hand world axes survive redistribution of upper-arm twist.
            um=delta@R.from_rotvec(u*theta).as_matrix()@up;fm=delta@w[F,:3,:3];hm=delta@R.from_quat(orient[i]).as_matrix()
            if clip in ('Attack','Death','Dead'):
                neutral=w[parent,:3,:3]@bind[parent,:3,:3].T@bind[U,:3,:3]
                reach=unit(delta@(hand-upper));angle=twist_adjust(neutral,um,reach,upper_axis,54)
                swivel=R.from_rotvec(reach*np.clip(angle,-1.35,1.35)).as_matrix()
                um=swivel@um;fm=swivel@fm
                twist=names.get('B_'+side+'_ForearmTwist',F)
                neutral=fm@w[F,:3,:3].T@w[twist,:3,:3]@bind[twist,:3,:3].T@bind[H,:3,:3]
                hinge=swivel@delta@f;correction=twist_adjust(neutral,hm,hinge,hand_axis,34)
                fm=R.from_rotvec(-hinge*np.clip(correction,-1.02,1.02)).as_matrix()@fm
            # The weighted twist helper is a sibling of the hand. It can share axial strain without changing the socket.
            tmat=fm@w[F,:3,:3].T@w[tw,:3,:3]
            if clip=='Attack' and side=='R':
                axis_f=unit(bind[H,:3,3]-bind[F,:3,3]);baseline=um@bind[U,:3,:3].T@bind[tw,:3,:3]
                tax=unit(fm@bind[F,:3,:3].T@axis_f)
                adjust=twist_adjust(baseline,tmat,tax,bind[tw,:3,:3].T@axis_f,86)
                tmat=R.from_rotvec(tax*adjust).as_matrix()@tmat
            if clip=='Attack' and side=='R':
                # Measure the wrist against the distal helper after distributing its twist.
                neutral=tmat@bind[tw,:3,:3].T@bind[H,:3,:3]
                hand_long=hm@hand_axis
                hm=R.from_rotvec(hand_long*twist_adjust(neutral,hm,hand_long,hand_axis,42)).as_matrix()@hm
            twists.append(R.from_matrix(fm.T@tmat).as_quat())
            for seq,j,mat in zip(mats,(U,F,H),(um,fm,hm)):
                par=w[m.parent[j],:3,:3]
                if j==F:par=um
                if j==H:
                    # A twist sibling may instead be an ancestor of the hand. Its local rotation is preserved.
                    par=fm@w[F,:3,:3].T@par
                seq.append(R.from_matrix(par.T@mat).as_quat())
        if clip=='Attack' and side=='R':key(g,a,tw,'rotation',ti,twists)
        for j,q in zip((U,F,H),mats):key(g,a,j,'rotation',ti,q)
# Let the final face-down pose settle onto its actual first supporting surface.
m=Model(g);pelvis=names['B_Pelvis']
for clip in ('Death','Dead'):
    a=g.json['animations'][m.clips[clip]];times=np.array(m.clip_times(clip));positions=[]
    for sec in times:
        pose=m.sample(clip,sec);world=m.world(pose);v=m.skinned_positions(world)[0][0]
        u=np.clip((sec/times[-1]-.76)/.24,0,1) if clip=='Death' else 1.
        settle=np.clip(v[:,1].min()-.00025,0,.00525)*u*u*(3-2*u)
        local_down=np.linalg.solve(world[m.parent[pelvis],:3,:3],[0,-settle,0])
        positions.append(pose.get(pelvis,m.rest[pelvis])[0]+local_down)
    key(g,a,pelvis,'translation',g.append_accessor(times,'SCALAR'),positions)
write_glb(g,W/'arms.glb')
