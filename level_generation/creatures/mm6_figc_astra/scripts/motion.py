"""Fighter performance in model space. Probe every half frame, including exact clip ends."""
from poses import *
from scipy.interpolate import CubicSpline,PchipInterpolator
from math import sin,cos,pi,sqrt,radians
from functools import lru_cache
source=dict(np.load(work/'source.npz'))
gaits={'Walking':1783,'Jog':3007.2,'Sprint':3798,'Running':1850}
def timekeys(k):
    return np.r_[np.arange(round(roles[k]*60))/60,roles[k]]
def plant(s,angle,y,z,width):
    # Centre at the ankle, with heel contact for a negative pitch and toe contact for a positive pitch.
    sign=1-2*s
    foot=rz(-sign*4)@rx(angle)
    b=sides[s]
    heel=H[b+'Foot']
    low=((V[idx[:,0]==keys.index(b+'Foot')]-heel)@foot.T)[:,2].min()
    return np.array([sign*width,y,z-low]),foot
@lru_cache(None)
def path(k):
    # Use installed stance phases and recovery arcs. Keep the sole velocity exact during support.
    y=source[k][:,source['names'].tolist().index('B_L_Foot'),1:]
    phase=np.argmin(abs(y[:,0])+(y[:,1]-y[:,1].min())*2)/(len(y)-1)
    stride=gaits[k]
    run=k in ('Sprint','Jog')
    lift=177 if k=='Sprint' else 162 if run else 72
    duration=710/stride
    start=-287 if run else -278
    stop=start+stride*duration
    # Roll onto the ball on the last third of stance.
    up=46 if run else 29
    steps=np.array([[0,start,0,-6],[duration*.22,start+.22*stride*duration,0,0],
        [duration*.44,start+.44*stride*duration,0,0],[duration*.59,start+.59*stride*duration,0,2],[duration*.85,start+.85*stride*duration,0,24 if run else 15],
        [duration,stop,0,up],[duration+.10*(1-duration),stop+(62 if run else 79),lift*.44,up+16],
        [duration+.26*(1-duration),stop+(47 if run else 64),lift,93 if run else 53],
        [duration+.54*(1-duration),69,lift*.42,62 if run else 26],
        [duration+.76*(1-duration),-223,18 if run else 20,19 if run else 9],
        [duration+.92*(1-duration),start-31,7 if run else 9,-2],[1,start,0,-6]])
    return phase+start/stride,duration,CubicSpline(steps[:,0],steps[:,1:],bc_type='periodic')
def stride_target(s,k,t):
    phase,end,curve=path(k)
    x=(t-phase+s*.5)%1
    y,z,a=curve(x)
    if x<end:
        y=(-287 if k in ('Jog','Sprint') else -278)+x*gaits[k]
        z=0
    return plant(s,a,y,max(0,z),152+13*sin(2*pi*x)**2)
def reach(targets,x):
    return min(f[2]+sqrt(754**2-(f[0]-x-(1-2*s)*127)**2-f[1]**2) for s,(f,_) in enumerate(targets))
@lru_cache(None)
def bounce(k):
    # Filter the change of support across the two feet, including the loop boundary.
    from scipy.ndimage import gaussian_filter1d
    y=[]
    for i,base in enumerate(source[k][:-1,0]):
        t=i/(len(source[k])-1)
        z=849+(base[2]-970)*.45 if k in ('Jog','Sprint') else 860+15*cos(t*4*pi)
        y.append(min(z,reach([stride_target(s,k,t) for s in range(2)],0)))
    smooth=gaussian_filter1d(y,1.55,mode='wrap')
    return CubicSpline(np.linspace(0,1,len(y)+1),np.r_[smooth,smooth[0]],bc_type='periodic')
