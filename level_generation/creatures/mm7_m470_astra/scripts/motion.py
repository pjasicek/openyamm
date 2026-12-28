"""Fit world-space limb paths and solve contact on the new body. Times are frame numbers at 30 Hz."""
from shape import *
from audition import take
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from numpy.linalg import norm
import json

clips={'Standing':('W0',90),'Walking':('G1',30),'Running':('G2',22),'Sprint':('O3',18),
       'Attack':('W3',43),'Hit':('L5',15),'Fidget':('L7',77),'Death':('G6',42)}
gaits={'Walking':(1550,.58,.50,792,13),'Running':(2210,.32,.15,790,22),'Sprint':(3919,.19,.23,782,28)}
I=np.eye(3)
def rot(axis,deg):
    return Rotation.from_rotvec(axis*np.radians(deg)).as_matrix()
def swing(a,b):
    v=np.cross(unit(a),unit(b))
    return Rotation.from_rotvec(unit(v)*np.arctan2(norm(v),unit(a)@unit(b))).as_matrix()
def mix(a,b,t):
    return a+(b-a)*t
def curve(f,*keys):
    return PchipInterpolator(*zip(*keys))(np.clip(f,keys[0][0],keys[-1][0]))
def ramp(a,b,t):
    q=np.clip((t-a)/(b-a),0,1)
    return q*q*(3-2*q)

def toe_support(side):
    """height of the ankle over the floor for a foot frame and its own toe frame"""
    m=np.isin(labels,[side+k for k in ('Foot','Heel','Toes','Toenails','HeelHem')]); o=joints['B_'+side+'_Foot']; toe=joints['B_'+side+'_Toe0']; w=skin[m][:,names.index('B_'+side+'_Toe0')]; q=verts[m]
    return lambda r,rt: -np.min((1-w)*((q-o)@r[1])+w*((q-toe)@rt[1]+(toe-o)@r[1]))
toes={s:toe_support(side) for side,s in SIDES}
HEEL,BALL=A([0,-82,-34.]),A([0,-57,94.])
def stance(s,u,stride,c):
    """walking: heel down, flat, then the heel comes up while the toes stay"""
    q=u/c; yaw=rot(Y,9*s); base=A([s*109,82,stride*(c*.5-u)]); a=-13*(1-ramp(0,.17,q)); 
    if a<0: r=yaw@rot(X,a); return base+yaw@HEEL-r@HEEL,r,r
    a=43*np.clip((q-.42)/.58,0,1)**1.45; r=yaw@rot(X,a); return base+yaw@BALL-r@BALL,r,yaw
def walkfoot(s,t):
    stride,c,phase,_,_=gaits['Walking']; u=(t-phase-(.5 if s<0 else 0))%1
    if u<c: return stance(s,u,stride,c)
    v=(u-c)/(1-c); p0,_,_=stance(s,c-1e-9,stride,c); p1,_,_=stance(s,0,stride,c); h=1e-3; m0=(p0-stance(s,c-h,stride,c)[0])/h*(1-c); m1=(stance(s,h,stride,c)[0]-p1)/h*(1-c)
    a=curve(v,(0,43),(.16,54),(.42,36),(.68,4),(.88,-13),(1,-13)); r=rot(Y,9*s)@rot(X,a); rt=r@rot(X,-43*(1-ramp(-.05,.62,v))/(1-ramp(-.05,.62,0)))
    z=(2*v**3-3*v*v+1)*p0[2]+(v**3-2*v*v+v)*m0[2]+(-2*v**3+3*v*v)*p1[2]+(v**3-v*v)*m1[2]
    clear=curve(v,(0,0),(.12,10),(.30,48),(.50,72),(.72,64),(.90,20),(1,0)); return A([s*(109-9*sin(pi*v)),toes[s](r,rt)+clear,z]),r,rt
def gaitfoot(role,s,t,p):
    if role=='Walking': return walkfoot(s,t)[:2]
    stride,contact,phase,_,_=gaits[role]
    a=('L' if s>0 else 'R')+'_Foot'
    u=(t-phase-(.5 if s<0 else 0))%1
    x=s*dict(Walking=109,Running=90,Sprint=94)[role]
    r=rot(Y,9*s)
    if u<contact:
        return A([x,82,stride*(contact*.5-u)]),r
    v=(u-contact)/(1-contact)
    run=role!='Walking'
    # Match the speed at both ends of stance. The donor determines the heel kick and return.
    reach=stride*contact*.5
    z=mix(-reach,reach,v*v*(3-2*v))-stride*(1-contact)*v*(1-v)*(1-2*v)*np.exp(-7*v*(1-v))
    path=p[a]-p['Pelvis']
    bend=path[:,1]-path[:,1].min()
    lift=np.interp(t,np.linspace(0,1,len(bend)),bend)/max(1,bend.max())
    wave=curve(v,(0,0),(.24,1),(.48,.82),(.8,.29),(1,0))
    h=wave*(90 if not run else 230 if role=='Running' else 335)*(.64+.55*lift)
    angle=curve(v,(0,0),(.25,1),(.47,.67),(.84,-.12),(1,0))*(66 if run else 29)
    r=r@rot(X,angle)
    if role=='Sprint':
        h+=28*(np.exp(-115*(v-.034)**2)+np.exp(-115*(v-.969)**2))
    h=max(h,ground[s](r)-82+(float(curve(v,(0,0),(.10,26),(.3,60),(.8,45),(.93,20),(1,0))) if role=='Running' else 0), 10*wave)
    return A([x,82+h,z]),r

def support(side):
    foot=verts[np.isin(labels,[side+k for k in ('Foot','Heel','Toes','Toenails')])]-joints['B_'+side+'_Foot']
    return lambda r: -np.min(foot@r[1])
ground={s:support(side) for side,s in SIDES}

