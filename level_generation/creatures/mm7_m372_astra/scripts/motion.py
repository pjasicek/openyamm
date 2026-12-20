"""World-space FHP retarget, stance constraints, elbow and wrist fitting, then the garment controls."""
from bind import *
from drape import dress
import sys

def frame(u,v):
    a=unit(u);c=unit(np.cross(a,v))
    return np.array([a,np.cross(c,a),c]).T

def two(a,b,delta,pole):
    u=unit(delta)
    l,m=np.linalg.norm(a),np.linalg.norm(b)
    length=np.clip(np.linalg.norm(delta),abs(l-m)+1,l+m-.05)
    x=(l*l-m*m+length*length)/(2*length)
    middle=x*u+sqrt(max(0,l*l-x*x))*unit(pole-u*(pole@u))
    return middle,length*u-middle

def foottrack(t,run):
    # The planted section moves at the bound stride speed. C1 recovery starts and ends at that speed.
    stride,half=(1606.6,.194) if run else (1351,.25)
    if abs(t)<=half:return stride*t,0
    q=(t%1-half)/(1-2*half)
    return stride*(t%1-ease(q)),sin(pi*q)**2

def prepare(role):
    a=capture[role].copy()
    f=roles[role]
    p=a[:,:,:,3]
    if role in ('Jog','Walk2'):
        # Match the centre of support and retain the donor's swing asymmetry.
        p[:-1]=gaussian_filter1d(p[:-1],.46,axis=0,mode='wrap')
        p[-1]=p[0]
    elif role in ('Hit','Death'):
        p[1:-1]=gaussian_filter1d(p,.31 if role=='Hit' else .70,axis=0)[1:-1]
    if role=='Fidget':
        reach=np.linalg.norm(p[:,[9,16]]-p[0,[9,16]],axis=2)
        # Drive approach and release by the first arm's excursion in mirrored Conv1.
        t=np.arange(f+1)
        lift=np.maximum.accumulate(reach[:,0])
        release=np.maximum.accumulate(reach[::-1,0])[::-1]
        grip=ease(np.minimum(lift/237,release/270))
        grip=gaussian_filter1d(grip,1.)
        grip[0]=grip[-1]=0
        timing=np.stack([grip,np.minimum(np.interp(t-12,t,grip),grip)],axis=1)
    else:timing=np.zeros((f+1,2))
    return a,timing