def solve(p,s,target):
    foot,F=target
    b=sides[s]
    hip=p.at(pelvis,H[b+'Thigh'])+[(1-2*s)*20,0,0]
    hinge=stretch=0
    d=foot-hip
    for _ in range(5):
        knee=H[b+'Calf']+[0,hinge,0]
        thigh=knee-H[b+'Thigh']
        calf=H[b+'Foot']-knee-[0,0,stretch]
        a=(thigh@thigh-calf@calf+d@d)/(2*mag(d))
        perp=unit(np.cross(d,[1,0,0]))
        tip=a*unit(d)+sqrt(max(0,thigh@thigh-a*a))*perp
        u=aim(thigh,tip)
        l=aim(calf,d-tip)
        angle=Rotation.from_matrix(u.T@l).magnitude()*180/pi
        tilt=Rotation.from_matrix(l.T@F).magnitude()*180/pi
        hinge=arc(hinge,34*ease((angle-50)/57),.65)
        stretch=arc(stretch,max(0,tilt-5)*1.12,.6)
    p.leg(s,u,l,F,hip,foot,hinge)
    return np.degrees(np.arctan2(tip[1],-tip[2]))
def cloth(p,s,angle,pace=0):
    b=sides[s]
    flex=Rotation.from_matrix(p.R[keys.index(b+'Thigh')].T@p.R[keys.index(b+'Calf')]).magnitude()*180/pi
    # Allow for weight transfer over the support leg.
    across=max(0,(1-2*s)*p.X[keys.index(pelvis),0])
    for rear in (0,1):
        sign=rear*2-1
        root=b+('Back' if rear else 'Front')
        a=sign*max(0,angle*sign-(0 if rear else 4))
        if rear:a+=30*ease((flex-42)/62)*pace
        for j in range(4):
            k=root+str(j)
            M=rx(a*[1.02,1.08,.82,.16][j])
            x=p.at(pelvis,H[k]) if not j else p.at(root+str(j-1),H[k])
            if not j:x[1]+=sign*(7+pace*(20+.88*abs(a))+ (0 if rear else .59*across+.8*abs(a)+max(0,flex-29)*.52))
            p.put(k,M,x)
def trunk(p,lean=0,turn=0,look=0,nod=0):
    for k,j,t in [('B_Spine',pelvis,.18),('B_Spine1','B_Spine',.63),(chest,'B_Spine1',1)]:
        p.put(k,mix(p.R[keys.index(pelvis)],rz(turn),t)@rx(lean*t),p.at(j,H[k]))
    M=p.R[keys.index(chest)]
    for k,j,t in [('B_Neck',chest,.5),('B_Head','B_Neck',1)]:
        p.put(k,M@rz(look*t)@rx(nod*t),p.at(j,H[k]))
def key(t,*rows):
    a=np.array(rows)
    return PchipInterpolator(a[:,0],a[:,1:])(t)
def chop(t):
    return ease(t/.4)*ease((1-t)/.315),ease((t-.415)/.19)*ease((1-t)/.315)
def action(k,t):
    # Chest pitch, yaw, eye line, chin, sink, left guard, right recovery.
    if k=='Hit':
        u=ease(t/.34)*ease((1-t)/.66)
        return np.array([21,8,-9,16,56,1,.28])*u
    if k=='Fidget':
        a=key(t,[0,0],[.22,-31],[.31,-34],[.61,35],[.71,31],[.86,0],[1,0])[0]
        u=sin(t*pi)**2
        return np.array([2*u,.29*a,.83*a,3*u+8*ease((t-.7)/.16)*ease((1-t)/.14),6*u,.29*u,.21*u])
    if k=='Attack':
        u,a=chop(t)
        return np.array([-5*u+20*a,-19*u+39*a,18*u-37*a,5*u-20*a,8*u+39*a,.59*u-.16*a,0])
    return np.zeros(7)
