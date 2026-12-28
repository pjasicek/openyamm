"""Final head fit over the approved, weighted S3 mesh. Coordinates are Blender metres."""
import numpy as np
from motion import names
from scipy.interpolate import CubicSpline

def face(v,f,m,w):
    # Split the long chords on both sides of each socket rim so the cheeks stay closed.
    t=f[m=='Socket']
    e=np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1)
    e,n=np.unique(e,axis=0,return_counts=True)
    rim=set()
    for i,j in e[n==1]:
        rim.update([i,j])
        if np.linalg.norm((v[i]-v[j])[[0,2]])<.009:continue
        k=len(v);rim.add(k)
        v=np.vstack((v,(v[i]+v[j])*.5));w=np.vstack((w,(w[i]+w[j])*.5))
        for a in np.flatnonzero((f==i).any(1)&(f==j).any(1)):
            b,c,d=np.roll(f[a],-list(f[a]).index(i))
            if c!=j:b,c,d=d,b,c
            f[a]=[b,k,d]
            f=np.vstack((f,[k,c,d]));m=np.append(m,m[a])
    for i in rim:
        u,y,z=v[i];s=np.sign(u)
        a=np.arctan2(z-1.656,abs(u)-.031)
        v[i]=s*(.031+.019*np.cos(a)),.28*y+.72*(-.165+.007*np.cos(a)-.006*np.sin(a)),1.656+.018*np.sin(a)
    x,y,z=v.T
    # Flatten the upper lip including the corner and round the nasal floor.
    front=(z>1.543)&(z<1.587)&(y<-.161)&(abs(x)<.046)
    y[front]=.25*y[front]+.75*(-.175+4.4*x[front]**2)
    nasal=np.unique(f[m=='Nose'])
    v[nasal,1]=np.maximum(v[nasal,1],-.171)
    v[nasal,2]=np.maximum(v[nasal,2],1.590)
    return v,f,m,w

def fit(level,v,f,m,w):
    if not level:v,f,m,w=face(v,f,m,w)
    keep=m!='Hair'
    f=f[keep];m=m[keep]
    def loft(label,path,rx,ry,n,locks):
        nonlocal v,f,m,w
        path=np.array(path)*.001
        u=np.gradient(path,axis=0);u[:,0]=0
        u/=np.linalg.norm(u,axis=1)[:,None]
        side=np.cross(u,[1,0,0])
        a=np.arange(n)*np.pi*2/n
        row=path[:,None]+.001*(np.broadcast_to(rx,len(path))[:,None,None]*np.cos(a)[None,:,None]*[1,0,0]
                               +np.broadcast_to(ry,len(path))[:,None,None]*np.sin(a)[None,:,None]*side[:,None])
        ids=np.arange(row.size//3).reshape(len(path),n)
        tri=[]
        for r,l in zip(ids,ids[1:]):
            for i in range(n):tri.extend([(r[i-1],r[i],l[i]),(r[i-1],l[i],l[i-1])])
        for i in range(1,n-1):tri.extend([(0,i+1,i),(ids[-1,0],ids[-1,i],ids[-1,i+1])])
        wt=np.zeros((len(path),len(names)))
        wt[:,[names.index(k) for k in ('LockCrown','LockNape','LockCollar','Lock')]]=locks
        assert np.allclose(wt.sum(1),1)
        f=np.vstack((f,len(v)+np.array(tri)));m=np.r_[m,[label]*len(tri)]
        v=np.vstack((v,row.reshape(-1,3)));w=np.vstack((w,np.repeat(wt,n,axis=0)))
    # A single rounded volume supports the loose locks from inside the occiput into the cowl.
    n,r=[(8,8),(6,7),(5,6),(4,5),(5,7),(5,7),(4,6),(3,4)][level]
    t=np.linspace(0,1,r)
    def interp(values):return np.interp(t,np.linspace(0,1,len(values)),values)
    p=np.c_[0*t,interp([6,21,14,9,16,45,91,125]),interp([1698,1650,1600,1565,1535,1510,1480,1453])]
    def weights(t):
        # A cubic partition of unity distributes the head turn through the nape.
        a=t**1.8
        return np.c_[(1-a)**3,3*a*(1-a)**2,3*a*a*(1-a),a**3]
    loft('Underhair',p,interp([36,66,73,71,74,71,60,30]),interp([13,20,30,44,55,51,35,12]),n,weights(t))
    count,steps,n=[(9,14,5),(9,9,3),(6,6,3),(2,5,3),(5,5,3),(5,5,3),(2,4,3),(0,0,0)][level]
    for j in np.round(np.linspace(-4,4,count)).astype(int):
        s=j/4
        end=[1462,1452,1415,1438,1407,1421,1448,1430,1471][j+4]
        points=[(49*s,10-18*s*s,1722-12*s*s),(63*s,41-28*s*s,1698-7*s*s),
                (75*s,58-35*s*s,1659),(82*s,63-37*s*s,1610),(82*s,76-33*s*s,1563),
                (75*s,103-26*s*s,1522),(66*s+4*np.sin(j),127-21*s*s,1481+(.33*(end-1440))),
                (59*s+6*np.sin(3*j),140-20*s*s,end)]
        points=np.array(points)
        knot=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        t=np.linspace(0,1,steps)
        p=CubicSpline(knot,points,bc_type='natural')(t*knot[-1])
        width=[12,15,11,17,15,13,16,14,11][j+4]*interp([.32,.93,1,1.08,1.05,1,.92,.72,.10])
        loft('Hair',p,width*(1 if not level else 1.36),width*.71,n,weights(t))
    if level<2:
        for s in (-1,1):
            for j in (0,1):
                p=[(s*(73+7*j),-91+16*j,1698),(s*(88+5*j),-104+18*j,1663),
                   (s*(89+6*j),-109+19*j,1627),(s*(84+7*j),-110+17*j,1592),
                   (s*(77+7*j),-107+17*j,1558+10*j),(s*(74+5*j),-103+16*j,1536+19*j)]
                loft('Temple',p,[4,6,7,6,4,.9],[3,5,6,6,4,1],3,[[1,0,0,0]]*6)
    return v,f,m,w
