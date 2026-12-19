"""Bake ten independently driven cloth chains, with a damped inertial offset and leg contact."""
from rig import *
from scipy.ndimage import gaussian_filter1d
def drape(role,G):
    walk=role in ('Walking','Jog')
    death=role=='Death'
    bones=np.array(chains)
    base=bind[bones,:3,3]
    goal=np.empty((len(G),*base.shape))
    R=np.empty((len(G),3,3,3))
    section=base[0,:,2]
    lower=np.concatenate(legs)
    T=np.clip((1128-section)/1030,0,1)
    for k,g in enumerate(G):
        belt=g[index['Spine1']]
        hips=apply(g[index['Pelvis']],pel)
        waist=apply(belt,[0,0,1128])
        knees=np.array([apply(g[index[x+' XhalfCalf']],bind[index[x+' XhalfCalf'],:3,3]) for x in sides])
        feet=np.array([apply(g[index[x+' Foot']],bind[index[x+' Foot'],:3,3]) for x in sides])
        cloud=skinning(g,lower)
        ground=cloud[:,2]-hips[2]
        travel=cloud[:,1]-hips[1]
        step=abs(feet[0,1]-feet[1,1])/775
        # The knee supports the shell. Continue the lower tangent out past the calf.
        extent=[]
        for direction in [-1,1]:
            depth=travel*direction
            f=max(240,(depth-.68*np.maximum(0,-ground-514)).max()+64)
            a=max(162,.48*f+52,(depth-1.11*np.maximum(0,-ground-75)).max()+35)
            b=max(f+42,(depth-.72*np.maximum(0,ground+551)).max()+43)
            if role=='Walking' and direction==1:
                b=min(434,b)
                f=min(f,b-9)
            if role in ('Standing','Fidget'):a,f,b=(139,171,199) if direction<0 else (157,214,258)
            if direction<0 and role not in ('Standing','Fidget'):
                f+=78 if walk else 110
                a=max(a,min(.62*f+21,362))
                if role=="Jog":
                    knee_depth=(depth-.87*np.maximum(0,-ground-366)).max()
                    a=max(205,.66*knee_depth+110)
                    f=max(429,knee_depth+232)
                    b=max(f+42,(depth-.8*np.maximum(0,160-cloud[:,2])).max()+72)
                b=max(b,f+34)
            extent.append([a,f,b])
        sweep=0
        if role=='Attack':
            phase=k/(len(G)-1)
            sweep=np.interp(phase,[0,.21,.4,.6,.81,1],[0,.41,.13,1,.28,0])
        for h,z in enumerate(section):
            t=T[h]
            r=relative(belt[:3,:3],.45 if role=="Attack" and h==0 else .24 if h==0 else .03)
            center=hips+Z*(z-860)
            x,y,_=(base[:,h]-z*Z).T
            front=np.clip(.5-y/(1.3*(105+t*94)),0,1)
            width=1-.225*t if role in ("Standing","Fidget") else 1.06-.22*t
            if walk:width-=.085*min(1,2.4*t)
            q=base[:,h].copy()-z*Z
            q[:,0]*=width
            if h==0 and not walk:q[:,0]*=1.06
            if role=="Jog" and h==0:q[:,0]+=np.sign(x)*9*front**2
            if walk:
                q[:,0]+=np.sign(x)*(step*t*t*49)*front**4
            f,b=np.array(extent)[:,h]
            scale=(y.min()+y.max())*.5
            v=(y-scale)/np.ptp(y)
            q[:,1]=(b-f)*.5+(b+f)*np.sign(v)*.5*(2*abs(v))**(.51 if role=="Jog" else .77 if h else .94)
            q[:,2]-=t*t*18
            if h==2:
                center[2]=max(center[2],100)
                if walk:q[:,2]+=front**2*step*77+(1-front)**2*step*31
            if walk:q[:,2]+=max(0,f-290)*t*.16*front
            if role=="Jog" and h==0:q[:,1]-=front**2*(35+61*np.clip(abs(x)/110,0,1))
            if role=="Attack":
                q[:,0]+=sweep*t*t*(159+79*np.sign(x))
                q[:,1]+=sweep*t*t*(146+72*(1-2*front))
            if death:
                fold=np.clip((801-hips[2])/280,0,1)
                fall=np.clip((495-hips[2])/303,0,1)
                if k>=75:fall=.974
                # As the knees make contact, the back piles up round the heels. Lay the
                # lower panels down with the shins, keeping the opening on the underside.
                angle=[74*fall,38+52*fall,66+24*fall][h]*fold
                r=turn(X,angle)
                dz=[-42,0,-12][h]
                offset=[hips+np.array([0,24,dz+24]),knees.mean(0)+[0,49,85-39*fall],
                        feet.mean(0)+[0,-130,9]][h]
                center=mix(center,offset,fold)
                q=mix(q,(base[:,h]-z*Z)*[1.07,1.14-.21*fall,1],fold)
                if h==1:q[:,1]-=54*fold*(1-fall)
                if h<2:q[:,1]+=19*fold*4*fall*(1-fall)*(1-front)**2
                q[:,0]*=1+fold*.07
                if h==0:
                    q[:,1]*=1+.22*fold*(1-fall)
                    q[:,0]+=front*fall**3*41
                    center[1]-=80*fall*(1-fall)*4
                if h==2:q[:,1]*=1-.23*fold
                if h==2:center[1]+=fold*(1-fall)*67
                if h==2:q[:,1]+=50*(1-fold)*(1-front)
                if h:
                    # Spread the open panels around the shoes before the rim comes down.
                    free=np.clip(fall*2.7,0,1)
                    center[1]+=fall*(485 if h==1 else 630)
                    if h==1:center[1]-=74*fall*(1-fall)*4
                    span=[308,374,409,336,129] if h==1 else [278,374,426,345,134]
                    q[:,0]=mix(q[:,0],np.r_[span,-np.array(span[::-1])],free)
                    if h==1:
                        q[:,0]-=np.sign(x)*175*free*(1-fall)*front**4
                    if h==1:
                        q[:,1]+=(120-136*fall**2)*free*(1-front)**2-62*free*front
                    else:
                        q[:,1]+=136*free*(1-front)**2-72*free*front
                        lay=np.clip((fall-.62)/.30,0,1)
                        q[:,1]=mix(q[:,1],y*.065,lay)
                        center[2]=mix(center[2],21,lay)
            R[k,h]=r
            target=q@r.T+center
            target[:,2]=np.maximum(target[:,2],26+5*(3-h)-(21*fall if death and h==2 else 0))
            if death and h==1:target[:,2]=np.maximum(target[:,2],36+24*fold*(1-fall))
            goal[k,:,h]=target
    looping=walk or role in ('Standing','Fidget')
    src=goal[:-1] if looping else goal
    # Damp the hem's response over successive 30 Hz steps, pre-roll the periodic motion.
    pos=src[0].copy()
    speed=pos*0
    sim=np.empty_like(src)
    inertia=np.array([.09,.38,.55])[None,:,None]
    for _ in range(4 if looping else 1):
        for k,tgt in enumerate(src):
            speed=.42*speed+.53*(tgt-pos)
            pos+=speed
            off=np.clip(pos-tgt,[-50,-63,-43],[50,65,41])*inertia
            if death:off*=np.clip((74-k)/5,0,1)
            sim[k]=tgt+off
    if looping:sim=np.concatenate([sim,sim[:1]])
    for k,g in enumerate(G):
        for h in range(3):
            if death and h==2:
                R[k,h]*=np.clip((sim[k,:,h,2].mean()-21)/127,.28,1)
            g[bones[:,h],:3,:3]=R[k,h]
            g[bones[:,h],:3,3]=sim[k,:,h]-base[:,h]@R[k,h].T
        if death:
            b=g[index['Spine1'],:3,:3]
            for j in (0,-1):
                bone=bones[j,0]
                r=R[k,0]
                t=np.clip((320-sim[k,j,0,2])/234,0,1)
                new=relative(b@r.T,.68*t)@r
                g[bone]=at(new,base[j,0],sim[k,j,0])
            ids=np.arange(s['legEnd'],s['arms'])
            z=skinning(g,ids)[:,2].min()
            g[bones,2,3]+=max(0,2-z)