def arms(p,k,t,breathe):
    run=k in ("Jog","Sprint")
    M=p.R[keys.index(chest)]
    for s,b in enumerate(sides):
        swing=sin(2*pi*t+pi*s) if k in gaits else 0
        elbow=np.array([[296,-55,1141],[-284,-12,1129]][s],float)
        elbow+=[0,-(105 if run and not s else 0),4*breathe+(70 if run and not s else 0)]
        direction=np.array([[4,-233,-53],[-26,-52,-233]][s])
        U=rz([-7,-16][s])@rx([(-17 if run else -7),-11][s]+breathe*1.25+swing*1)
        guard,back=action(k,t)[5:]
        cap=I
        shift=np.zeros(3)
        lift=0
        if not s:
            openout=(.9 if k=='Attack' else 0)*guard
            elbow+=[185*openout-94*guard,-192*guard,160*guard]
            direction=direction+[-34*guard+95*openout,30*guard,134*guard]
            U=rz(-7+23*openout)@rx(-7-31*guard) if guard else U
            if k=='Hit':
                direction=direction+[-130*guard,55*guard,32*guard]
                U=rz(-23*guard)@U
            lift=guard*.92 if k=='Hit' else guard
            cap=rx(-12*guard)
            shift=np.array([17*guard,-44*guard,53*guard])
        elif k=='Attack':
            seconds=t*1.5
            x,y,z,pitch,yaw,roll,reach,lift=key(seconds,
                (0,-284,-12,1129,-11,-16,0,0,0),
                (.26,-355,19,1160,-47,-28,-8,-34,.23),
                (.56,-473,-124,1408,-132,-16,-29,-118,1),
                (.65,-460,-152,1436,-143,-10,-29,-126,1),
                (.81,-392,-212,1416,-110,-6,-29,-110,.95),
                (.90,-295,-328,1334,-31,1,-29,-54,.84),
                (1.03,-303,-264,1204,6,9,-29,-17,.48),
                (1.12,-340,-210,1190,9,8,-19,-10,.35),
                (1.5,-284,-12,1129,-11,-16,0,0,0))
            elbow=np.array([x,y,z])
            direction=rx(reach)@np.array([-26+65*lift,-52,-233])
            U=rz(yaw)@rx(pitch)@ry(roll)
            cap=ry(16*lift)@rx(-14*lift)
            shift=np.array([-33*lift,-57*lift,86*lift])
        else:
            elbow+=[-95*back,57*back,32*back]
            U=U@rx(-55*back)
            direction=rx(-32*back)@direction
        pump=swing*([3.5,7.5][s] if run else [2,4][s])
        pivot=H[b+'UpperArm']
        elbow=pivot+rx(pump)@(elbow-pivot)
        p.arm(s,p.at(chest,elbow),M@rx(pump*.53)@direction,M@rx(pump*.53)@U@handR[s],M@cap,M@shift,lift,pump)
def release(p,s,thumb,fingers,travel):
    b=sides[s]
    palm=b+'Hand'
    B=np.diag(grasp['signs'][s])@grasp['basis']
    Q=p.R[keys.index(palm)]
    for i in range(5):
        prev=palm
        for j,k in enumerate(k for k in keys if k.startswith(b+'Finger'+str(i))):
            if i==0:
                D=rx(34*thumb)@rz(-[12,18,42][j]*thumb)
            else:
                D=rx(-([15,60,106] if i==4 and not s else [26,82,141])[j]*fingers)
            p.put(k,Q@B@D@B.T,p.at(prev,H[k]))
            prev=k
    p.X[keys.index(props[s])]+=Q@B@[(0 if s else 4.5*ease((fingers-.25)/.55)),-travel-(0 if s else 2*ease((fingers-.36)/.47)),0]
