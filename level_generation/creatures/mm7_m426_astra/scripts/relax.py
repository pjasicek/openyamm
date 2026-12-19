"""Stretch-limited sections with unilateral leg constraints in the pelvis frame."""
from bind import *
from scipy.optimize import minimize
outside=T[(tags=='Skirt')|((tags=='Gold')&(V[T,2].max(1)<945))|(tags=='Lining')]
edges=np.unique(np.sort(np.vstack([outside[:,[i,i-1]] for i in range(3)]),axis=1),axis=0)
a,b=edges.T
restlen=norm(V[a]-V[b])
rows=np.array([[1,0,0],[0,1,0],[0,.57,.43],[0,0,1]])
M=sum(np.einsum('ij,k->ikj',weight[:,[index(panel('G',j,i)) for j in range(8)]],rows[i]) for i in range(4)).reshape(len(V),24)
for j in [0,4]:M[:,16+j]+=weight[:,index('Return'+str(j))]
diff=M[a]-M[b]
slope=np.kron(np.array([[.50,-1,.50],[1,-.49,0]]),np.eye(8))
def envelope(legs,z):
    # Each edge of a sixteen-sided section gives a half space for the raised shin.
    sel=(legs[:,2]>z[2]-53)&(legs[:,2]<890)
    v=legs[sel]
    theta=np.arange(16)*np.pi/8
    q=np.stack([np.column_stack([x*np.sin(theta),-31-y*np.cos(theta)]) for x,y in
               [(181,162),(218,188),(249,217)]])
    circ=clamp(1-abs(np.arange(16)[:,None]/2-np.arange(8)))
    circ[-1,0]=.5
    at=np.column_stack([np.interp(v[:,2],z[::-1],I[::-1,k]) for k in range(3)])
    w=(at[:,:,None,None]*circ).transpose(0,2,1,3).reshape(len(v),16,24)
    return v[:,:2],np.einsum('nk,kij->nij',at,q),w
def fit(legs,drop,lag,walk,fall):
    dz=np.array([.25,.59,.97])*drop
    dz+=np.array([.08,.42,1])*(51 if walk else 21)
    z=[735+dz[0],460+dz[1],153+dz[2]]
    legs_xy,q,m=envelope(legs,z)
    scale=np.array([.04,.22,1])
    target=np.zeros((24,2))
    target[:,1]=np.repeat(scale*lag,8)
    d=np.zeros_like(target)
    length2=(V[a,2]-V[b,2]+diff@np.repeat(dz,8))**2
    delta=V[a,:2]-V[b,:2]
    for _ in range(5):
        section=q+m@d
        line=np.roll(section,-1,axis=1)-section
        axis=unit(line[:,:,[1,0]]*[1,-1])
        gap=((legs_xy[:,None]-section)*axis).sum(2)+16+np.maximum(0,axis[:,:,1])*(20 if walk else 33)
        # The limiting sample varies along each thread. Keep the angular gradient at the moving contact.
        j,l=np.where(gap>-45)
        t=np.clip(((legs_xy[j]-section[j,l])*line[j,l]).sum(1)/norm(line[j,l])**2,-.25,1.25)
        mat=mix(m[j,l],m[j,(l+1)%16],t[:,None])
        G=(mat[:,:,None]*axis[j,l,None,:]).reshape(len(j),48)
        h=G@d.ravel()+gap[j,l]
        limit=16 if walk else 48
        edgeWeight=925 if walk else 95 if fall else 350
        def energy(x):
            xy=x.reshape(-1,2)
            line=delta+diff@xy
            size=np.sqrt((line**2).sum(1)+length2)
            stretch=np.maximum(0,size/restlen-1.055)*121
            contact=np.maximum(0,h-G@x)*2
            bend=slope@xy
            flex=bend[:8]-np.clip(bend[:8],-limit,limit)
            excess=np.maximum(0,size/restlen-1.185)*edgeWeight
            hip=xy[[2,6],0]*[1,-1]
            wide=np.maximum(0,hip-6) if walk else np.zeros(2)
            dev=xy-target
            force=diff.T@(((121*stretch+edgeWeight*excess)/(size*restlen))[:,None]*line)
            force+=4*slope[:8].T@flex+.17*slope.T@bend+.0015*dev
            force[[2,6],0]+=wide*[8,-8]
            error=8*(wide@wide)+4*np.sum(flex**2)+excess@excess+stretch@stretch+contact@contact+ .17*np.sum(bend**2)+.0015*np.sum(dev**2)
            return error,2*(force.ravel()-2*G.T@contact)
        d=minimize(energy,d.ravel(),method='L-BFGS-B',jac=True,options=dict(ftol=1e-6,maxiter=72)).x.reshape(-1,2)
    return np.column_stack((d,np.repeat(dz,8))).reshape(3,8,3)
