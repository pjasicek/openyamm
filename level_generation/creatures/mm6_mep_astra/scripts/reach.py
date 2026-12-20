"""Arm and finger transfer in the moving shoulder frame."""
from skeleton import *

def angles(d):
    return np.degrees(np.array([np.arctan2(d[0],-d[1]),np.arcsin(unit(d)[2])]))
def direction(az,el):
    return turn(x=-el,z=az)@np.array([0.,-1.,0.])

def posearm(s,role,p,S,k,b,base):
    # Keep the captured upper-arm swing and relative forearm drive in chest space.
    j=7+s*8
    u=S.T@unit(p[j+1]-p[j]);f=S.T@unit(p[j+2]-p[j+1])
    run=role in ('Jog','Running','Sprint')
    gait=run or role in ('Walking','Walk2')
    u0=unit(base[j+1]-base[j]);f0=unit(base[j+2]-base[j+1])
    if not s:
        upper=np.array([.329,.075,-1.])
        fore=np.array([.097,-.287,-1.])
        if role=='Standing':
            upper+=.09*(u-u0);fore+=.09*(f-f0)
        if gait:
            upper=np.array([.44,.95*u[1],u[2]])
            fore=np.array([.10,f[1]-.30,f[2]]) if not run else np.array([.18,f[1]-.67,f[2]+.57])
        elif role!='Standing':
            strength={'Fidget':.34,'Hit':.45,'Death':.54,'Attack':.41,'Cast':.66}[role]*b
            upper+=strength*(u-upper)
            upper[0]=max(.329+.032*b,upper[0])
            fore+=strength*(f-fore)
            fore[0]=max(.097+.019*b,fore[0])
            if role=='Death':
                land=rise(k,12,23)
                upper=(1-land)*upper+land*S.T@[.94,.18,-.20]
                fore=(1-land)*fore+land*S.T@[.78,-.31,-.30]
        U=unit(upper);F=unit(fore)
        # Allow the knuckles to relax inward. The thumb leads the arm swing.
        G=align(basis[:,2],F)
        down=G@basis[:,1]
        desired=unit([.92,.34+.64*(rise(k,9,18) if role=="Death" else 0),0])
        target=unit(desired-(desired@F)*F)
        G=align(down,target)@G
        return U,F,G
    # Carry height is fitted to the actual wood. Preserve the donor's elbow counter-swing.
    U=unit([-.47,.045,-1])
    az,el,roll=-15.,-5.8,-1.
    if role=='Standing':
        U=unit(U+.12*(u-u0))
    elif role=='Fidget':
        U=unit(U+.29*b*(u-[-.36,-.1,-.92]))
        az+=16*b*f[0];el+=5*b;roll+=4*b
    elif gait:
        U=unit([-.56,u[1]*.74,u[2]])
        el=-22 if run else -12
        az+=7*f[0]
        roll=4*u[1]-(14 if run else 5)
    elif role=='Hit':
        U=unit(U+.54*b*(u-[-.33,.32,-.92]))
        az+=b*f[0]*22
        el+=b*(9+28*f[2])
        roll+=b*(10*u[1]-16)
        el+=b*14*band(k,9,16,24,31)
    elif role=='Death':
        fall=rise(k,11,22)
        U=unit(U+.8*b*(u-[-.33,.32,-.92]))
        az-=b*31
        el+=b*22*f[2]
        roll-=b*12
        U=unit((1-fall)*U+fall*S.T@[-.93,.19,-.177])
    elif role=='Cast':
        reach=b*ramp((-u[1]-.08)/.88)
        U=unit(U*(1-reach)+unit([-.3,u[1],u[2]-.16])*reach)
        aim=band(k,11,36,37,49)
        az+=reach*(-12+7*f[0])
        el+=reach*(22+24*f[2])
        roll-=reach*(6+15*aim)
        U=unit(U+aim*np.array([-.36,-.20,.77]))
        U=unit(U- [.415*band(k,10,16,24,34),0,0])
        el=el*(1-aim)-46*aim
    elif role=='Attack':
        # The captured swing starts over the opposite shoulder. Mirror its load and follow the
        # descending forearm through the horizontal crossing, transferring roll onto the haft.
        up=b*rise(k,1,8.6)*(1-rise(k,10.6,15.8))
        across=b*band(k,10,15.6,17.4,28)
        reach=b*band(k,7,12.7,16,24)
        U=unit(U+up*np.array([-.16,-.25,1.05])+reach*np.array([.21,-.74,.52])+across*np.array([.42,-.45,-.08])+.18*b*u)
        az+=(-23*up+49*across+13*reach+7*b*f[0])
        el+=up*79+across*14+reach*24+9*b*f[2]
        roll+=-18*up+32*across+4*reach
        el+=16*band(k,15,20,23,29)
    F=direction(az,el)
    if role=='Death':
        F=unit((1-fall)*F+fall*S.T@[-.81,-.37,-.202])
        az,el=angles(F)
    axis=spin(F,np.radians(roll))@turn(x=-el,z=az)[:,2]
    if role=='Cast':
        # Point the short end downrange, retaining the load on the ulna.
        carry=F
        F=direction(az,el+20*aim)
    # The long end runs down −Z. Thumb points towards the short end.
    handle=carry if role=="Cast" else F
    G=np.column_stack((-handle,np.cross(axis,-handle),axis))@shaft0.T
    return U,F,G