def fall(sec):
    p=frame('Standing',0)
    recoil=ease(sec/.46)*ease((1.24-sec)/.63)
    spread=ease((sec-.27)/.54)
    drop=ease((sec-.81)/.84)
    fold=ease((sec-.72)/.52)*ease((1.84-sec)/.57)
    brace=ease((sec-.88)/.48)*ease((1.66-sec)/.33)
    land=ease((sec-1.11)/.54)
    settle=ease((sec-1.42)/.51)
    flop=sin(pi*ease((sec-1.48)/.25))
    trunk(p,-8*recoil+20*brace-4*flop,2*recoil,18*settle,8*recoil+13*brace-20.5*settle-10*flop)
    for s,b in enumerate(sides):
        sign=1-2*s
        elbow=np.array([[296,-55,1141],[-284,-12,1129]][s],float)
        elbow=arc(elbow,np.array([sign*432,-118 if not s else -37,1250]),spread)
        arm=ease((sec-.83-.09*s)/.85)
        elbow=arc(elbow,np.array([sign*368,76-94*brace,1167]),arm)
        direction=arc(np.array([[4,-233,-53],[-26,-52,-233]][s]),
                      np.array([sign*107,-205 if not s else -40,-86 if not s else -192]),spread)
        direction=arc(direction,np.array([sign*100,12-70*brace,-200]),arm)
        U=rz([-7,-16][s]+sign*9*spread)@rx([-7,-11][s]-12*recoil)
        Q=mix(U@handR[s],ry(-sign*4)@rz(sign*31),drop)
        M=p.R[keys.index(chest)]
        p.arm(s,p.at(chest,elbow),M@direction,M@Q,M@rx(27*land)@rz(-sign*13*land)@ry(sign*27*land),
              M@np.array([sign*(17*spread+26*land),-51*land,9*spread-14*land]),pump=-12*spread+24*arm)
        thumb=ease((sec-.38)/.12)-.45*settle
        digits=ease((sec-.46)/.14)-(.23+s*.11)*settle
        release(p,s,thumb,digits,115*sat((sec-.60)/.112)**1.55)
        # Knees buckle under the hit, heels slide out as the weight reaches the seat.
        foot=p.X[keys.index(b+'Foot')].copy()
        p.leg(s,rx(-(40.5-4*s)*fold)@mix(p.R[keys.index(b+'Thigh')],ry(sign*5)@rx(-6),drop),
             rx((19-2*s)*fold)@mix(p.R[keys.index(b+'Calf')],rx(14),drop),
             rx(9*fold)@mix(p.R[keys.index(b+'Foot')],rz(sign*22)@rx(14),drop),
             p.X[keys.index(b+'Thigh')])
        j=keys.index(b+'Foot')
        p.X[j]=arc(foot,p.X[j],ease((sec-.72)/.115))
        p.put(b+'Toe0',p.R[j],p.at(b+'Foot',H[b+'Toe0']))
        angle=Rotation.from_matrix(p.R[keys.index(b+'Thigh')]).as_euler('xyz',degrees=True)[0]
        if sec>.72:
            start=p.X.copy()
            cloth(p,s,angle,.45*fold)
            p.X=arc(start,p.X,ease((sec-.72)/.115))
        for rear in (0,1):
            root=b+('Back' if rear else 'Front')
            drape=ease((sec-.84)/.31) if rear else ease((sec-1.715)/.14)
            for j in range(4):
                name=root+str(j)
                p.put(name,mix(p.R[keys.index(name)],rx(0 if rear else -4),drape),
                      arc(p.X[keys.index(name)],p.at(pelvis,H[name])+[0,[7,4,0,-3][j]+[21,2,-44,-96][j]*brace if rear else -18,0],drape))
    bend=ease((6.7+40.5*fold-6*drop)/43)
    if sec>.72:
        p.put("Gusset",rx(-12*bend),p.at(pelvis,H["Gusset"])+[0,23*bend,26*bend])
    p.put('Sword',ry(-5.4*drop+1.6*brace)@rx(-5.8*drop-8*brace+recoil*.35),p.at(pelvis,H['Sword'])+[-.78-1.6*brace,0,0])
    pitch=key(sec,(0,0),(.52,1),(.85,8),(1.03,28),(1.25,74),(1.38,88),(1.56,90),(1.69,89),(1.83,90),(4,90))[0]
    A=rx(-pitch)
    p.X=p.X@A.T
    p.R=A@p.R
    advance=key(sec,(0,0),(.72,0),(1.03,190),(1.26,540),(1.68,762),(4,762))[0]
    y=arc(0,advance-p.X[keys.index(pelvis),1],ease((sec-.72)/.2))
    p.X+=[0,y,-p.points()[:len(V),2].min()]
    return p
