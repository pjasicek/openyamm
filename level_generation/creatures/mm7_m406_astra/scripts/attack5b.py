"""Adapt the clan soldier's stroke to the approved wind-up and the fixed Stage 5 glove.
World-space units here are mm, Z up. The clock comes from the 60 Hz Attack sampler.
"""
from motion import *
from scipy.optimize import minimize
D=W/'s5b'
out=P/'review/s5b'
d=np.load(W/'motion.npz')
p=d['AttackX']*1000
q=d['AttackR']
t=np.arange(len(p))/60
window=slice(28,85)
def ramp(a,b):return smooth((t-a)/(b-a))
def at(k):return p[:,index[k]]
def rotate(axis,angle):
    return Rotation.from_rotvec(angle[:,None]*axis).as_matrix()
def mix(x,y,r):
    return x+(y-x)*r[:,None]
def heading(line):
    return np.unwrap(np.arctan2(-line[:,1],-line[:,0]))
def torso(pos,rot):
    # Distribute the turn correction up the spine. Keep the pelvis, step, chest path and gaze.
    line=at('R UpperArm')-at('L UpperArm')
    yaw=heading(line)
    turn=-(yaw-yaw[27])*.29*ramp(.45,.63)*(1-ramp(.95,1.42))
    for k,f in [('Spine1',.3),('Spine2',.7),('Spine3',1),('Neck',.55),('R Clavicle',1),('L Clavicle',1),
                ('R UpperArm',1),('L UpperArm',1)]:
        r=rotate(Z,f*turn)
        i=index[k]
        rot[:,i]=r@q[:,i]
        if ' ' in k:pos[:,i]=at('Spine3')+mv(r,p[:,i]-at('Spine3'))
    # Take the shock out of the last shoulder advance without changing the planted step.
    sh=pos[:,index['R UpperArm']]
    sh[:]=mix(sh,gaussian_filter1d(sh,.90,axis=0),ramp(.61,.70)*(1-ramp(.78,.87)))
    return turn

def sample_clan():
    soldier=source('clansoldier')
    clock=PchipInterpolator([0,.45,.62,.75,.95,88/60],[0,chop_clock(.45),.25,.30,.45,.8])(t)
    worlds=np.array([soldier.world(soldier.sample('AttackMelee',s)) for s in clock])
    def joint(k):return gaussian_filter1d(worlds[:,labels(soldier).index('R '+k),:3,3]@C.T,.82,axis=0)
    upper=normal(joint('Forearm')-joint('UpperArm'))
    fore=normal(joint('Hand')-joint('Forearm'))
    return upper,fore
def original(side):
    u=at(side+'Forearm')-at(side+'UpperArm')
    f=at(side+'Hand')-at(side+'Forearm')
    return normal(u),normal(f),norm(u),norm(f)

