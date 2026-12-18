"""Sample FHP in world coordinates, fit the leg paths and solve hands in the moving chest frame."""
from fit import *
from source import source
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from math import atan2,degrees,sqrt
clips={'Standing':('stand1',75),'Walking':('Walk',27),'Running':('run',22),'Fidget':('Fidget4',71),
       'Attack':(None,34),'Hit':('Wince1',21),'Death':('Die1',56),'Dead':(None,1)}
loop=('Standing','Walking','Running')
# Forward reach and recovery share a tangent across the cycle boundary during foot plant.
run_track=CubicSpline([0,.1,.25,.4,.52,.65,.79,.91,1],
                      [-.250,-.081,.166,.371,.420,.249,-.144,-.350,-.250],bc_type='periodic')
run_seconds=source.clip_times('run')[-1]
def sample(name,t):
    w=np.array(source.world(source.sample(name,t) if name else {}))
    w[:,:3]=np.array([[1,0,0],[0,0,-1],[0,1,0]])@w[:,:3]
    w[:,:3,:3]=Rotation.from_matrix(w[:,:3,:3]).as_matrix()
    return w

bind=sample(None,0)
stand=sample('stand1',0)
src={'Pelvis':1,'Spine':38,'Ribs':39,'Chest':40,'Neck':41,'Head':42}
for side,s in sides:
    for name,i in zip(('Clavicle','Upper','Fore','Hand','Calf','Foot'),
                      (61,62,63,64,70,71) if s>0 else (55,56,57,58,67,68)):
        src[name+side]=i
# Source coordinates are mapped to Blender's visual Y-along-bone representation on save.
axes={}
proportions={}
for k,i in src.items():
    j=(i+1 if i not in (1,58,64) else {1:38,58:60,64:66}[i])
    line=bind[j,:3,3]-bind[i,:3,3]
    if k=='Head': line=bind[43,:3,3]-bind[42,:3,3]
    axes[k]=swing(line,B[k]-H[k])@bind[i,:3,:3]
    proportions[k]=np.round([np.linalg.norm(line),np.linalg.norm(B[k]-H[k])],4).tolist()

def two_bone(first,second,to,pole):
    a,b=B[first]-H[first],B[second]-H[second]
    u=unit(to)
    l,m=np.linalg.norm(a),np.linalg.norm(b)
    d=min(l+m-.0025,np.linalg.norm(to))
    x=(l*l-m*m+d*d)/(2*d)
    mid=x*u+sqrt(max(0,l*l-x*x))*unit(pole-u*(pole@u))
    return swing(a,mid),swing(b,d*u-mid)

def curve(t,knots):
    # Duplicate end slopes for a quiet hand-off to and from Standing.
    return CubicSpline([k[0] for k in knots],[k[1:] for k in knots],bc_type='clamped')(t)

def clasp(s):
    if s==1: return [.057,-.245,.956,-.73,-.23,-.66,.08,-1,.18,5]
    return [.076,-.217,.931,-.43,-.23,-.88,.18,-1,.13,5]