@lru_cache(None)
def separation():return fall(.712)
@lru_cache(None)
def death(sec):
    if sec>1.96:sec=1.96
    p=fall(sec)
    if sec<=.712:return p
    for s,name in enumerate(props):
        i=keys.index(name)
        start=separation()
        a=sec-.712
        R=mix(start.R[i],(rz(15)@rx(90) if not s else rz(-29)@rx(90)@rz(-21.41)),ease(a/.55))
        floor=-(ref[name]@R.T)[:,2].min()
        x=start.X[i].copy()
        x[:2]=arc(x[:2],np.array([[704,-33],[-649,159]][s]),1-(1-sat(a/.6))**1.5)
        if not s:x[1]-=280*sin(pi*sat(a/.6))
        x[1]+=180*ease((a-.34)/.44)
        x[2]=max(floor,x[2]-410*a-4905*a*a)
        p.put(name,R,x)
    return p
def frame(k,t,yaw=0,pitch=0):
    if k in ('Death','Dead'):return death(min(1.96,t*roles[k]) if k=='Death' else 1.96)
    p=Pose()
    walk=k in gaits
    u=sin(t*2*pi)
    run=k in ('Jog','Sprint')
    breathe=u if k=='Standing' else 0
    lean,turn,look,nod,sink,guard,back=action(k,t)
    if walk:
        targets=[stride_target(s,k,t) for s in range(2)]
        z=bounce(k)(t)
    else:
        targets=[plant(s,0,(-6,29)[s],0,152) for s in range(2)]
        z=871+2*breathe-sink
    x=6*u if k=='Standing' else 0
    twist=0
    if k=='Attack':
        load,blow=chop(t)
        x=-38*load+78*blow
        twist=-6.5*load+13*blow
    if walk:
        twist=(-2 if run else -1)*u*(1 if run else sin(2*pi*(t-.795))**2)
        lean={'Walking':3,'Running':5,'Jog':6,'Sprint':11}[k]
        turn=(4 if run else 2)*u
        nod,look=-lean,-turn
    z=min(z,reach(targets,x)+(12 if walk else 0))
    p.put(pelvis,rz(twist),[x,0,z+104])
    for s,target in enumerate(targets):cloth(p,s,solve(p,s,target),walk)
    a=min(np.degrees(np.arctan2(-p.R[keys.index(b+'Thigh'),1,2],p.R[keys.index(b+'Thigh'),2,2])) for b in sides)
    bend=ease((-a-6)/43)
    p.put('Gusset',rx(-12*bend),p.at(pelvis,H['Gusset'])+[0,23*bend,26*bend+(abs(twist)*.66 if k=='Attack' else 0)])
    p.put('Sword',rz(twist)@ry(-3.9 if walk else -abs(twist)*.4)@rx(.7*u if walk else .15*breathe),p.at(pelvis,H['Sword'])+[-.78,0,0])
    trunk(p,.45*breathe+lean,turn,yaw+look,pitch+nod)
    arms(p,k,t,breathe)
    if run:
        floor=p.points()[:len(V),2].min()
        p.X[:,2]-=max(0,floor-17)
    return p
def sample(k,skip=1):
    return [frame(k,t/roles[k]) for t in timekeys(k)[::skip]]
if __name__=='__main__':
    out=dict(names=keys,parent=parent,h=heads/1000,basis=axes,weights=W,v=V,tri=T)
    for k in sys.argv[1:] or roles:
        poses=sample(k)
        out[k+'X']=np.array([p.X for p in poses])/1000
        out[k+'R']=np.array([p.R for p in poses])
        np.save(work/(k+'_skin.npy'),[p.points() for p in poses])
    np.savez(work/'motion.npz',**out)