def ik(hip,foot,side,rf,align_knee=0):
    a='B_'+side+'_'
    u=joints[a+'Calf']-joints[a+'Thigh']
    v=joints[a+'Foot']-joints[a+'Calf']
    d=foot-hip
    l=norm(d)
    m=(l*l+u@u-v@v)/(2*l)
    front=rf@Z
    if align_knee:
        # Keep the projected knee heading above the foot during the deep lunge.
        front[1]-=align_knee*(front@d)/d[1]
    knee=hip+unit(d)*m+sqrt(max(0,u@u-m*m))*unit(front-unit(d)*(unit(d)@front))
    return swing(rf@u,knee-hip)@rf,swing(rf@v,foot-knee)@rf

def ankle(role,f,t,p,side,s):
    if role in gaits: return gaitfoot(role,s,t,p)
    pos=A([176*s,82.,0])
    r=rot(Y,s*21)
    if role=='Hit' and s==1:        # the blow throws him one short step back on his left foot
        v=curve(f,(0,0),(1.5,0),(3.5,1),(6,0),(9,0),(11.3,.75),(14,0)); z=curve(f,(0,0),(1.5,0),(6,-205),(9,-205),(14,0)); r=rot(Y,21)@rot(X,20*v)
        pos=A([176+10*v,0,z]); pos[1]=82+toes[1](r,r)-toes[1](rot(Y,21),rot(Y,21))+62*v
    if role=='Attack' and s==1:
        v=curve(f,(0,0),(6,.5),(11,1),(14,.86),(18,0),(29,0),(34,.29),(39,0))
        z=curve(f,(0,0),(7,-42),(11,-35),(15,306),(18,611),(29,611),(39,0))
        r=rot(Y,21-14*ramp(7,17,f)*(1-ramp(30,39,f)))@rot(X,42*v)
        pos=A([176-44*v,82+v*310,z])
    return pos,r

def arms(role,p,i,f,s,b):
    side='L' if s>0 else 'R'
    k=side+'_'
    u=unit(p[k+'Forearm'][i]-p[k+'UpperArm'][i])
    v=unit(p[k+'Hand'][i]-p[k+'Forearm'][i])
    neutral=unit([s*.66,-.49,-.57]),unit([s*.10,-.93,.36])
    if role=='Standing':
        u=neutral[0]+.55*(u-unit(p[k+'Forearm'][0]-p[k+'UpperArm'][0]))
        v=neutral[1]+.55*(v-unit(p[k+'Hand'][0]-p[k+'Forearm'][0]))
        q=2*pi*f/90; breath=.5*(1-cos(q)); late=.5*(1-cos(q-.7))-.5*(1-cos(.7))      # Claude round: the arms hung dead still for three seconds; they rise with the breath and the forearms follow later
        u=u+A([s*.055*breath,.02*breath,.035*sin(q)*s]); v=v+A([s*.05*late,.03*late,.075*late+.03*sin(q)*s])
    elif role=='Attack':
        # The Wight swings very close to its temple. Sweep wider at the top and aim the forearm in.
        h=f if s<0 else f-5
        if s>0:
            h+=curve(h,(-5,0),(10,0),(15,-.67),(16,-.51),(18,.062),(19,0),(26,0))
        else:
            h+=curve(h,(12,0),(16,-.13),(17,-.12),(18,0))
        lead=h+.57*ramp(12,16,h)*(1-ramp(17,19,h))
        drive=curve(lead,(0,0),(8,.18),(13,.55),(16,.61),(19,1),(24,.73),(30,.25),(36,0))
        high=curve(lead,(0,0),(7,.22),(12,.85),(14,1),(16,.93),(17,.80),(19,.40),(24,-.80),(28,-1),(37,0))
        reverse=curve(lead,(0,0),(10,.62),(13,1),(15,.89),(17,.14),(18,0),(20,0),(28,.71),(36,0))
        q=curve(lead,(0,.63),(10,1.05),(14,1.05),(17,.70),(19,.17),(22,.40),(28,.83),(36,.64))
        r=curve(h,(0,.18),(10,.34),(14,.29),(17,.07),(18,-.305),(19,-.39),(21,-.50),(24,.26),(33,.26))
        du=A([s*q,high*.72-.12,drive**3-.57*reverse])
        reach=curve(h,(0,0),(8,.18),(13,.55),(16,.64),(17,.81),(18,.96),(19,1),(24,.73),(30,.25),(36,0))
        rake=curve(h,(0,0),(7,.22),(12,.85),(14,1),(16,.93),(17,.9),(18,.60),(19,.48),(24,-.80),(28,-1),(37,0))
        dv=A([s*r,rake*.96-.06,reach+.11-.43*reverse])
        u=mix(u,unit(du),.88)
        v=mix(v,unit(dv),.91)
        b*=ramp(0,7,h)*(1-ramp(28,37,h))
    elif role in gaits:
        u[0]=s*max(.48,s*u[0]*.87)
        v[0]=s*max(.17,s*v[0]*.74)
        if role=='Walking': v[2]+=.19
    elif role=='Death':
        q=ramp(5,17,f)
        u[0]=s*max(.49,u[0]*s)
        u=mix(u,unit([s,-.023 if s>0 else .024,1.65 if s>0 else .07]),q)
        v=mix(v,unit([s,.047 if s>0 else .119,2.25 if s>0 else -.82]),q)
    elif role=='Fidget':
        h=f+3*s
        reach=ramp(3,20,h)*(1-ramp(48,73,h))
        u=mix(neutral[0],unit([s*.48,-.80,.45]),reach)
        v=mix(neutral[1],unit([-s*.51,.77+.15*sin(.29*h),.83+.07*sin(.51*h)]),reach)
    else:
        u[0]=s*max(.54,u[0]*s)
        v[0]=s*max(-.19,v[0]*s)
    return tuple(unit(mix(x,y,b)) for x,y in zip(neutral,(u,v)))

def transport(initial,dirs):
    r=[swing(initial,dirs[0])]
    for a,b in zip(dirs,dirs[1:]):
        r.append(swing(a,b)@r[-1])
    residual=Rotation.from_matrix(r[0]@r[-1].T).as_rotvec()@dirs[0]
    return [rot(axis,np.degrees(residual)*i/(len(dirs)-1))@m for i,(axis,m) in enumerate(zip(dirs,r))]