def gesture(role,f,t,s,w):
    c=clasp(s)
    if role=='Standing':
        q=np.array(c)
        q[:3]+=[.003*s*sin(2*pi*t),-.003*(1-cos(2*pi*t)),.002*(1-cos(2*pi*t))]
        return q
    def keys(*seq): return curve(f,[(0,*c),*seq,(clips[role][1],*c)])
    if role=='Attack':
        if s<0:
            return keys((6,.181,-.253,1.064,-.22,-.9,.05,.79,-.33,.44,10),
                        (11,.201,-.311,1.205,-.29,-.74,.61,.92,.35,.08,4),
                        (15,.133,-.403,1.239,-.48,-.77,.44,.74,.36,.15,-3),
                        (20,.082,-.355,1.164,-.73,-.54,-.22,.55,-.4,.51,3),
                        (26,.125,-.265,1.039,-.36,-.6,-.61,.56,-.88,.32,9))
        return keys((9,.163,-.222,.983,-.2,-.27,-.93,.7,-.85,.1,10),
                    (17,.226,-.168,.932,.12,-.22,-.96,.79,-.62,.13,7),
                    (25,.175,-.213,.958,-.14,-.27,-.96,.75,-.7,.1,9))
    if role=='Fidget':
        if s>0:
            return keys((12,.117,-.275,1.105,-.37,-.63,.37,.45,-1,.38,13),
                        (23,.154,-.254,1.273,-.63,-.26,.69,.66,-.91,.02,11),
                        (30,.108,-.265,1.317,-.59,-.11,.79,.69,-.74,.27,12),
                        (40,.187,-.281,1.231,-.41,-.46,.65,.71,-.66,.1,9),
                        (54,.185,-.237,1.035,-.34,-.6,-.64,.62,-.91,.18,8))
        return keys((19,.176,-.273,.956,-.24,-.41,-.83,.6,-.8,.1,10),
                    (35,.191,-.28,.975,-.29,-.52,-.72,.44,-.92,.1,12),
                    (54,.143,-.273,.945,-.39,-.29,-.81,.57,-.9,.1,8))
    if role=='Hit':
        return keys((6,.18,-.266,1.13+.043*s,-.23,-.74,.33,.79,-.7,.38,13),
                    (10,.219,-.31,1.18+.04*s,-.21,-.79,.26,.81,-.56,.31,8),
                    (15,.166,-.25,1.022,-.36,-.68,-.54,.6,-.91,.1,11))
    if role=='Death':
        return curve(f,[(0,*c),(11,.18,-.26,1.061,-.22,-.74,-.45,.78,-.7,.36,9),
                        (22,.378,-.176,1.122,.49,-.56,-.59,.67,-.79,.05,4),
                        (29,.471,-.119,1.209+.09*s,.73,-.46,-.32,.1,-1,.3,1),
                        (37,.509,-.029,1.132+.09*s,.78,-.16,-.51,.24,-1,.27,5),
                        (44,.524,.080,1.095+.081*s,.78,-.09,-.6,.19,-1,.18,9),
                        (56,.535,.112,1.085+.08*s,.79,-.09,-.63,.18,-1,.16,10)])
    isrun=role=='Running'
    j=64 if s==1 else 58
    a=-(w[j,1,3]-w[1,1,3])
    return [.311-.032*ease(a,.077,.247) if not isrun else .282-.06*ease(a,-.08,.242),
            -.064-.65*a if not isrun else -.165-.73*a,
            .888+.12*abs(a) if not isrun else 1.022+.50*a,
            .10,-.44-1.6*a if not isrun else -.9,-.85 if not isrun else -.34+1.6*a,
            .78,-.55,.14,9 if not isrun else 17]