def stroke(sh):
    u0,f0,hu,hf=original('R ')
    b0=(q[:,-1]@axes[-1])[:,:,1]
    u,f=sample_clan()
    # Rotate the donor's outward sweep into the plane of the overhead cut.
    steer=rotate(X,-.96*(1-ramp(.52,.766))+.12*ramp(.63,.75)*(1-ramp(.75,.88)))@R(Z,.58)
    u=mv(steer,u)
    f=mv(steer,f)
    # Accelerate the blade as the elbow opens. Keep the high guard through the vertical crossing.
    azimuth=-.225+1.005*ramp(.700,.947)
    # The sword starts pointing back. Unwrap pitch over vertical.
    pitch=np.arccos(b0[27,2])+np.pi/2
    pitch=pitch-(pitch+.42)*(.40*ramp(.41,.706)+.60*ramp(.575,.805))
    b=np.column_stack([np.sin(azimuth)*np.cos(pitch),-np.cos(azimuth)*np.cos(pitch),np.sin(pitch)])
    fade=ramp(.45,.581)*(1-ramp(.98,1.37))
    target=normal(mix(normal(hu[:,None]*u0+hf[:,None]*f0),normal(hu[:,None]*u+hf[:,None]*f),fade))
    flex=dot(u0,f0)+fade*(dot(u,f)-dot(u0,f0))
    blade_target=normal(mix(b0,b,ramp(.45,.578)*(1-ramp(.94,1.34))))
    # Leave room for the pommel on the way back past the tabard.
    carry=ramp(.82,.94)*(1-ramp(1.04,1.32))
    target=normal(target+carry[:,None]*(.46*X-.93*Y-.06*Z))
    flex+=.075*ramp(.58,.75)*(1-ramp(.90,1.08))
    prior_u=normal(mix(u0,u,fade))
    prior_f=normal(mix(f0,f,fade))
    initial=np.stack([u0,f0,b0],1)
    # Fit the whole chain together. The velocity and curvature terms include the two
    # fixed boundary samples, so the join is constrained as well as the moving keys.
    def objective(x):
        values=initial.copy()
        values[window]=x.reshape(-1,3,3)
        vec=normal(values)
        U,F,B=vec.transpose(1,0,2)
        grad=np.zeros_like(vec)
        gu,gf,gb=grad.transpose(1,0,2)
        loss=0.
        def fit(diff,weight):
            nonlocal loss
            loss+=np.sum(diff*diff*weight)
            return diff*weight
        def curve(v,w):
            k=fit(np.diff(v,2,axis=0),w)
            return np.pad(k,((2,0),(0,0)))+np.pad(k,((0,2),(0,0)))-2*np.pad(k,((1,1),(0,0)))
        gu+=fit(U-prior_u,.16)+curve(U,240)
        gf+=fit(F-prior_f,.16)+curve(F,260)
        gb+=fit(B-blade_target,9.)+curve(B,135)
        gb[:,2]+=fit(B[:,2]-.015,40.*np.exp(-((t-.75)/.024)**2))
        flexerr=fit(dot(U,F)-flex,28)[:,None]
        gu+=flexerr*F
        gf+=flexerr*U
        # Align the edge with the velocity of the tip, leaving axial movement free.
        # The forearm projects along the edge in the grip's neutral roll.
        tip=(sh+hu[:,None]*U+hf[:,None]*F)*.001+.95*B
        delta=tip[2:]-tip[:-2]
        side=np.cross(F[1:-1],B[1:-1])
        pressure=fit(dot(side,delta),26*(ramp(.48,.57)*(1-ramp(.81,.87)))[1:-1])
        gf[1:-1]+=np.cross(B[1:-1],delta)*pressure[:,None]
        gb[1:-1]+=np.cross(delta,F[1:-1])*pressure[:,None]
        shift=np.zeros_like(tip)
        shift[2:]+=pressure[:,None]*side
        shift[:-2]-=pressure[:,None]*side
        # Focus the acceleration on the step, sharing it between shoulder and sword.
        pull=fit(np.minimum(norm(delta)-.905,0),500*(np.arange(1,len(t)-1)==43))[:,None]*normal(delta)
        shift[2:]+=pull
        shift[:-2]-=pull
        shift[:,0]+=fit(np.minimum(tip[:,0]-.001*sh[:,0]+.37,0),45*ramp(.57,.60)*(1-ramp(.75,.8)))
        shift[:,0]+=fit(tip[:,0],82*np.exp(-((t-.75)/.016)**2))
        gb+=.95*shift
        # The closed hand admits limited sideways deviation toward the little finger.
        angle=dot(F,B)
        bend=fit(angle-np.clip(angle,-.29,.435),400)[:,None]
        gf+=bend*B
        gb+=bend*F
        reach=hu[:,None]*U+hf[:,None]*F
        length=np.sqrt(hu**2+hf**2+2*hu*hf*flex)
        wrist=(reach+sh)*.001
        gr=fit((reach-length[:,None]*target)*.001,14)+curve(wrist,65)+shift
        gr[:,2]+=fit(np.minimum(0,(reach[:,2]+239)*.001),340*np.exp(-((t-.74)/.025)**2))
        gr[:,2]+=fit(np.minimum(0,reach[:,2]*.001-.21),170*(1-ramp(.6,.632)))
        # Ease out of the follow-through into one continuous recovery.
        drift=np.diff(wrist,axis=0)
        push=fit(np.minimum(norm(drift)-.225,0),8000*np.isin(np.arange(1,len(t)),[43,44]))[:,None]*normal(drift)
        gr[1:]+=push
        gr[:-1]-=push
        speed=norm(drift)
        slope=np.diff(speed)
        direction=np.where(t[2:]<=1.19,1.,-1.)
        delta=fit(np.minimum(slope*direction-.0007,0),12000*((t[2:]>=.94)&(t[2:]<=1.38)))*direction
        flow=gaussian_filter1d(drift,3.8,axis=0)
        dv=fit(drift-flow,160*(ramp(.87,1.04)*(1-ramp(1.34,1.45)))[1:,None])
        dv-=gaussian_filter1d(dv,3.8,axis=0)
        dv+=normal(drift)*(np.r_[0,delta]-np.r_[delta,0])[:,None]
        gr[1:]+=dv
        gr[:-1]-=dv
        gu+=gr*hu[:,None]*.001
        gf+=gr*hf[:,None]*.001
        grad-=vec*dot(grad,vec)[:,:,None]
        grad/=norm(values)[:,:,None]
        grad+=fit(norm(values)-1,12)[:,:,None]*vec
        return loss*.5,grad[window].ravel()
    solve=minimize(objective,initial[window].ravel(),jac=True,method='L-BFGS-B',options=dict(maxiter=1500,maxls=60,ftol=1.e-11))
    assert np.isfinite(solve.fun) and solve.success,solve.message
    initial[window]=normal(solve.x.reshape(-1,3,3))
    u,f,b=initial.transpose(1,0,2)
    return u,f,b

