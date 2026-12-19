"""Sample the MM9 takes at 60 Hz. Keep donor directions and solve to the bind lengths."""
from weights import *
from scipy.interpolate import PchipInterpolator
roles={
    'Standing':('evilsorcerer','Standing',80),
    'Walking':('ebora','Walking',24),
    'Jog':('ebora','Running',21),
    'Attack':('evilsorcerer','AttackRanged',42),
    'Cast':('evilsorcerer','AttackRanged2',43),
    'Hit':('evilsorcerer','Hit',21),
    'Fidget':('evilsorcerer','Fidget2',56),
    'Death':('lich','Death2',35),
    'Dead':('lich','Death2',30)}
cycles=('Walking','Jog')
def sampling(key):
    actor,take,last=roles[key]
    m=source(actor)
    end=float(m.clip_times(take)[-1])
    keys={
        'Attack':([0,10,15,16.5,20.5,24.5,34,last],[0,.33,.458,.50,.713,.731,1.30,end]),
        'Cast':([0,13,20,21.6,24.5,28,34,last],[0,.62,.944,1.01,1.176,1.178,1.76,end]),
        'Death':([0,3,13,22,26,30,last],[0,.171,.57,.87,1.08,1.43,end]),
        'Dead':([0,last],[end,end]),
        'Hit':([0,3,9,last],[0,.341,.737,end])}
    return m,take,PchipInterpolator(*keys.get(key,([0,last],[0,end])))(np.arange(2*last+1)/2)

def envelope(f,start,up,hold,end):
    return smooth(np.minimum((f-start)/(up-start),(end-f)/(end-hold)))

def footstep(key,f,l,s):
    p=np.array([s*.097,.012-s*.014,.129])
    angle=turn=height=0.
    if key in cycles:
        jog=key=='Jog'
        stride,stance,lead=(2.17,.392,.177) if jog else (1.22,.55,.48)
        phase=(f/roles[key][-1]-lead+(l=='R')*.5)%1
        swing=max(0,(phase-stance)/(1-stance))
        # During stance the contact patch is fixed in world coordinates.
        p[1]=.024+stride*(phase-.51*stance-smooth(swing))
        height=(.164 if jog else .084)*np.sin(np.pi*swing)**1.5*(1.34-.72*swing)
        angle=(.66 if jog else .37)*envelope(phase,stance-.143,stance+.019,stance+.07,.92)-.155*(smooth(1-phase/.108)+smooth((phase-.84)/.14))
        p[0]*=.9
    elif l=='L' and key in ('Attack','Cast'):
        a=key=='Attack'
        step=envelope(f,9,18,27,38) if a else envelope(f,6,16,30,40)
        p+=step*np.array([.012,-.207,0] if a else [.177,-.156,0])
        height=.06*np.sin(np.pi*step)
        turn=(.067 if a else .57)*step
    elif l=='R' and key=='Cast':
        step=envelope(f,16,22,25,30)
        p+=step*np.array([-.034,.152,0])
        height=.045*np.sin(np.pi*step)
        turn=-.36*step
    q=rot(Z,turn)@rot(X,angle)
    sole=part('Sole','Heel')
    sole=V[sole[s*V[sole,0]>0]]-heads['B_'+l+'_Foot']
    pivot=sole[(sole@q[2]).argmin()]
    p[2]=height-pivot@q[2]
    p[1]+=pivot[1]-(q@pivot)[1] if angle else 0
    return p,q