def solve_arm(role,f,t,s,side,w,R,metrics):
    arm,fore,hand='Upper'+side,'Fore'+side,'Hand'+side
    x,y,z,dx,dy,dz,nx,ny,nz,curl=gesture(role,f,t,s,w)
    if role in ('Walking','Running'):
        pole=np.array([.35*s,.97,-.24])
    else:
        pole=np.array([1.04*s,.60,-.81])
        if role!='Standing':
            u=min(f,clips[role][1]-f) if role!='Death' else f
            if role=='Fidget': u*=.57
            spread=ease(u,0,3)*ease(u,9,3)
            x+=.047*spread
            if s==1: y-=.036*spread+(.026 if role=="Attack" else .014)*ease(u,0,1.8)*ease(u,6,2)
        if s==1: pole[0]+=.16*ease(x,.145,.07)*ease(z,1.06,.96)
    clav='Clavicle'+side
    protract=0 if role in ('Walking','Running') else 18*ease(x,.34,.15)
    shift=rz(-s*protract)
    shoulder=H[clav]+shift@(H[arm]-H[clav])
    vec=np.array([x*s,y,z])-shoulder
    A,F=two_bone(arm,fore,vec,pole)
    axis=unit(B[fore]-H[fore])
    h,n=frames[side].T[:2]
    base=swing(axis,F@axis)
    d=unit(np.array([s*dx,dy,dz]))
    angle=degrees(np.arccos(np.clip(d@(F@axis),-1,1)))
    d=blend(I,swing(F@axis,d),min(1,54/max(angle,.001)))@F@axis
    tip=swing(base@h,d)@base
    normal=basis(d,np.array([nx*s,ny,nz]))[:,1]
    roll=degrees(atan2(np.cross(tip@n,normal)@d,(tip@n)@normal))
    roll=np.clip(roll,-84,84)
    body=R['Chest']
    R['Clavicle'+side]=body@shift
    R[arm]=body@A
    R['Counter'+side]=body@blend(I,A,.72)
    R[fore]=body@base
    R['Twist'+side]=body@rot(F@axis,.60*roll)@base
    R[hand]=body@rot(d,roll)@tip
    metrics.extend([angle,roll])
    # Close the clasp into the moving chest frame. Release as the arms part.
    contact=0 if role in ('Walking','Running') else 1 if role=='Standing' else ease(u,4,0)
    for j,digit in enumerate(digits):
        prev=hand
        for k,mult in enumerate((.58,1,.48),1):
            name=digit+side+str(k)
            bendaxis=unit(np.cross(B[name]-H[name],-n))
            bend=curl*mult*(.36 if j==0 else .7+.13*j)
            if s==1: bend+=contact*[-8.09,10.38,8.68,3.35,-2.18][j]*mult
            R[name]=R[prev]@rot(bendaxis,bend)
            if k==1 and j==0 and s==1: R[name]=R[name]@rot(n,12*contact)
            if k==1 and j>0:
                together=.72*ease(curl,-2,5)+.55*contact
                R[name]=R[name]@rot(n,s*together*[0,9,2,-5,-13][j])
            prev=name