def balance(turn):
    u,f,hu,hf=original('L ')
    # Fold out from the existing elbow plane. Let the free hand lead the turn and settle after it.
    amount=ramp(.45,.544)*(1-ramp(.92,1.27))
    line=normal(hu[:,None]*u+hf[:,None]*f)
    pole=normal(u-dot(u,line)[:,None]*line)
    lead=amount*(.18*(1-ramp(.66,.88)))
    travel=rotate(Z,turn-lead)
    # Let the left arm lead, then lag the shoulder instead of snapping round with it.
    elevation=-.055-.385*ramp(.685,.935)
    lift=rotate(normal(np.cross(line,Z)),amount*(elevation-np.arcsin(line[:,2])))
    line=mv(travel@lift,line)
    pole=mv(travel@lift,pole)
    line=normal(mix(line,gaussian_filter1d(line,3.0,axis=0),amount))
    pole=normal(pole-line*dot(pole,line)[:,None])
    theta=np.arccos(dot(u,f))
    theta+=amount*(np.radians(22+5*ramp(.68,.92))-theta)
    a=np.arctan2(hf*np.sin(theta),hu+hf*np.cos(theta))
    U=np.cos(a[:,None])*line+np.sin(a[:,None])*pole
    F=np.cos((theta-a)[:,None])*line-np.sin((theta-a)[:,None])*pole
    return U,F

def targets():
    pos,rot=p.copy(),q.copy()
    turn=torso(pos,rot)
    for j,l in enumerate(sides):
        sh=pos[:,index[l+'UpperArm']]
        old_u,old_f,hu,hf=original(l)
        if j:
            u,f,b=stroke(sh)
            # Flatten the blade into the cut. Return to the exact grip roll at either end.
            old=q[:,-1]@axes[-1]
            rel=mv(trans(old),old_f)
            roll=np.arctan2(rel[:,2],rel[:,0])
            roll*=1-ramp(.45,.63)*(1-ramp(.97,1.35))
            mount=rotate(b,roll)@arm_frame(b,f)
            hand=mount@axes[-1].T
        else:
            u,f=balance(turn)
            hand=np.array([swing(a,b) for a,b in zip(old_f,f)])@q[:,index[l+'Hand']]
        # Carry the rigid sleeve onto the new forearm direction, keeping its bind cuff axis.
        fore=mv(hand,unit(H(l+'Hand')-H(l+'Forearm')))
        lower=np.array([swing(a,b) for a,b in zip(fore,f)])@hand
        pivot=H(l+'UpperArm')
        e=elbow[j]
        body=rot[:,index['Spine3']]
        ref=mv(body,e-pivot)
        upper=np.array([swing(a,b) for a,b in zip(ref,u)])@body
        rel=Rotation.from_matrix(lower@(neutral if j else I)@trans(upper)).as_quat()
        roll=np.unwrap(2*np.arctan2(dot(rel[:,:3],u),rel[:,3]))
        share=.45*roll*smooth(t/.3)*smooth((t[-1]-t)/.38) if j else np.zeros(len(t))
        for k in range(window.start,window.stop):
            def setbone(name,location,rotation):
                i=index[name]
                pos[k,i]=location
                rot[k,i]=rotation
            dst=sh[k]+hu[k]*u[k]
            setbone(l+'UpperArm',sh[k],R(u[k],share[k])@upper[k])
            setbone(l+'Forearm',dst,lower[k])
            setbone(l+'Hand',dst+hf[k]*f[k],hand[k])
            for name in [l+d+str(i) for d in digits for i in range(1,4)]+(['Sword'] if j else []):
                i=index[name]
                pos[k,i]=pos[k,index[l+'Hand']]+hand[k]@(H(name)-H(l+'Hand'))
                rot[k,i]=hand[k]
            # Reuse the fitted ring centres and twist distribution of motion.action.
            for i,row in enumerate(s['arms'][j][:11]):
                if i==4:continue
                a=[.17,.37,.65,.88,1,1,1,1,1,1,1][i]
                blend=[0,0,0,0,0,.12,.28,.46,.64,.82,1][i]
                c=raw[row].mean(0)
                D=rotmix(body[k],upper[k],a)
                D=R(unit(D@(e-pivot)),share[k]*a)@D
                A=lower[k]@(neutral if j else I)
                M=rotmix(D,A,blend)
                center=(sh[k]+D@(c-pivot))*(1-blend)+(dst+A@(c-e))*blend
                center+=body[k,:,0]*(1-2*j)*np.interp(i,[0,1,3,4,10],[13,16,5,0,0])
                setbone(l+'UpperArm_'+str(i),center,M@(twist(i).T if j else I))
    return pos,rot