def sleeve(s,x,q,U,F,G,offset):
    sign=1-2*s
    chain=rings[s]
    a,e,h=arms[s]
    S=q[spine]
    start=V[sec['holes'][s]].mean(0)
    shoulder=np.array([sign*219.,0,1304])+offset
    elbow=shoulder+208*U
    wristpos=elbow+216*F
    x[h]=x[spine]+S@(wristpos-heads[spine])
    q[h]=S@G
    # Turn successive sleeve sections along circular arcs, keeping the inside of the elbow open.
    incoming=unit(shoulder-start)
    shoulderaxis,sa=arc(incoming,U)
    axis,theta=arc(U,F)
    dist=min(106.,max(74.,78*np.tan(theta/2)))
    rootdir=np.array([sign*.6,0,-.8])
    upper=align(rootdir,U)
    lower=spin(axis,theta)@upper
    distal=align(G@(np.array([sign,1,1])*basis[:,2]),F)@G
    def bend(a,b,axis,theta,r,t):
        if theta<1e-5:return a+2*t*r*b
        return a+2*r*np.cos(theta/2)*np.sin(theta*t*.5)/np.sin(theta/2)*(spin(axis,theta*t*.5)@b)
    for j,c in enumerate(chain):
        if j<3:
            d=min(74,np.linalg.norm(shoulder-start)*.89)
            v=[.16,.5,.88][j]
            y=bend(shoulder-incoming*d,incoming,shoulderaxis,sa,d,v)
            aim=spin(shoulderaxis,v*sa)@incoming
            value=[.85,.71,.60][j]
            m=align(np.array([sign*value,0,-np.sqrt(1-value**2)]),aim)
        elif j<=8:
            v=[0,.304,.519,.713,.847,1][j-3]
            y=bend(elbow-dist*U,U,axis,theta,dist,v)
            m=spin(axis,theta*v)@upper
        else:
            d=dist+(216-dist)*[.10,.16,.24,.31,.32,.43,.56,.73,.92,.99,1][j-9]
            y=elbow+d*F
            if j==13:y-=F*2.7
            t=[0,0,0,0,0,.12,.33,.62,.91,1][j-9]
            org=blend(I,align(rootdir,np.array([sign,1,1])*basis[:,2]),ramp((j-12)/6))
            m=blend(lower,distal@align(rootdir,np.array([sign,1,1])*basis[:,2]),t)@org.T
        x[c]=x[spine]+S@(y-heads[spine])
        q[c]=S@m
    return x[spine]+S@(elbow-heads[spine])

def fingers(s,x,q,amount):
    h=arms[s][-1]
    carry(x,q,palm[s],h)
    A=np.diag([1-2*s,1,1])@basis
    for j,ph in enumerate(digits[5*s:5*s+5]):
        for n,d in enumerate(ph):
            carry(x,q,d,parent[d])
            if s:
                a=turn(x=[-36,-51,-43][n]) if j else turn(x=27,y=-12,z=-6)
            else:
                a=turn(x=[13,19,15][n]*(.74+j*.095)) if j else turn(x=11,y=4)
            q[d]=q[d]@blend(I,A@a@A.T,amount)

def animate_arms(role,x,q,k,p,b,base):
    centers=[]
    for s in [0,1]:
        S=q[spine]
        U,F,G=posearm(s,role,p,S,k,b,base)
        # Avoid locking the elbow when the donor extends the arm.
        ax,ang=arc(U,F)
        target=np.clip(ang,.275,1.68)
        if target!=ang:U=spin(ax,ang-target)@U
        if s and role=="Attack":
            U=unit(U- [.27*band(k,7,10,17,23),0,0])
        offset=np.zeros(3)
        if s and (role!="Death" or k<6):
            base=x[spine]+S@(np.array([-219,0,1304])-heads[spine]+208*U+216*F)
            low=base[2]+((wood-heads[arms[1][2]])@(S@G).T)[:,2].min()
            if low<94:
                # The hand can rise while the staff axis stays fixed.
                F=unit(F+S.T@[0,0,np.logaddexp(0,(4-low)/8)*8/180])
                if abs(F@U)>.979:U=spin(ax,-.14)@U
        center=sleeve(s,x,q,U,F,G,offset)
        centers.append(center)
        fingers(s,x,q,rise(k,6,10.4) if s and role=='Death' else 0 if s else .83)
    carry(x,q,pole,arms[1][-1])
    carry(x,q,socket,pole)
    return centers