def hair_off_back(R,pos,rate,loop):
    """The hair lies on the back, never in it: where a frame would put a lock under the skin, that side of the hair is lifted off by the measured depth (eased over the neighbouring frames)."""
    import importlib.util
    from scipy.ndimage import maximum_filter1d
    spec=importlib.util.spec_from_file_location('raster',W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
    L=A(labels); T=A(tri); skinfaces=T[np.isin(L[T],['Chest','Suit']).all(1)]; use,inv=np.unique(skinfaces,return_inverse=True); f=inv.reshape(-1,3)
    ix=np.flatnonzero((L=='Mane')&(verts[:,1]<1500)); d0,_=fast.nearest(verts[ix]*.001,verts[use]*.001,f,.06); ix=ix[d0>0]; both=np.r_[use,ix]; w=skin[both]; q=verts[both]-0.
    chest=names.index('B_Spine2')
    for turn in range(4):
        need=np.zeros((len(R),2))
        for i in range(len(R)):
            x=np.einsum('vj,vji->vi',w,np.einsum('jab,vjb->vja',R[i],q[:,None]-rest[None])+pos[i])*.001; d,_=fast.nearest(x[len(use):],x,f,.06)
            for n_,(side,s) in enumerate(SIDES): m=verts[ix,0]*s>-8; need[i,n_]=max(0,(-d[m]).max()*1000+6)
        if turn==0: print('  hair in the back, mm',need.max(0).round(1),'at',need.argmax(0)/rate)
        if need.max()<6.6: break
        if loop: lift=gaussian_filter1d(maximum_filter1d(need[:-1],2*rate+1,axis=0,mode='wrap'),1.2*rate,axis=0,mode='wrap')*1.1; lift=np.r_[lift,lift[:1]]
        else: ease=np.minimum(1,np.minimum(np.arange(len(R)),np.arange(len(R))[::-1])/(3*rate)); lift=gaussian_filter1d(maximum_filter1d(need,2*rate+1,axis=0,mode='nearest'),1.2*rate,axis=0,mode='nearest')*1.1*ease[:,None]
        lift=.4*lift+.6*lift.max(1,keepdims=True)        # both halves together, or the mane splits down the middle
        for n_,(side,s) in enumerate(SIDES):
            for j in range(3): pos[:,names.index(f'Hair{s}_{j}')]-=R[:,chest,:,2]*(lift[:,n_]*[1.15,1.05,1.][j])[:,None]

def lay_down(R,root,fr):
    """Third review: the corpse lay on its head alone. From the landing on every part finds the floor with its own bones: trunk tilt, neck, each leg, each arm, each hand; nothing is lifted for one claw.
    The heights each part has by itself fade into its height at rest; the chest and the pelvis rebound a little first."""
    hs=[k for k,n_ in enumerate(names) if n_.startswith('Hair')]; stiff=skin.copy(); stiff[:,names.index(H)]+=stiff[:,hs].sum(1); stiff[:,hs]=0        # for the landing of the head its hair counts as part of it
    top=A(names)[stiff.argmax(1)]; own=lambda *q: np.flatnonzero(np.any([(top==k) if k.startswith('B_') and 'Finger' not in k else np.char.startswith(top,k) for k in q],axis=0)); child=lambda k: [n for n in range(len(names)) if k in up(n)]
    def up(n):
        o=[n]
        while parent[o[-1]]>=0: o.append(parent[o[-1]])
        return o
    def fk(R,root):
        p=np.empty((len(names),3)); p[0]=root
        for j,k in enumerate(parent):
            if k>=0: p[j]=p[k]+R[k]@(rest[j]-rest[k])
        return p
    def low(ix,R,p): w=stiff[ix]; return float(np.min(np.einsum('vj,vj->v',w,np.einsum('ja,vja->vj',R[:,1],verts[ix][:,None]-rest[None])+p[None,:,1])))
    G=dict(back=own('B_Spine2','B_Spine1','B_L_Clavicle','B_R_Clavicle'),pelvis=own('B_Pelvis'),head=np.array([k for k in own('B_Head','EarRest') if verts[k,1]>1560])); sub={k:child(names.index(k)) for k in ('B_Neck',*['B_'+s_+'_'+q for s_ in 'RL' for q in ('Thigh','UpperArm','Forearm','Hand')])}
    for s_ in 'RL': G['heel'+s_]=own('B_'+s_+'_Foot','B_'+s_+'_Toe0'); G['cuff'+s_]=own('B_'+s_+'_UpperArm','B_'+s_+'_Forearm'); G['hand'+s_]=own('B_'+s_+'_Hand','B_'+s_+'_Finger')
    def turn(i,bones,axis,a): q=R[i].copy(); q[bones]=rot(axis,a)@q[bones]; return q
    def solve(i,bones,axis,part,goal,a0,a1):
        """angle about axis at which the lowest point of a part is at goal (the height falls from a0 to a1)"""
        h=lambda a: low(G[part],(q:=turn(i,bones,axis,a)),fk(q,root[i]))-goal
        if h(a1)>0: return a1
        if h(a0)<0: return a0
        for _ in range(13): m=.5*(a0+a1); a0,a1=(m,a1) if h(m)>0 else (a0,m)
        return .5*(a0+a1)
    ALL=list(range(len(names))); log=[]
    for i,f in enumerate(fr):
        e=float(ramp(12,17,f))
        if e<=0: root[i,1]-=low(np.arange(len(verts)),R[i],fk(R[i],root[i])); continue
        rebound=11*float(ramp(17,19,f)*(1-ramp(19,22,f)))

        p=fk(R[i],root[i]); gap=low(G['pelvis'],R[i],p)-low(G['back'],R[i],p); lean=lambda x: (lambda q:(lambda p: low(G['pelvis'],q,p)-low(G['back'],q,p))(fk(q,root[i])))(turn(i,ALL,X,x)); a0,a1=-14.,14.
        want=mix(gap,-.6*rebound,e); sign=1 if lean(1.)>lean(-1.) else -1
        for _ in range(14): m=.5*(a0+a1); a0,a1=(a0,m) if (lean(m)-want)*sign>0 else (m,a1)
        R[i]=turn(i,ALL,X,.5*(a0+a1)); p=fk(R[i],root[i]); trunk=min(low(G['pelvis'],R[i],p),low(G['back'],R[i],p)); whole=low(np.arange(len(verts)),R[i],p); root[i,1]-=mix(whole,trunk-1.5-.4*rebound,e)
        rec=[round(.5*(a0+a1),1)]
        def part(bone,axis,g_,goal,late,a0,a1):
            p=fk(R[i],root[i]); now=low(G[g_],R[i],p); t_=mix(max(now,goal),goal,float(ramp(*late,f)))
            if e<1: t_=max(.3,mix(now,t_,e))
            if abs(t_-now)<.05: return
            x=solve(i,sub[bone],axis,g_,t_,a0,a1); R[i]=turn(i,sub[bone],axis,x); rec.append((g_,round(x,1)))
        part('B_Neck',X,'head',2.5+.9*rebound,(15,19.5),14.,-34.)
        for s_,k in SIDES:
            part('B_'+s_+'_Thigh',X,'heel'+s_,2.5,(18,24) if k<0 else (16,20),-24.,24.)
            if k>0: R[i]=turn(i,sub['B_L_UpperArm'],Y,LEG_CLEAR*float(ramp(17,22,f)*(1-ramp(27,36,f))))        # the left hand goes past the outside of the thigh, not through it
            for bone,g_,goal,late in (('UpperArm','cuff',1.5,(17,23)),('Hand','hand',1.,(19,26))):
                b_='B_'+s_+'_'+bone; d=R[i,names.index(b_)]@unit((rest[names.index('B_'+s_+'_'+('Forearm' if bone=='UpperArm' else 'Finger2'))]-rest[names.index(b_)])); axis=unit(np.cross(d,Y)); part(b_,axis,g_+s_,goal,late,55.,-55.)
        log.append((int(f),rec))
    print('  corpse on the floor',*[l_ for l_ in log if l_[0] in (14,16,17,18,19,20,21,22,24,42)],sep='\n   ')
def hair_drape(R,pos,fr,end):
    """Third review: in Fidget and Attack the locks were pushed off the back as they lay and folded twice, like a board. Here each side is a chain of three sections that hangs from the nape.
    Per frame the pitch of the sections is found so that the hair clears the back, its ends come to lie along the back, and the bend from the head to the back is shared by all sections."""
    import importlib.util
    from scipy.optimize import least_squares
    spec=importlib.util.spec_from_file_location('raster',W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
    L=A(labels); T=A(tri); skinfaces=T[np.isin(L[T],['Chest','Suit']).all(1)]; use,inv=np.unique(skinfaces,return_inverse=True); f=inv.reshape(-1,3)
    ix=np.flatnonzero((L=='Mane')&(verts[:,1]<1500)); d0,_=fast.nearest(verts[ix]*.001,verts[use]*.001,f,.06); ix=ix[d0>0]; c,h=names.index('B_Spine2'),names.index(H); tip=verts[ix,1]<1330; rv=Rotation.from_rotvec
    K={s:[names.index(f'Hair{s}_{j}') for j in range(3)] for _,s in SIDES}; ease=ramp(0,6,fr)*(1-ramp(end*.80,end,fr)); found=np.zeros((len(fr),7)); left=[]; own=[k for q in K.values() for k in q]
    def chain(i,a):
        out={}; yr=Rotation.from_matrix(R[i,c].T@R[i,h]).as_rotvec()*[0,1,1]
        mid=[(rest[K[1][j]]+rest[K[-1][j]])/2 for j in range(3)]; at=pos[i,h]+R[i,h]@(mid[0]-joints[H])+R[i,c]@A([0,a[4],-a[3]])
        for j in range(3):        # both sides turn about one middle line: each about its own joint sheared the hair when the head turned, and its inner wall came through the outer one
            sheet=R[i,c]@rv(yr*DRAPE[j]).as_matrix()@rot(X,a[j])
            if j: at=at+last@(mid[j]-mid[j-1])
            last=sheet
            for s,ks in K.items(): out[ks[j]]=sheet@rot(X,s*a[6]),at+sheet@(rest[ks[j]]-mid[j])+R[i,c]@A([0,0,-s*a[5]])
        return out
    base=lambda w,q,i,skip: np.einsum('vj,vja->va',w[:,skip],np.einsum('jab,vjb->vja',R[i][skip],q[:,None]-rest[skip][None])+pos[i][skip]); free=[k for k in range(len(names)) if k not in own]; wh,qh=skin[ix],verts[ix]; share=wh[:,own].sum(1)
    for i in range(len(fr)):
        if ease[i]<=0: continue
        body=(base(skin[use],verts[use],i,list(range(len(names)))))*.001; part=base(wh,qh,i,free); head=np.degrees(Rotation.from_matrix(R[i,c].T@R[i,h]).as_rotvec()[0])
        def miss(a):
            x=part.copy()
            for k,(r,at) in chain(i,a).items(): m=wh[:,k]>0; x[m]+=wh[m,k:k+1]*((qh[m]-rest[k])@r.T+at)
            d,_=fast.nearest(x*.001,body,f,.06); d=d*1000; return np.r_[np.minimum(0,d-4)*1.6*share,np.maximum(0,d[tip].min()-8)*.10,(a[0]-a[1])*.14,(a[1]-a[2])*.14,a[:3]*.10,a[3]*.05,a[4]*1.,a[5]*.20,a[6]*.40,(a-prev)*.06]
        prev=found[i-1] if i and ease[i-1]>0 else A([8.,4,0,0,0,0,0]); q=min((least_squares(lambda y: miss((y-50)*4),a_/4+50,diff_step=.004,max_nfev=30) for a_ in (prev,prev+[18,12,6,25,0,0,0],A([8.,4,0,0,0,0,0]))),key=lambda q: q.cost); found[i]=(q.x-50)*4; left.append((np.minimum(0,miss(found[i])[:len(ix)])/1.6).min())
    k=np.flatnonzero(ease>0); found[:k[0]],found[k[-1]+1:]=found[k[0]],found[k[-1]]; found=gaussian_filter1d(found,1.3,axis=0,mode='nearest'); print('  pitch of the locks, out, up',found[::4].round().astype(int).tolist(),'still in the back, mm',np.round(left,1).tolist())
    for i,e in enumerate(ease):
        if e>0:
            for k,(r,at) in chain(i,found[i]).items(): R[i,k]=rv(Rotation.from_matrix(r@R[i,k].T).as_rotvec()*e).as_matrix()@R[i,k]; pos[i,k]=mix(pos[i,k],at,e)

CLAW=os.environ.get('CLAW','lich')      # recipe of claws.py (work/claude/claws.json); '' = Astra's drawn swing
LEG_CLEAR=5.        # degrees
DRAPE=[float(q) for q in os.environ.get('DRAPE','.70,.40,.15').split(',')]      # how far the three sections of a lock follow the sideways turn of the head
HOOK=[21.,42.,23.]      # bend of the hanging fingers at their three joints
DROP,FLAT=dict(R=.13,L=.05),1.0      # Death: slope of the lying hands, how far their fingers open
def make(role,claw=None):
    claw=CLAW if claw is None else claw; blows=None
    key,end=clips[role]
    rate=4 if role in ('Sprint','Running') else 1      # 120 keys a second, or the planted foot sinks between keys (Claude round)
    fr=np.arange(end*rate+1)/rate
    t=fr/end
    times=t
    if role=='Attack': times=curve(fr,(0,0),(11,.28),(15,.395),(19,.505),(24,.593),(31,.75),(43,1))
    if role=='Hit':
        times=curve(fr,(0,0),(2,.12),(5,.244),(8,.49),(12,.8),(15,1))
    p=take(key,times)
    if role=='Hit':
        for k,q in p.items():
            p[k]=gaussian_filter1d(q,1.,axis=0,mode='nearest')
    if role=='Attack':
        slam=take('L4',times*.93)
        if claw:
            import claws
            blows=claws.attack(claw,joints,fr)
    gait=role in gaits
    if gait or role=='Standing':
        for k,q in p.items():
            q-=t.reshape((len(q),)+(1,)*(q.ndim-1))*(q[-1]-q[0])
            p[k]=gaussian_filter1d(q,.75*rate,axis=0,mode='grid-wrap')
            p[k][-1]=p[k][0]
    root=np.zeros((len(fr),3))
    R=np.tile(I,(len(fr),len(names),1,1))
    def put(k,r): R[i,names.index('B_'+k)]=r
    arms_by_side={s:[] for side,s in SIDES}
    for i,f in enumerate(fr):
        b=ramp(0,min(6,end*.25),f)*(1-ramp(end*.78,end,f) if role!='Death' else 1)
        if gait: b=1.
        dp=p['Pelvis'][i]-p['Pelvis'][0]
        def rv(k): return Rotation.from_matrix(p[k][i]@p[k][0].T).as_rotvec()
        hp=rv('hips')*b
        ch=rv('chest')*b
        hd=rv('skull')*b
        pos=pel+dp*b*[.48,.65,.44]-Y*8
        if gait:
            stride,contact,phase,y0,bob=gaits[role]
            q=2*pi*(t[i]-phase-contact*.5)
            pos=A([18*cos(q),y0-bob*cos(2*q)+dp[1]*.04,0])
            hp=hp*.24+[.08,-.14*sin(q),0]
            ch=ch*.34+[.23 if role=='Walking' else .37,.13*sin(q),0]
            hd=hd*.12+[.03,.04*sin(q),0]
        if role=='Standing':
            phase=2*pi*t[i]
            inhale=(1-cos(phase))*.5
            pos=pel-Y*(8-4*inhale)+X*15*sin(phase)
            hp=hp*.42+Z*.012*sin(phase)
            ch=ch*.36-X*.045*inhale+Y*.02*sin(phase)
            hd=Y*np.radians(curve(f,(0,0),(17,0),(44,9),(72,-3),(90,0)))
        if role=='Attack':
            thrust=curve(f,(0,0),(8,-.25),(12,-.36),(16,.48),(20,1),(25,.94),(35,.27),(43,0))
            turn=curve(f,(0,0),(10,-.45),(11,-.43),(16,.41),(17.5,.49),(22,-.30),(32,-.06),(43,0))
            twist=curve(f,(0,0),(11,-.61),(13,-.54),(18,.63),(23,-.45),(28,-.38),(39,0))
            hp=hp*.21+[.28*thrust,turn,0]
            ch=ch*.18+[.59*thrust,twist,0]
            hd*=.2
            dip=(slam['Pelvis'][0,1]-slam['Pelvis'][i,1])*.26
            pos=A([dp[0]*b*.3+min(0,thrust)*213,915-max(0,thrust)*180-dip*b,thrust*394])
        if blows:
            e=blows['w'][i]; vec=lambda k: blows[k][i].as_rotvec()*e
            hp=vec('hips')*[1,1,1]+[.16*max(0,thrust),0,0]; ch=vec('chest')*[.9,.9,.9]+[.24*thrust,0,0]; hd=vec('head')*[.35,.05,.12]+[.03*e,.10*ch[1],0]        # he looks at his victim through both blows
        if role=='Hit':
            jolt=curve(f,(0,0),(3,.8),(5,1),(8,.75),(12,.18),(15,0)); hp=hp*[.42,.6,.5]+jolt*A([-.02,-.16,.03]); ch=ch*[.42,.7,.6]+jolt*A([-.03,-.50,.10]); hd=hd*[.35,.5,.6]+jolt*A([-.10,-.62,.30])
            pos=pel-Y*(8+46*jolt)+Z*(-78*jolt)+X*(12*jolt)
        if role=='Fidget':
            q=ramp(0,17,f)*(1-ramp(50,77,f))
            jerk=curve(f,(0,0),(19,0),(23,1),(29,.64),(35,.8),(43,.15),(51,-.47),(64,0))
            hp*=.25
            ch=ch*.24+q*A([.16,.04,-.04])
            hd=hd*.16+A([.23*q-.09*jerk,.52*jerk,.19*jerk])
            pos=pel-Y*(8+63*q)+Z*(25*q)
        if role=='Death':
            rise=curve(f,(0,915),(4,883),(7,789),(10,598),(13,315),(16,113.6),(18,113.6),(22,113.6),(42,113.6))
            pos=A([24*ramp(0,16,f),rise,-554*ramp(1,17,f)])
            hp=hp*.16*(1-ramp(5,15,f))+A([-1.57,.07,.07])*ramp(3,16,f)
            ch=ch*.14*(1-ramp(5,14,f))+A([-1.57,0,0])*ramp(0,15,f)
            hd=hd*.18*(1-ramp(4,17,f))+A([-1.71,.105,-.105])*ramp(0,17,f)
            ch=ch+X*.10*ramp(15.5,18,f)*(1-ramp(18,22.5,f)); hd=hd+X*.13*ramp(16,19,f)*(1-ramp(19,24,f))      # shoulders and head bounce once: he does not land like a plank
        rotv=Rotation.from_rotvec
        hip=rotv(hp).as_matrix()
        chest=rotv(ch).as_matrix()
        head=rotv(hd).as_matrix()
        put('Pelvis',hip)
        for k,r in [('Spine',.36),('Spine1',.72),('Spine2',1.)]:
            put(k,rotv(mix(hp,ch,r)).as_matrix())
        put('Neck',rotv(mix(ch,hd,.51)).as_matrix())
        if role=='Death':
            put('Neck',rot(X,-18.7*ramp(8,17,f))@rotv(mix(ch,hd,.51)).as_matrix())
            head=head@rot(Y,21*ramp(14,26,f))
        put('Head',head)
        R[i,names.index('EarRest')]=head@rot(Y,-33*ramp(14,26,f)) if role=='Death' else head
        R[i,names.index('HairPress')]=head
        feet={}
        for side,s in SIDES:
            clavicle=chest
            if role=='Death':
                fall=23 if s>0 else 26
                settle=26 if s>0 else 34
                clavicle=rot(Z,-s*mix(fall,settle,ramp(17,41,f))*ramp(10,16,f))@chest
            put(side+'_Clavicle',clavicle)
            if blows:
                n0=unit([s*.66,-.49,-.57]),unit([s*.10,-.93,.36]); lean=rotv([.22*thrust*blows['w'][i],0,0]).as_matrix()      # our lunge leans further than the donor: the arms go with it
                arms_by_side[s].append(tuple(unit(mix(x,lean@y[i],blows['w'][i])) for x,y in zip(n0,blows[side][:2])))
            else: arms_by_side[s].append(arms(role,p,i,f,s,b))
            start=hip@(joints['B_'+side+'_Thigh']-pel)
            foot,rf=ankle(role,f,t[i],p,side,s)
            feet[side]=foot,rf,start
            if role=='Death':
                # Heel kick starts on the right, with the other leg still supporting him.
                v=ramp(3 if s<0 else 10,16 if s<0 else 21,f)
                high=curve(f,(3,0),(9,210),(15,430),(19,320),(25,0)) if s<0 else 0
                rf=rot(X,-87*v)@rot(Y,s*(21+(34 if s>0 else 3)*v))
                foot=A([s*176+v*(24+s*37),ground[s](rf)+high, v*(148 if s>0 else 267)])
                foot[1]=mix(82,foot[1],ramp(3,5,f))
                feet[side]=foot,rf,start
            if role!='Death' or f<16:
                delta=foot-pos-start
                maxY=foot[1]+sqrt(max(0,845**2-delta[0]**2-delta[2]**2))-start[1]
                pos[1]=min(pos[1],maxY)
        root[i]=pos
        for side,s in SIDES:
            a=side+'_'
            foot,rf,start=feet[side]
            yaw=np.degrees(np.arctan2(rf[0,2],rf[2,2]))
            pole=rot(Y,yaw)
            if role=='Death':
                pole=rot(X,-88*ramp(6,15,f))@rot(Y,s*(21-7*ramp(0,8,f)+(47*ramp(10,27,f) if s>0 else 0)))
            align_knee=ramp(0,7,f)*(1-ramp(35,end,f)) if role=='Attack' else 0
            ru,rl=ik(pos+start,foot,side,pole,align_knee)
            for k,r in [('Thigh',ru),('Calf',rl),('Foot',rf),('Toe0',rf)]:
                put(a+k,r)
            if role=='Walking': put(a+'Toe0',walkfoot(s,t[i])[2])
        for side,s in SIDES:
            for j in range(3):
                q=max(0,i-rate*(2+j))
                delay=(p['chest'][q]-p['chest'][i])@Y
                lag=norm(delay)*ramp(0,5,f)*(1-ramp(end-6,end,f))
                turn=R[q,names.index('B_Head')]@head.T
                sway=(Rotation.from_matrix(turn).as_rotvec()*[.27,.26,.17])*ramp(0,5,f)*(1-ramp(end-6,end,f))
                sway[0]=min(0,sway[0])
                if role=='Attack': lag=-lag*.56-.16*ramp(20,23,f)*(1-ramp(25,29,f))        # the hair swings clear of the back as the chest turns
                if role=='Hit':
                    lag=curve(f-j*.8,(0,0),(3,-.10),(7,-.34),(11,.0),(15,0)); sway*=.18
                free=0.
                if gait or role=='Standing':        # the ends lag behind the step: away from the back and to the side, later towards the tip
                    lift,side_=dict(Walking=(25,10),Running=(34,9),Sprint=(33,8),Standing=(1.5,1.2))[role]; q_=2*pi*(t[i]-(gaits[role][2]+gaits[role][1]*.5 if gait else 0))-.55*j-.4
                    n_=2 if gait else 1; z_=0 if gait else -.55*j-.4        # Standing starts exactly in the pose the other clips begin with
                    free=(lift*(.5-.5*cos(n_*q_)-(0 if gait else .5-.5*cos(z_)))+(8 if role=='Sprint' else 0))*[0,.62,1.][j]; sway=sway*[1,1,1]+[0,0,np.radians(side_*(sin(q_)-(0 if gait else sin(z_)))*[0,.6,1.][j])]
                if role=='Death':
                    lag=-.14*ramp(9,13,f)*(1-ramp(14,19,f))
                    sway*=1-ramp(11,16,f)
                R[i,names.index(f'Hair{s}_{j}')]=rotv(sway).as_matrix()@chest@rot(X,-lag*(24-j*5)+free)

    for side,s in SIDES:
        a=side+'_'
        u,v=A(arms_by_side[s]).transpose(1,0,2)
        if role=='Hit':
            for q in (u,v):
                q[1:-1]=unit(gaussian_filter1d(q,.78,axis=0)[1:-1])
        ru=transport(joints['B_'+a+'Forearm']-joints['B_'+a+'UpperArm'],u)
        db=unit(joints['B_'+a+'Hand']-joints['B_'+a+'Forearm'])
        rl=transport(db,v)
        for i,f in enumerate(fr):
            put(a+'UpperArm',ru[i])
            h=f if s<0 else f-5
            spread=0.; roll=0.; hook=None; fan=None
            if role=='Attack':
                spread=curve(h,(0,0),(12,.85),(19,1),(24,.32),(28,-.16),(38,0))
                roll=s*63*ramp(7,18,h)*(1-ramp(21,33,h))
            elif role=='Death':
                spread=ramp(1,15,f)*.85-.24*ramp(18,37,f)
                roll=-s*51*ramp(9,24,f)
            elif role=='Fidget':
                reach=ramp(1,21,f)*(1-ramp(51,end,f))
                spread=reach*(.52+.28*sin(.35*f+s))
                roll=-s*13*reach
            elif role=='Hit':
                spread=ramp(0,4,f)*(1-ramp(11,end,f))
            else:
                spread=.12*(1-cos(2*pi*t[i])) if gait else .15*(1-cos(2*pi*t[i]))
            fore=rot(v[i],roll)@rl[i]
            hand=fore@swing(-Y,db)@rot(Z,-s*(7-5*spread))
            if blows:
                e=blows['w'][i]; lean=Rotation.from_rotvec([.22*float(curve(f,(0,0),(8,-.25),(12,-.36),(16,.48),(20,1),(25,.94),(35,.27),(43,0)))*e,0,0]).as_matrix()
                flat=rl[i]@swing(-Y,db)@rot(Z,-s*7)
                goal=lean@blows[side][2][i].as_matrix(); q=Rotation.from_matrix(goal@flat.T).as_rotvec()*e
                goal=Rotation.from_rotvec(q).as_matrix()@flat
                qq=Rotation.from_matrix(goal@flat.T).as_quat(); tw=2*np.degrees(np.arctan2(qq[:3]@v[i],qq[3])); tw=(tw+180)%360-180
                # Claws, not a slap (final review): the donor gives the side the palm looks to, the bend of the wrist is ours: a little back in the wind-up, level, hanging down like a rake at the hit, further in the pull.
                n=goal@(-s*X); n=mix(n,-Y,.92*ramp(14,18,h)*(1-ramp(21,24,h))); n=mix(n,unit([-s*.75,0,-.65]),ramp(21,25,h)*(1-.0*h)); n=unit(n-v[i]*(n@v[i])); w_=e*ramp(3,8,h)
                q=np.radians(curve(h,(0,0),(8,-10),(13,-20),(16,-8),(17.5,8),(19,21),(22,34),(26,26),(31,8),(38,0))); a_=unit(v[i]*cos(q)+n*sin(q)); n=unit(n*cos(q)-v[i]*sin(q)); hooked=np.stack([-s*n,-a_,np.cross(-s*n,-a_)],1)
                goal=Rotation.from_rotvec(Rotation.from_matrix(hooked@flat.T).as_rotvec()*w_).as_matrix()@flat
                qq=Rotation.from_matrix(goal@flat.T).as_quat(); tw=2*np.degrees(np.arctan2(qq[:3]@v[i],qq[3])); tw=(tw+180)%360-180
                fore=rot(v[i],np.clip(.55*tw,-75,75))@rl[i]; hand=goal
                hook=curve(h,(0,1),(8,.95),(13,.92),(17,1.0),(19,1.10),(22,1.35),(28,1.15),(36,1)); fan=curve(h,(0,0),(8,.75),(19,.9),(24,.35),(36,0))
            loose=1. if gait or role=='Standing' else 1-(ramp(0,7,f)*(1-ramp(34,43,f)) if role=='Attack' else ramp(1,10,f) if role=='Death' else ramp(1,15,f)*(1-ramp(57,end,f)) if role=='Fidget' else spread)        # second review: the hanging hand is open, long thin fingers like a fan; every clip starts and ends in it
            grip=0. if role in ('Running','Sprint') else float(ramp(13,15,f)) if role=='Hit' and f>7 else 1.        # the hook belongs to Standing and Walking; Running and Sprint keep the open hand, in Hit it comes back once the hand has passed the thigh
            sink=0
            if role=='Death':        # a dead hand lies on its palm: wrist and fingers sink once the arm is down
                sink=ramp(17,29,f); along=unit(v[i]*[1,0,1]-Y*DROP[side]); palm=unit(-Y-along*(-Y@along)); goal=np.stack([-s*palm,-along,np.cross(-s*palm,-along)],1)
                turned=Rotation.from_rotvec(Rotation.from_matrix(goal@hand.T).as_rotvec()*sink); qq=turned.as_quat(); tw=(2*np.degrees(np.arctan2(qq[:3]@v[i],qq[3]))+180)%360-180; fore=rot(v[i],.6*tw)@fore; hand=turned.as_matrix()@hand; spread=mix(spread,FLAT,sink)
            qq=Rotation.from_matrix(ru[i].T@fore).as_quat(); tw=(2*np.degrees(np.arctan2(qq[:3]@db,qq[3]))+180)%360-180; put(a+'UpperArm',rot(u[i],.45*tw)@ru[i])        # second review: the upper arm takes nearly half of the forearm's turn (126 degrees in Death wrung the elbow like a cloth); hand and elbow stay where they are
            put(a+'Forearm',fore)
            put(a+'Hand',hand)
            for digit in range(5):
                k=a+'Finger'+str(digit)
                r=hand@rot(Y,s*68*sink) if digit==0 else hand        # the thumb lies beside the palm, not under it
                for j,angle in enumerate([20,36,32]):
                    curl=[15,37,34][j]*(1-(.82*spread if hook is None else 0))*[1,1.24,1.04,.92,.80][digit]
                    if hook is not None: curl=mix(curl,[18,36,33][j]*hook*[1,1.10,1.0,.95,.92][digit],ramp(0,7,f)*(1-ramp(34,43,f)))        # fingers one after the other, claws on separate levels
                    if digit: curl=mix(curl*mix(1.,[.25,.55,.62][j],loose),mix(curl,HOOK[j]*[1,1.10,1.02,.96,.90][digit],loose),grip)        # third review: the hanging hand is a hook, claws level and pointing inward
                    if digit==0: curl=-[5,16,16][j]*(1+.25*spread)
                    if role=='Fidget':
                        curl+=reach*(10+14*sin(.48*f+s-digit*.97-j*.26))*(.4 if digit==0 else 1)
                    if j==0 and digit:
                        r=r@rot(X,(digit-2.5)*(14+6*loose+(4*spread if fan is None else 3*fan)*(1-loose)))
                    r=r@rot(Z,-s*curl)
                    put(k+(str(j) if j else ''),r)
    if role=='Death': lay_down(R,root,fr)
    pos=np.empty(R.shape[:2]+(3,))
    pos[:,0]=root
    for j,k in enumerate(parent):
        if k>=0: pos[:,j]=pos[:,k]+R[:,k]@(rest[j]-rest[k])
    # The lower locks wrap the spine hollow at rest. Let the moving hair
    # swing clear of the shoulder blades before the fall and during a stride.
    for i,f in enumerate(fr):
        wrap=0.
        hang=(pos[i,names.index(H)]+R[i,names.index(H)]@(A([0,1560,-112])-joints[H]))-(pos[i,names.index('B_Spine2')]+R[i,names.index('B_Spine2')]@(A([0,1560,-112])-joints['B_Spine2']))      # the hair hangs from the head: it slides over the back when the head tips, instead of folding
        if role!='Death':
            for side,s in SIDES:
                for j in range(3): pos[i,names.index(f'Hair{s}_{j}')]+=hang*[.92,.80,.66][j]
        if role=='Death':
            wrap-=ramp(0,8,f)
        for side,s in SIDES:
            for j,angle in enumerate((-10.8,16.55,25.3)):
                k=names.index(f'Hair{s}_{j}')
                turn=rot(Y,s*wrap*angle)
                pivot=A([s*80,1365,-124])-rest[k]
                pos[i,k]+=R[i,k]@(pivot-turn@pivot)
                R[i,k]=R[i,k]@turn
    if role in ('Fidget','Attack'): hair_drape(R,pos,fr,end)
    elif role!='Death': hair_off_back(R,pos,rate,role in gaits)
    if role=='Death' and (W/'dead_hair.json').exists():        # the hair of the corpse, found by dead_hair.py: how each lock lies to the head. It takes that place while he lands
        lay=json.loads((W/'dead_hair.json').read_text()); h_=names.index(H)
        for k_,(turn_,at_) in lay.items():
            k=names.index(k_); soft=ramp(11,20,fr)
            for i,e in enumerate(soft):
                if e>0: goal=R[i,h_]@Rotation.from_rotvec(A(turn_)).as_matrix(); R[i,k]=Rotation.from_rotvec(Rotation.from_matrix(goal@R[i,k].T).as_rotvec()*e).as_matrix()@R[i,k]; pos[i,k]=mix(pos[i,k],pos[i,h_]+R[i,h_]@A(at_),e)
    for i in range(len(fr)):
        lower=(R[i,:,1,:]*rest).sum(1)
        height=(skin@(pos[i,:,1]-lower))+np.sum((skin@R[i,:,1,:])*verts,axis=1)
        if role=='Death':        # the parts found the floor themselves; only hair that would go below it is lifted, by itself
            if fr[i]<=12: pos[i,:,1]-=height.min()
            elif height.min()<0: pos[i,[k for k,n_ in enumerate(names) if n_.startswith('Hair')],1]-=height.min()
            continue
        pos[i,:,1]-=min(0.,height.min()) if role in ('Running','Sprint') else height.min()
    if role=='Sprint':
        pos[:,:,1]+=1.05
    return R,pos,fr/30

if __name__=='__main__':
    data={}
    for role in clips:
        r,p,t=make(role)
        print(role,round(t[-1],3),'pelvis',np.round(p[:,0,1].min(),1),np.round(p[:,0,1].max(),1),
              'highest step',np.round(np.max(norm(np.diff(p[:,0],axis=0),axis=-1)),1))
        if role!='Death':
            assert np.max(abs(p[-1]-p[0]))<.01,role
            assert np.max(abs(r[-1]-r[0]))<1e-4,(role,[(k,np.round(np.max(abs(a-b)),4)) for k,a,b in zip(names,r[0],r[-1]) if np.max(abs(a-b))>1e-4])
        for key,val in zip('Rps',(r,p,t)):
            data[role+'|'+key]=val
            data['Dead|'+key]=np.arange(31)/30 if key=='s' else np.repeat(val[-1:],31,axis=0)
    np.savez(W/'clips.npz',**data)
