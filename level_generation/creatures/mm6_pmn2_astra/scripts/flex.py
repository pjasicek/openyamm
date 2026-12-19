"""Cross sections along a circular elbow fillet. Units are millimetres."""
import numpy as np
from math import atan2, cos, sin, tau

def normalized(d):
    return d/np.linalg.norm(d)

def spin(axis,t):
    x,y,z=axis
    return cos(t)*np.eye(3)+(1-cos(t))*np.outer(axis,axis)+sin(t)*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])

def arc(a,b):
    v=np.cross(a,b)
    n=np.linalg.norm(v)
    return (v/n if n>1e-8 else np.array([1.,0,0])),atan2(n,a@b)

def ringframes(vertices):
    result=[]
    start=0
    for n in [12]*11+[16]*4:
        r=vertices[start:start+n]
        start+=n
        x=normalized(r[0]-r[n//2])
        z=normalized(np.cross(x,r[n//4]-r[n*3//4]))
        result.append(np.array([x,np.cross(z,x),z]).T)
    return np.array(result)

def flex(p,r,f,sign,prior=None,offset=0):
    """Leave deltoid and hand controls untouched. Transport roll along the straight forearm."""
    a,e,w=p[[0,4,15]]
    lu=np.linalg.norm(e-a)
    lf=np.linalg.norm(w-e)
    u,v=(e-a)/lu,(w-e)/lf
    axis,angle=arc(u,v)
    distal=r[14]@f[14]
    start=r[0]@f[0]
    start=spin(*arc(-sign*start[:,2],u))@start
    end=spin(*arc(-sign*distal[:,2],v))@distal
    base=spin(axis,angle)@start
    roll=atan2(np.cross(base[:,0],end[:,0])@v,base[:,0]@end[:,0])
    seam=sign*tau/6+offset
    roll-=seam
    if prior is not None:roll+=tau*round((prior-roll)/tau)
    # The outside of the bend fans out while its inside comes together.
    d=min(lu*(.79 if sign<0 else .60+.18*np.clip((angle-1)/.4,0,1)),lf*.374,40.+43*angle)
    p[1]=.5*(a+e-d*u)
    p[2]=e-d*u
    step=2*d*cos(angle/2)/(4*cos(angle/8)*cos(angle/4))
    for j in range(3,7):
        p[j]=p[j-1]+step*(spin(axis,angle*(j-2.5)/4)@u)
    for j,t in enumerate([.407,.464,.483,.54,.755],7):
        p[j]=e+v*lf*t
    if offset:p[9]=p[8]+.25*v
    for j,t in enumerate([0,.085,.20,.33,.46,.59,.72,.86,1,1,1,1],0):
        if not j:continue
        tilt=spin(axis,angle*np.clip((j-2)/4,0,1))
        twist=roll*t+(seam if j>=9 else 0)
        if offset and j<=8:
            twist=0.
        basis=tilt@spin(u,twist)@start
        if j==11:
            k,b=arc(v,-sign*distal[:,2])
            basis=spin(k,b*.28)@basis
        if j==1:
            k,b=arc(u,-sign*(r[0]@f[0])[:,2])
            basis=spin(k,b*.47)@basis
        r[j]=basis@f[j].T
    return roll