def body(key):
    m,clip,times=sampling(key)
    last=roles[key][-1]
    impact={'Attack':21,'Cast':25}.get(key,0)
    leaders={'Attack':'LR','Cast':'L'}.get(key,'')
    special=key=='Cast'
    death=key=='Death'
    gait=key in cycles
    samples=[sample(m,clip,t) for t in times]
    samples[-1]=samples[0] if not death else samples[-1]
    if special:
        for i in range(56,68):
            samples[i]={k:mix(v,samples[68][k],smooth((i-56)/12)) for k,v in samples[56].items()}
    d0=samples[0]
    scale=(length('B_L_Thigh','B_L_Calf')+length('B_L_Calf','B_L_Foot'))/(
        norm(d0['L Thigh']-d0['L Calf'])+norm(d0['L Calf']-d0['L Foot']))
    coords=[]
    turns=[]
    for frame,d in enumerate(samples):
        f=frame/2
        effect=1. if gait or key=='Standing' else smooth(f/3) if death else smooth(min(f/(2 if key=='Hit' else 5),(last-f)/6))
        release=envelope(f,impact-4.25,impact-.5,impact+3.45,impact+10) if impact else 0.
        fall=smooth((f-13)/13) if death else 0.
        landing=smooth((f-21)/6) if death else 0.
        Xp={}
        Rp={}
        def put(k,q,pos=None):
            p=parents[k]
            Xp[k]=pos if pos is not None else Xp[p]+Rp[p]@(heads[k]-heads[p])
            Rp[k]=q
        def at(k,point):return Xp[k]+Rp[k]@(point-heads[k])
        def relative(k):return (d[k]-d0[k])*scale
        D={k:mix(idle[k],d[k],effect) for k in idle.keys()&d.keys()}
        P0=yaw(axis(D,'Thigh'))
        rp=relative('hip')
        rc=relative('Spine2')
        if special:
            drop=max(0,-rc[2]-.083)
            rp+=np.array([0,-drop*.76,drop*.66])
            rc+=np.array([0,-drop*1.03,drop*.52])
        if key=='Attack':
            gain=max(0,-rp[2]-.17)
            rp+=np.array([0,-gain*.67-.033*release,gain])
            rc+=np.array([0,-gain*.80,gain])
        hip0=np.array([0.,.012,.936])
        hip=hip0+effect*rp
        chest=hip0+(heads[ch]-heads[pel])+effect*rc
        turn=torso(D)
        if key=='Standing':
            breath=.5-.5*np.cos(2*np.pi*f/last)
            hip=hip0+X*.0065*np.sin(2*np.pi*f/last)
            chest=hip0+(heads[ch]-heads[pel])-Y*.007*breath
            turn=slerp(torso(idle),turn,.37)
        if key=='Fidget':
            hip[0]+=.032*envelope(f,3,17,42,54)
            turn=slerp(turn,torso(idle),.75*effect)
        if gait:
            hip[0]=rp[0]*(.51 if key=='Jog' else .7)
            hip[1]=.01
            hip[2]=(.878 if key=='Jog' else .907)+rp[2]*.63
            turn=slerp(I,turn,.65 if key=='Jog' else .34)
            chest=hip+turn@(heads[ch]-heads[pel])
        if death:
            prone=yaw(axis(D,'Thigh'))@rot(X,np.pi/2)
            line=unit(D['Neck']-D['hip'])
            P0=slerp(P0,aim(Z,line)@P0,fall)
            P0=slerp(P0,prone,landing)
            turn=slerp(turn,prone,landing)
            hip[2]=mix(hip[2],.14,landing)
            chest=hip+length(pel,ch)*unit(mix(unit(chest-hip),prone@Z-.035*Z,landing))
        if special:turn=rot(X,-.24*release)@turn
        footpos={}
        for l,s,_ in hands:
            k='B_'+l+'_'
            footpos[l]=footstep(key,f,l,s)
            foot=footpos[l][0]
            offset=hip+P0@(heads[k+'Thigh']-heads[pel])-foot
            reach=length(k+'Thigh',k+'Calf')+length(k+'Calf',k+'Foot')-.00075
            if not death or f<=5:hip[2]=min(hip[2],foot[2]+np.sqrt(reach**2-offset[:2]@offset[:2]))
        put(pel,P0,hip)
        chest=hip+unit(chest-hip)*length(pel,ch)
        for b,joint in [(sp,'Spine'),(mid,'Spine1')]:
            t=(heads[b][2]-heads[pel][2])/length(pel,ch)
            bend=(d[joint]-mix(d['hip'],d['Spine2'],t))-(d0[joint]-mix(d0['hip'],d0['Spine2'],t))
            put(b,slerp(P0,turn,t),mix(hip,chest,t)+effect*scale*bend*(1-landing)*(.3 if gait else 1))
        put(ch,turn,chest)
        face=aim(Z,unit(D['Head']-D['Neck']))
        face=slerp(I,face,.50)@slerp(I,yaw(axis(D,'UpperArm')),.31)
        face=slerp(face,rot(X,-.11),release)
        if death:face=slerp(face,turn@rot(Z,-1.05*landing),fall)
        put(neck,slerp(turn,face,.51))
        put(head,face)
        if key=='Standing':
            Xp[ch]=chest=hip0+(heads[ch]-heads[pel])-Y*.007*breath
            Xp[head]=hip0+(heads[head]-heads[pel])-Y*.010*(.5-.5*np.cos(2*np.pi*f/last-.43)-(.5-.5*np.cos(.43)))
        if key=='Fidget':
            look=envelope(f,19,29,36,47)
            Rp[head]=slerp(face,rot(Z,.39),look)
            Rp[neck]=slerp(turn,Rp[head],.5)
            face=Rp[head]
        panel_angle=0
        for i,(l,s,side) in enumerate(hands):
            k='B_'+l+'_'
            a,b,c=[k+x for x in ('Thigh','Calf','Foot')]
            ankle,boot=footpos[l]
            hipjoint=at(pel,heads[a])
            v=ankle-hipjoint
            u=unit(v)
            pole=unit(D[l+' Calf']-(D[l+' Thigh']+D[l+' Foot'])/2+boot@np.array([s*.015,-.55,0]))
            pole=unit(pole-u*(pole@u))
            t=(length(a,b)**2-length(b,c)**2+v@v)/(2*norm(v))
            knee=hipjoint+u*t+pole*np.sqrt(max(0,length(a,b)**2-t*t))
            if death:
                give=smooth((f-5)/10)
                leg=unit(d[l+' Calf']-d[l+' Thigh'])
                shank=unit(d[l+' Foot']-d[l+' Calf'])
                # Settle the very wide Lich splits within the trailing cloth.
                back=prone@(-Z+s*X*(.07 if s==1 else .126))
                leg=unit(mix(leg,back-.18*Z,landing))
                shank=unit(mix(shank,back-.11*Z,landing))
                # The Lich floats. Keep his knee pole, swivel on the boot and let the knees buckle.
                pole=d[l+' Calf']-d[l+' Thigh']
                away=unit(prone@(-Z+s*X*.10))
                path=hipjoint+away*mix(.15,.80,smooth((f-8)/18))
                path[2]=.129-.084*smooth((f-19)/6)
                ankle=mix(ankle,path,give)
                v=ankle-hipjoint
                u=unit(v)
                pole=unit(mix(-Y,pole,give)-Z*.42*give)
                pole=unit(pole-u*(pole@u))
                t=(length(a,b)**2-length(b,c)**2+v@v)/(2*norm(v))
                knee=hipjoint+u*t+pole*np.sqrt(max(0,length(a,b)**2-t*t))
                knee=mix(knee,hipjoint+length(a,b)*leg,landing)
                ankle=mix(ankle,knee+length(b,c)*shank,landing)
                boot=slerp(boot,yaw(axis(D,'Thigh'))@rot(Z,s*(.63+.13*s))@rot(X,2.88),smooth((f-14)/13))
            turnleg=slerp(I,P0,smooth((f-5)/10)) if death else I
            put(a,aim(turnleg@(heads[b]-heads[a]),knee-hipjoint)@turnleg)
            put(b,aim(turnleg@(heads[c]-heads[b]),ankle-knee)@turnleg,knee)
            put(c,boot,ankle)
            put(k+'Toe0',boot)
            panel_angle=max(panel_angle,np.arctan2(hipjoint[1]-knee[1],hipjoint[2]-knee[2]))
            a,b,c=[k+x for x in ('UpperArm','Forearm','Hand')]
            A,E,B=[D[l+' '+x] for x in ('UpperArm','Forearm','Hand')]
            upper,lower=unit(E-A),unit(B-E)
            drive=release
            relax=1-effect if not gait else 0
            if key=='Standing':relax=.88+.12*np.cos(np.pi*f/last)**2
            if key=='Attack':relax=max(relax,.72*envelope(f,26,31,34,41))
            if gait:
                upper=unit(upper+X*s*(.145-s*upper[0]))
                lower=unit(lower+X*s*(.145-s*lower[0]))
            if relax:
                upper=unit(mix(upper,[s*.104,.067,-.99],relax))
                lower=unit(mix(lower,[s*-.044,-.255,-.955],relax))
            if special:
                openout=envelope(f,5,11,20,24)
                upper=unit(upper+turn@X*s*.52*openout)
                lower=unit(lower+turn@X*s*.38*openout)
            if key=='Fidget':
                folded=envelope(f,4,18,40,52)
                guard=effect*(1-folded)
                upper=unit(mix(upper,[s*.18,-.71,-.68],guard))
                lower=unit(mix(lower,[s*-.11,-.86,-.36],guard))
                under=s==1
                upper=unit(mix(upper,turn@unit(np.array([s*.02,-.64 if under else -.70,-.84 if under else -.69])),folded))
                lower=unit(mix(lower,turn@unit(np.array([-s,-.055 if under else -.095,-.075 if under else .06])),folded))
            if death:
                upper+=s*turn@X*.64*landing
                for v in (upper,lower):
                    v[2]=mix(v[2],-.151,landing)
                upper,lower=unit(upper),unit(lower)
            # Open out a close guard and keep rising elbows outside the hood.
            upper=unit(upper+turn@X*s*(.051+max(0,(turn.T@upper)[2])*.17))
            lower=unit(lower+turn@X*s*.041)
            if key=='Attack':upper=unit(upper+turn@X*s*.37*envelope(f,1,5,11,17))
            if l in leaders:
                target=unit(np.array([s*.10,-1.,.28 if special or key.startswith('Attack') else .09]))
                upper=unit(mix(upper,target,drive*(.9 if special else .60)))
                lower=unit(mix(lower,target,drive*(.95 if special else .69)))
            # Keep some flexion in a thrown elbow and avoid a folded wrist against the biceps.
            transverse=lower-upper*(upper@lower)
            if norm(transverse)<1e-5:transverse=turn@X*s
            flex=np.clip(np.arccos(np.clip(upper@lower,-1,1)),.235,2.38)
            lower=upper*np.cos(flex)+unit(transverse)*np.sin(flex)
            lift=np.clip((np.arccos(np.clip(-upper@turn[:,2],-1,1))-.245)/1.571,0,1)
            clav=k+'Clavicle'
            # Preserve the measured shoulder line, including its roll on the coiled side.
            height=((A-D[l+' Clavicle'])@turn[:,2]+.06)*.23
            rise=.052*lift+effect*height*(1-landing)
            cl=turn@rot(Y,-s*lift*.523)
            put(clav,cl)
            shoulder=at(ch,heads[a])+turn@np.array([s*(.007+.012*lift),-.019*max(0,-(turn.T@upper)[1])*(1-landing),rise])
            if key=='Fidget':
                shoulder+=turn@np.array([0,-.021,-.041 if under else -.021])*folded
            if key=='Standing':
                shoulder=hip0+(heads[a]-heads[pel])+np.array([s*.007,-.009,0]) + [0,-.003*breath,.002*breath]
            ra=aim(heads[b]-heads[a],upper)
            rb=aim(heads[c]-heads[b],lower)
            put(a,ra,shoulder)
            put(k+"Cap",slerp(cl,ra,.46),shoulder)
            put(b,rb)
            h,n=palm(s)
            wrist=aim(rb@h,lower)@rb
            # Palm normal points at the player's chest. The fingers extend up and fan outward.
            openhand=basis(np.array([s*.055,-.41,1]),-Y)@basis(h,n).T
            hand=slerp(wrist,openhand,release if l in leaders else smooth(release)*.88)
            put(c,hand)
            put(a+'Twist',ra)
            twist=aim(hand@h,lower)@hand
            put(b+'Twist',slerp(rb,twist,.72))
            put('Socket_Palm_'+side,hand)
            for j,name in enumerate(digits):
                for phalanx in (1,2,3):
                    spread=[-.115,-.09,-.02,.04,.12][j]*release
                    q=rot(n,s*spread)@rot(unit(np.cross(h,n)),-release*(.10*phalanx if j else .045))
                    put(k+name+str(phalanx),hand@q)
            for j,factor in enumerate([.33,.79,1.]):
                hair=k+'Hair'+str(j)
                tuck=landing if l=='L' else envelope(f,20,23,25,30) if special else 0
                offset=turn@X*(-s*.018*tuck*factor)
                if key=='Fidget':
                    offset+=turn@Z*(.035*factor**2*folded)
                put(hair,slerp(face,turn,factor),mix(at(head,heads[hair]),at(ch,heads[hair]),factor)+offset)
        for j in range(4):
            q=P0 if death else rot(X,-panel_angle*(.97+.019*j))@P0
            put(f'B_Panel_{j}',q)
        coords.append(Xp)
        turns.append(Rp)
    # Carry roll between consecutive directions, distributing residual roll over the
    # whole arc. Direct rest-to-frame alignment flips near a vertical arm.
    for l,s,side in hands:
        k='B_'+l+'_'
        a,b,c=[k+x for x in ('UpperArm','Forearm','Hand')]
        h,n=palm(s)
        for start,end in [(a,b),(b,c)]:
            dirs=[unit(p[end]-p[start]) for p in coords]
            track=[turns[0][start]]
            for u,v in zip(dirs,dirs[1:]):track.append(aim(u,v)@track[-1])
            roll=Rotation.from_matrix(track[0]@track[-1].T).as_rotvec()@dirs[-1]
            for f,r in enumerate(turns):
                r[start]=rot(dirs[f],roll*smooth(f/(2*last))*(not death))@track[f]
        target=turns[2*impact][c]
        wrist=aim(h,heads[c]-heads[b])
        contact=turns[2*impact][b].T@target
        follow=aim(contact@h,unit(heads[c]-heads[b]))@contact@wrist.T
        for f,(r,p) in enumerate(zip(turns,coords)):
            alpha=envelope(f*.5,impact-6,impact-.5,impact+3.45,impact+10) if l in leaders else 0
            fore=unit(heads[c]-heads[b])
            # Decompose wrist motion into axial roll and extension.
            ax=slerp(I,follow,alpha)
            swing=contact@(follow@wrist).T
            hand=r[b]@slerp(I,swing,alpha*.765)@ax@wrist
            if s<0:hand=hand@rot(n,-alpha*.056)
            if key=='Fidget':
                fold=envelope(f*.5,4,18,40,52)
                direction=unit(p[c]-p[b])
                target=basis(direction,Y)@basis(h,n).T
                hand=slerp(hand,target,fold)
                if s==1:hand=rot(turn@Z,-.47*fold)@hand
            # The distal upper arm rolls into the plane of the elbow.
            axis_arm=unit(p[b]-p[a])
            bend=unit(p[c]-p[b])
            bend_plane=np.cross(axis_arm,bend)
            roll=(r[a]@X)@bend_plane
            distal=aim(bend,axis_arm)@r[b]@aim(unit(heads[b]-heads[a]),fore)
            r[a]=slerp(r[a],distal,.32)
            r[k+'Cap']=slerp(r[k+'Clavicle'],r[a],.45)
            # Keep the inside loop at half the flexion, centered at the elbow.
            r[a+'Twist']=slerp(r[a],r[b],.5)
            r[b+'Twist']=r[b]@slerp(I,follow,alpha*.67)
            for start in [a,b]:
                p[start+'Twist']=p[start]+r[start]@(heads[start+'Twist']-heads[start])
            p[a+'Twist']=p[b]+r[a+'Twist']@(heads[a+'Twist']-heads[b])
            shift=hand@r[c].T
            for joint in ['Socket_Palm_'+side]+[k+digit+str(j) for digit in digits for j in (1,2,3)]:
                p[joint]=p[c]+shift@(p[joint]-p[c])
                r[joint]=shift@r[joint]
            r[c]=hand
    positions=np.array([[p.get(k,heads[k]) for k in names] for p in coords])
    rotations=np.array([[r.get(k,I) for k in names] for r in turns])
    if death:
        from fall import land
        land(positions,rotations)
        bodyids=np.setdiff1d(np.arange(len(V)),np.r_[coat.ravel(),panel.ravel()])
        for f,(p,r) in enumerate(zip(positions,rotations)):
            low=skin(p,r,np.setdiff1d(bodyids,part('Hair')))[:,2].min()
            if f<18:p[:,2]-=low
            for _ in range(3):
                hairids=part('Hair')
                h=skin(p,r,hairids)
                for l,s,_ in hands:
                    bones=[idx('B_'+l+'_Hair'+str(j)) for j in range(3)]
                    for b in bones:
                        mask=W[hairids,b]>.15
                        if mask.any():
                            p[b,2]+=max(0,.002-h[mask,2].min())*.75
            if f<18:p[:,2]-=min(0,skin(p,r,bodyids)[:,2].min())
    else:
        positions[-1],rotations[-1]=positions[0],rotations[0]
    return positions,rotations,scale

if __name__=='__main__':
    data=dict(names=names,H=H,parents=par,weights=W)
    for key in roles:
        if key=='Dead':
            x,r=[np.repeat(a[-1:],61,axis=0) for a in (x,r)]
        else:
            x,r,scale=body(key)
        if key not in (*cycles,'Standing','Dead'):
            # Close every action on the same breathing pose.
            for f in [0,-1] if key!='Death' else [0]:
                x[f],r[f]=data['StandingX'][0],data['StandingR'][0]
        data[key+'X']=x
        data[key+'R']=r
        data[key+'Scale']=scale
        print(key, np.round(np.ptp(x[:,0],axis=0),3), 'floor',min(skin(a,b)[:,2].min() for a,b in zip(x,r)).round(3),
              'hand',*[round(norm(np.diff(x[:,idx('B_'+l+'_Hand')],axis=0),axis=1).max()*60,2) for l,_,_ in hands])
    np.savez(w/'body.npz',**data)