def pose(role,f):
    clip,end=clips[role]
    t=f/end
    sec=min(f/30,float(source.clip_times(clip)[-1])) if clip else 0
    if role=='Running': sec=t*run_seconds
    weight=1
    if role=='Hit':
        sec=min(.48,sec)
        weight=ease(t,0,.2)*ease(t,1,.46)*.74
    if role=='Fidget': weight=ease(t,0,.17)*ease(t,1,.77)*.65
    if role=='Death': weight=ease(t,0,.2)*ease(t,.51,.28)*.55
    w=sample(clip,sec) if clip else stand
    if role in loop and f==end: w=sample(clip,0)
    # Copy rotations in the world frame, then level the source's neutral posture.
    raw={k:w[i,:3,:3]@axes[k].T for k,i in src.items()}
    error=max(np.abs(raw[k]@axes[k]-w[i,:3,:3]).max() for k,i in src.items())
    assert error<1e-6
    R={k:blend(I,raw[k]@axes[k]@stand[i,:3,:3].T,weight) for k,i in src.items()}
    gait=role in ('Walking','Running')
    run=role=='Running'
    fall=role=='Death'
    down=ease(f,14,36) if fall else 0
    base=I
    if fall:
        pitch,lean,bend=curve(f,[(0,0,0,0),(11,0,0,0),(19,-14,6,25),(25,-39,8,66),
                                 (32,-80,6,29),(36,-91,3,14),(40,-88,2,10),(47,-90,1,7),(56,-90,0,5)])
        pitch*=ease(f,10,19)
        bend*=ease(f,10,19)
        base=rz(10*down)@rx(pitch)
        R['Pelvis']=base
        for i,k in enumerate(['Spine','Ribs','Chest','Neck','Head']):
            R[k]=base@ry(lean)@rx((-3.7 if i>2 else -1.65)*down)@rz((17 if i>2 else 0)*down)@R[k]
    if role=='Attack':
        yaw,pitch=curve(f,[(0,0,0),(7,-14,2),(15,15,7),(21,19,5),(27,5,1),(34,0,0)])
        for k,m in zip(['Spine','Ribs','Chest','Neck','Head'],[.28,.6,1,.74,.31]):
            R[k]=rz(m*yaw)@rx(m*pitch)
    if gait:
        for i,k in enumerate(['Pelvis','Spine','Ribs','Chest','Neck','Head']):
            R[k]=rx((6 if run else -2)*(i>0))@blend(I,R[k],.52 if i>0 else .42)
    else:
        R['Pelvis']=base
    metrics=[]
    for side,s in sides:
        thigh,calf,foot='Thigh'+side,'Calf'+side,'Foot'+side
        if gait:
            j=71 if s==1 else 68
            ankle=w[j,:3,3]-w[1,:3,3]
            target=np.array([s*(.124+.36*(s*ankle[0]-.1)),ankle[1]*(1.11 if run else .86),
                             ankle[2]+(.012 if run else .018)])
            # Pin the passing foot to a straight moving track. Keep heel recovery
            # from the source and ease through the two rolling contacts.
            phase=(t+(.5 if (s==1)!=run else 0))%1
            if run:
                target[1]=.10*target[1]+.90*run_track(phase)
            else:
                arc=curve(phase,[(0,-.224),(.1,-.126),(.25,.055),(.4,.236),(.52,.301),
                                  (.65,.192),(.79,-.116),(.91,-.251),(1,-.224)])[0]
                target[1]=.22*target[1]+.78*arc
            target[2]+=(.073 if run else .034)*sin(pi*ramp(phase,.50,.97))**2
            rel=target-R['Pelvis']@(H[thigh]-H['Pelvis'])
            R[thigh],R[calf]=two_bone(thigh,calf,rel,np.array([.04*s,-1,0]))
            direction=w[j+1,:3,3]-w[j,:3,3]
            pitch=degrees(atan2(-direction[2],-direction[1]))-35
            R[foot]=rx(np.clip(pitch*.56,-12,38))
        elif fall:
            R[thigh]=base@rx(-.46*bend+4*down)@ry(-s*2*down)
            R[calf]=base@rx(.42*bend+3.8*down)
            R[foot]=base@rx(25*down)@rz(17*s*down)
        else:
            R[thigh]=R[calf]=R[foot]=I
        solve_arm(role,f,t,s,side,w,R,metrics)

    X={'Pelvis':H['Pelvis'].copy()}
    if gait:
        X['Pelvis'][0]=w[1,0,3]
    elif fall:
        X['Pelvis'][1]=.63*down
    def attach(k):
        p=parent[k]
        return X[p]+R[p]@(H[k]-H[p])
    for k in keys[1:]:
        if not k.startswith(('Skirt','Plait')): X[k]=attach(k)
    # Keep the plait out behind the collar as the neck turns.
    for j in range(1,5):
        k=f'Plait{j}'
        amount=(1.8 if gait else .68)*j
        if role=='Standing' or role not in loop: amount*=sin(pi*t)**2
        R[k]=R['Chest']@ry(amount*sin(2*pi*t-.53*j))@rx((5 if j<3 else 0)+(6 if gait else 0))
        if fall: R[k]=blend(R[k],R['Head'],.22*down)
        X[k]=attach(k)
        if gait and j==1: X[k]+=R['Chest']@np.array([0,.012,0])
    for j in range(8):
        a=j*pi/4
        for k in range(1,4):
            name=f'Skirt{j}.{k}'
            v=H[name]-H['Pelvis']
            dx=dy=dz=0
            if gait:
                q=(.18,.61,1)[k-1]
                ankle=[X['Foot'+side]-H['Foot'+side] for side,s in sides]
                dy=q*((.11*sum(p[1] for p in ankle)+.12*sin(a)*(ankle[0][1]-ankle[1][1]))
                      -cos(a)*(.64*max(-p[1] if cos(a)>0 else p[1] for p in ankle)+(.048 if run else .019)))
                dz=q*((.071 if run else .06)+.022*sin(4*pi*t-.42*j))
                dx=q*.015*sin(2*pi*t-.3*k)
            elif fall:
                dy=-.025*sin(radians(bend))
                if v[1]<0:
                    dy-=v[1]*(.10,.33,.60)[k-1]*ease(f,23,36)
                if v[1]>0:
                    dy-=v[1]*(.46,.434,.675)[k-1]*down
                    # Draw the trailing pleats up while she drops onto her heels.
                    dz=.091*(k/3)**2*min(1,v[1]/.18)*sin(pi*ramp(f,18,34))**2
            else:
                dx=.006*k/3*sin(2*pi*t)*sin(pi*t)**2
            R[name]=base
            X[name]=X['Pelvis']+base@(v+[dx,dy,dz])
        for stem,sway,bias in [('Under',0,.90),('Wing',.28,-.54),('Edge',0,0),('3',-.28,-.54)]:
            control=f'Skirt{j}.{stem}'
            if control not in H: continue
            R[control]=base
            if stem!='3': X[control]=attach(control)
            if fall:
                t=ease(f,26,38)
                X[control]+=base@np.array([t*sway,t*(bias-dy),-1.10*ease(f,20,33) if stem=='Edge' else 0])
    posed=skin(R,X)
    floor=posed[:,2].min()
    for k in keys: X[k][2]-=floor
    return np.array([R[k] for k in keys]),np.array([X[k] for k in keys]),np.array(metrics),error