def pose(role,f,a,grip):
    run=role=='Jog';walk=role=='Walk2';gait=run or walk
    hit=role=='Hit';fall=role=='Death';fidget=role=='Fidget'
    last=len(a)-1;t=f/last
    p=a[f,:,:,3];p0=a[0,:,:,3];P=p[0]
    weight=ease(min(f,last-f)/2.5) if hit else (ease(f/4) if fall else 1)
    ref=capture['Standing'][0] if walk or run else a[0]
    dr=a[f,:,:,:3]@trans(ref[:,:,:3])
    root=H['Pelvis'].copy()
    travel=P-p0[0]
    down=0
    if gait:
        root[0]=.385*(P[0]-a[:,0,0,3].mean()) if run else travel[0]
        root[1]=travel[1]
        root[2]=(802 if run else 848)+(P[2]-a[:,0,2,3].min())*(1.02 if run else 1.24)
    elif fall:
        down=ease((P[1]-85)/493)
        root+=travel-[0,0,65*down]
    elif hit:
        root+=1.09*travel
        # The installed chest counter-rotates against the head. Let it follow the captured recoil.
        recoil=np.arctan2(dr[5,1,2],dr[5,2,2])
        kick=max(0.,np.degrees(recoil))
    elif fidget:root+=np.array([1.1,.72,.83])*(p[2]-p0[2])
    r={};x={'Pelvis':root}
    def add(k,R,where=None):
        par=parents[k]
        r[k]=R
        if where is not None:x[k]=where
        elif par:x[k]=x[par]+r[par]@(H[k]-H[par])
    for i,k in enumerate(spine):
        Q=blend(I,dr[i],weight)
        if walk and i in (2,3,4):Q=rot(X,-6)@Q
        if fall and down and i>0:
            up=unit(p[5]-P)
            up[2]=max(-.03,up[2])
            Q=blend(Q,frame(p[7]-p[14],np.cross(up,p[7]-p[14])),down*(.47 if i==5 else .91))
        if hit and i>0:
            share=(0,.52,.52,.18,.04,0)[i]
            Q=rot(X,-kick*share)@Q
        if i in (4,5) and (hit or fidget):
            Q=blend(r['Spine3'],Q,.77 if i==4 else .88)
        add(k,Q)
    # Anchor the thorax at the measured second spine joint, adjusting to the fitted spine length.
    offset=(p[2]-P)-(ref[2,:,3]-ref[0,:,3])
    if gait:offset=p[2]-P-[0,0,np.linalg.norm(p[2]-P)]
    if not fall:
        b=H['Spine2']-H['Pelvis']+offset*weight
        if run:b[0]*=.59
        if hit:b=rot(X,-kick*.49)@b
        for i,k in enumerate(spine[1:]):
            if i<2:x[k]=root+b*((H[k][2]-935)/283)
            else:add(k,r[k])
    # Reconstruct the measured shoulder line, including the clavicles' motion relative to the ribs.
    def shoulder_line(q):
        return unit(q[7]-q[14])
    axis=shoulder_line(p)
    if not gait:axis=unit(axis-shoulder_line(p0)+X)
    axis=unit((1-weight)*X+weight*axis)
    # Keep the shoulder excursion at least as large as the installed motion, with the donor's timing.
    gain={'Standing':14.3,'Fidget':2.68,'Hit':1.26}.get(role,1)
    turn=rot(Z,np.degrees(np.arctan2(axis[1],axis[0]))*(gain-1))
    axis=turn@axis
    if fall:axis=unit((1-down)*axis+down*unit([axis[0],axis[1],0]))
    for h,(side,s) in enumerate(sides):
        d=side+' ';j=h*7+7
        hip=x['Pelvis']+r['Pelvis']@(H[d+'Thigh']-H['Pelvis'])
        A=H[d+'Calf']-H[d+'Thigh'];B0=H[d+'Foot']-H[d+'Calf']
        ankle=np.array([88.*s,1.,94.])
        F=I
        pole=np.array([.04*s,-1,0])
        if gait:
            phase=(t-(.38 if run else .25)-.5*h+.5)%1-.5
            y,lift=foottrack(phase,run)
            height=max(0,p[j+4,2]-a[:,j+4,2,3].min())
            ankle+=np.array([s*(-12 if run else -6),y,lift*((115 if run else 36)+height*(.58 if run else .44))+(0 if run else 24)*sqrt(lift)])
            F=rot(X,lift*(30 if run else 10))
            inward=41+35*ease((height-110)/90) if run else 23
            pole=unit(p[j+3]-.5*(p[j+4]+P)+[-s*inward,-270,0])
        elif fall:
            raw=p[j+4]-p0[j+4]
            flight=ease((P[1]-30)/118)+ease((P[2]-930)/80)
            flight=clamp(flight)
            ankle+=raw*flight
            ankle[0]=s*110+down*75+(ankle[0]-s*110-down*75)*(1-down)
            ankle[2]=max(94,ankle[2]-down*64)
            F=blend(blend(I,dr[j+4],flight*.74),rot(X,-63),down)
            pole=unit((p[j+3]-(p[j+4]+P)/2)+[28*s,-90*(1-down),210*down])
        u,l=two(A,B0,ankle-hip,pole)
        if fall:
            ankle=hip+u+l
        add(d+'Thigh',swing(A,u))
        add(d+'Calf',swing(B0,l))
        add(d+'Foot',F,ankle)
        add(d+'Toe0',F)
        # Fit captor arm spacing to the space needed by the sleeve lining.
        clav=d+'Clavicle';arm=d+'UpperArm';fore=d+'Forearm';hand=d+'Hand'
        add(clav,r['Spine3']@blend(I,r['Spine3'].T@dr[j-1],weight))
        span=(p[7]+p[14])/2-p[3]
        base=(ref[7,:,3]+ref[14,:,3])/2-ref[3,:,3]
        centre=x['Spine3']+r['Spine3']@np.array([0,13,59])+weight*.64*(span-r['Spine3']@base)
        shoulder=centre+157*s*axis
        if hit:shoulder[0]+=s*16*weight
        if fall:shoulder[2]=max(118,shoulder[2])
        A=H[fore]-H[arm];B0=H[hand]-H[fore]-Y*100
        upper=unit(p[j+1]-p[j]);lower=unit(p[j+2]-p[j+1])
        idle=capture['Standing'][0,:,:,3]
        first=unit(idle[j+1]-idle[j]+[s*45,-86,0])
        second=unit(idle[j+2]-idle[j+1]+[-s*35,117,0])
        reach=grip[h]
        if gait:
            if walk:
                upper[1]*=1.26
                lower[1]=lower[1]*1.08+.99
                upper[1]=upper[1]*1.54-.60
            elif run:
                upper[1]=upper[1]*1.45-.48
                lower=unit([.13*s+.18*lower[0],.705+.43*lower[1],-1])
            upper=unit(upper+[(.50 if run else .11)*s,0,0])
            lower=unit(lower+[-.12*s,-.09 if walk else 0,0])
        elif fall or hit:
            arm_weight=ease(min(f,last-f)/4.2) if hit else ease(f/6)
            upper=unit(first*(1-arm_weight)+upper*arm_weight)
            if hit:
                reach_out=ease(kick/54)
                lift=s*(1 if s==1 else -.095)*36*reach_out
                upper=rot(Y,-lift)@upper
                lower=rot(Y,-lift*.76)@lower
            lower=unit(second*(1-arm_weight)+lower*arm_weight)
            upper=unit(upper+[s*.18*weight*max(0.,-upper[2]),0,0])
        else:
            upper=unit(first+.6*(upper-unit(p0[j+1]-p0[j]))*(1-reach))
            lower=unit(second+.6*(lower-unit(p0[j+2]-p0[j+1]))*(1-reach))
        # Pin the wrist behind the hip. The elbow rides out on the approach and the fingers turn forward.
        if reach>0:
            # Lift clear of the hip before closing on the clasp.
            close=ease(reach/.56)
            upper=unit(upper*(1-close)+close*unit(idle[j+1]-idle[j]+[s*47,-5,0]))
            lower=unit(lower*(1-close)+close*unit(idle[j+2]-idle[j+1]+[-s*14,-48,0]))
            anchor=x['Spine1']+r['Spine1']@np.array([189*s,31,49])
            u,l=two(A,B0,anchor-shoulder,unit([1.32*s,1.19,-.46]))
            upper=unit((1-reach)*upper+reach*unit(u))
            lower=unit((1-reach)*lower+reach*unit(l))
        if fall:
            # Arrest the fall on the floor, retaining the bounce in the capture.
            upper[2]=max(upper[2],(92-shoulder[2])/np.linalg.norm(A))
            upper=unit(upper)
            lower[2]=max(lower[2],(59-shoulder[2]-upper[2]*np.linalg.norm(A))/np.linalg.norm(B0))
            lower=unit(lower)
        bend=np.arccos(np.clip(upper@lower,-1,1))
        if bend<.262:
            pole=unit(np.cross(upper,lower))
            if bend<.0001:pole=-X
            lower=rot(pole,15-np.degrees(bend))@lower
        add(arm,swing(A,upper),shoulder)
        # The falling arm passes opposite its bind direction. Transport it through the hand axis.
        bind_axis=H[hand]-H[fore]
        add(fore,swing(B0,lower)@swing(bind_axis,B0) if fall else swing(bind_axis,lower))
        add(d+'XhalfUpperArm',blend(r['Spine3'],r[arm],.52),shoulder)
        add(d+'XhalfForearm',blend(r[arm],r[fore],.45),x[fore])
        # Digit frame comes from the actual metacarpals, eliminating a bind-pose wrist bias.
        mid=H[d+'Middle1']-H[hand];across=H[d+'Index1']-H[d+'Pinky1']
        F=swing(B0,lower)@swing(mid,B0)
        if gait:
            F=rot(X,-6*ease((lower[1]+.24)/.42))@F
        if reach:
            direction=unit(np.array([(-.52 if s>0 else .38),-1,-.38]))
            # Roll toward the belt, with the index side of the palm following the waist.
            target=r['Spine1']@frame(direction,np.array([-.41*s,0,1]))@frame(mid,across).T
            F=blend(F,target,reach)
        if fall and down:
            direction=unit(lower+[0,0,max(0,-lower[2]+.025)])
            F=swing(lower,direction)@F
        add(hand,F,x[fore]+lower*np.linalg.norm(B0))
        roll=swing(F@(H[hand]-H[fore]),lower)@F
        add(d+'Twist',blend(r[fore],roll,.71),x[fore])
        if reach:
            tilt=unit(F@mid)
            lateral=unit(F@across)
            dev=lower@lateral
            if dev<-.17:
                goal=unit(tilt+(-dev-.17)*lateral*-1)
                r[hand]=swing(tilt,goal)@F
        amount=ease(reach)
        basis=r['Spine1']
        for digit in digits:
            for n in range(1,4):
                k=d+digit+str(n)
                Q=r[parents[k]]
                if digit=='Thumb' and reach:
                    # Oppose the thumb across the cord before the fingers reach the front of the hip.
                    if n==1:
                        spread=basis@np.array([7*s,5,0])*amount
                        turn=rot(Y,10*s*amount)@rot(Z,-70*s*amount)
                        add(k,basis@turn@basis.T@Q,x[hand]+Q@(H[k]-H[hand])+spread)
                        continue
                    if n==2:
                        height=(basis.T@(x[parents[k]]-x['Spine1']))[2]
                        bend=np.clip((52-height)*3.9,-28,24)+60*ease((1-reach)/.25)
                        Q=basis@rot(Y,bend*s*amount)@rot(Z,-20*s*amount)@basis.T@Q
                add(k,Q)
    dress(role,t,x,r,add,down,grip)
    return np.stack([x[k] for k in keys]),np.stack([r[k] for k in keys])

def knee_clearance(q):
    # Project each knee ring forward along -Y. Measure the leg driving the leading fold.
    knee=q[:,[leg[24:36] for leg in sec['legs']]]
    sel=knee.reshape(len(q),-1,3)
    point=sel[:,:,None]
    a,b,c=np.moveaxis(q[:,None,T[tags=='Skirt']],3,0)
    def det(u,v):return u[...,0]*v[...,2]-u[...,2]*v[...,0]
    with np.errstate(divide='ignore',invalid='ignore'):
        den=det(b-a,c-a)
        u=det(point-a,c-a)/den
        v=det(b-a,point-a)/den
        gap=(point-a)[...,1]-u*(b-a)[...,1]-v*(c-a)[...,1]
    return np.where((u>=0)&(v>=0)&(u+v<=1)&(gap>0),gap,np.inf).min((1,2))

def solve(role):
    a,timing=prepare(role)
    x,r=map(np.stack,zip(*(pose(role,f,a,timing[f]) for f in range(len(a)))))
    if role in ('Walk2','Jog'):
        # Keep the front close to the leading knee even as weight transfers to the other leg.
        q=np.stack([skin(pose,rotations) for pose,rotations in zip(x,r)])
        separation=abs(x[:-1,keys.index('L Calf'),1]-x[:-1,keys.index('R Calf'),1])
        drive=-x[:-1,[keys.index(s+' Calf') for s in 'LR'],1].min(1)
        clearance=32-11*ease(1-separation/150)+14*ease((drive-295)/52)
        correction=gaussian_filter1d(knee_clearance(q)[:-1]-clearance,.45,mode='wrap')
        for j in (0,1,7):
            x[:-1,keys.index(f'Skirt{j}.1'),1]+=correction
            x[:-1,keys.index(f'Lining{j}'),1]+=correction
    # Let loose ends follow the acceleration of their suspension point, with a damped frame of lag.
    for stem,anchor,amount in [('Veil','Spine3',.15),('Cord','Spine1',.22)]:
        path=x[:,keys.index(anchor)]
        delta=np.diff(path,axis=0,prepend=path[-2:-1] if role in cycles else path[:1])
        vel=gaussian_filter1d(delta,.94,axis=0,mode='wrap' if role in cycles else 'nearest')
        for j in range(2):
            i=keys.index(stem+str(j))
            lag=-np.clip(vel,-28,28)*amount*(j+1)
            if role not in cycles:lag*=np.sin(np.linspace(0,pi,len(x)))[:,None]
            x[:,i]+=lag
    # Damp the moving sleeve points. A zero coefficient at the seam keeps it attached to the elbow.
    for side in 'LR':
        path=x[:,keys.index(side+' Forearm')]+x[:,keys.index(side+' Hand')]
        slip=-.10*gaussian_filter1d(np.gradient(path,axis=0),1,axis=0,mode='wrap' if role in cycles else 'nearest')
        slip=np.clip(slip,-8,8)
        slip[0]=0
        if role not in cycles:slip*=np.sin(np.linspace(0,pi,len(x)))[:,None]
        for k,c in zip(['Sleeve1','Sleeve2','BellFront','BellSide'],cage):
            x[:,keys.index(side+' '+k)]+=slip*c[2]
    if role not in cycles:
        neutral,rotations=pose('Standing',0,capture['Standing'],np.zeros(2))
        x[0]=neutral;r[0]=rotations
        if role!='Death':x[-1]=neutral;r[-1]=rotations
    if role=='Death':
        # The hem trails the captured upward impulse as the shoes leave the floor.
        lift=gaussian_filter1d(np.maximum(0,a[:,0,2,3]-a[0,0,2,3]),1)
        lift[0]=0
        for j in range(8):
            for level in [1,2]:x[:,keys.index(f'Skirt{j}.{level}'),2]-=1.28*lift*level
        for f in range(len(x)):
            q=skin(x[f],r[f])
            x[f,:,2]-=q[:,2].min()
    if role in cycles:x[-1]=x[0];r[-1]=r[0]
    return x,r

if __name__=='__main__':
    data=dict(names=[name(k) for k in keys],parent=parent,h=heads/1000,b=tails/1000,weights=W)
    for k in roles:
        if len(sys.argv)>1 and k not in sys.argv:continue
        if k=='Walking':x,r=data['Walk2X']*1000,data['Walk2R']
        elif k=='Dead':x,r=np.repeat(data['DeathX'][-1:]*1000,31,0),np.repeat(data['DeathR'][-1:],31,0)
        else:x,r=solve(k)
        assert np.isfinite(x).all() and np.isfinite(r).all()
        data[k+'X']=x/1000;data[k+'R']=r
        print(k,flush=True)
    np.savez(work/'motion.npz',**data)