def polish(role,r,x):
    # Smooth the world swing before reconstructing joint positions. Preserve planted feet.
    cyclic=role in loop
    sigma={'Standing':0,'Walking':.88,'Running':.82,'Fidget':1.32,'Death':1.32,'Hit':1.1,'Attack':1.18}[role]
    if not sigma: return
    sl=slice(None,-1 if cyclic else None)
    def smooth(a):
        return gaussian_filter1d(a[sl],sigma,axis=0,mode='wrap' if cyclic else 'nearest')
    rr=smooth(r)
    u,_,v=np.linalg.svd(rr)
    rr=u@v
    xx=smooth(x)
    for i,k in enumerate(keys):
        if k.startswith(('Thigh','Calf')) and cyclic:
            rr[:,i]=r[sl,i]
        if parent[k] and not k.startswith('Skirt') and k!='Plait1':
            p=keys.index(parent[k])
            xx[:,i]=xx[:,p]+rr[:,p]@(H[k]-H[parent[k]])
    if cyclic:
        r[sl],x[sl]=rr,xx
    else:
        r[1:-1],x[1:-1]=rr[1:-1],xx[1:-1]
    for j in range(len(r)):
        x[j,:,2]-=skin(dict(zip(keys,r[j])),dict(zip(keys,x[j])))[:,2].min()
    if cyclic: r[-1],x[-1]=r[0],x[0]

if __name__=='__main__':
    data=dict(names=keys,parent=[keys.index(parent[k]) if parent[k] else -1 for k in keys],
              h=list(H.values()),b=list(B.values()),weights=W)
    for role,(_,frames_count) in clips.items():
        if role=='Dead':
            for key in ('R','X','M'): data[role+key]=np.repeat(data['Death'+key][-1:],2,0)
            continue
        r,x,m,err=map(np.array,zip(*(pose(role,f) for f in range(frames_count+1))))
        polish(role,r,x)
        print(role,np.round(m.min(0)),np.round(m.max(0)),np.round(abs(np.diff(m,axis=0)).max(0),1),flush=True)
        data[role+'R'],data[role+'X'],data[role+'M']=r,x,m
        data[role+'err']=err.max()
    np.savez(work/'motion.npz',**data)
