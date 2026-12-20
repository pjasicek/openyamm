"""Disposable hand-frame wrap study on the read-only m322 walking stick. Millimetres."""
from clay import *
from scipy.spatial.transform import Rotation

axes=np.array(info['hand_axes'])
local=(V-info['wrist'])@axes.T
paths=info['paths']
hand=np.isin(tags,['Hand','Nail'])&(V[T[:,0],0]>0)
ht=T[hand]
pole,pt=staff()
pole=pole[:,[2,1,0]]*[-1000,1000,1000]@Rotation.from_euler('y',-.17).as_matrix().T
pole+=np.array([0,-41.,74.])
labels=['thumb','index','middle','ring','little','palm']
groups=np.full(len(ht),5)
for i,path in enumerate(paths):
    groups[np.isin(ht,sum(path[1:],[])).any(1)]=i

def wrap():
    q=local.copy()
    x,y,z=q.T.copy()
    # Oppose the thenar pad and compress the soft palm against the handle.
    q[:,1]+=2.05*np.exp(-((z-58)/16)**2)*np.clip((-y-8)/9,0,1)
    w=np.clip((-x-20)/16,0,1)*np.exp(-((z-40)/24)**2)
    q[:,1]-=10*w
    q[:,2]-=8*w
    theta=np.maximum(0,(q[:,2]-74)/36)
    q[:,2]=np.minimum(74,q[:,2])+(41+q[:,1])*np.sin(theta)
    q[:,1]=-41+(41+q[:,1])*np.cos(theta)
    for i,rows in enumerate(paths):
        centres=np.array([local[r].mean(0) for r in rows])
        if i==0:
            dst=np.array([[-42,-40,37.7],[-43,-48,38.5],[-43,-56,41],[-43,-64,47],
                          [-42,-69,55],[-40,-73,63],[-36,-75,72],[-32,-77,82],
                          [-29,-77,87],[-27,-76.5,91]],float)
            # Keep the open hand's ring spacing along the opposition arc.
            arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(dst,axis=0),axis=1))]
            lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centres,axis=0),axis=1))]
            dst=np.column_stack([np.interp(lengths*.979+7.65,arc,axis) for axis in dst.T])
            dst[:,2]-=2.5*np.clip((28-lengths)/17,0,1)
            dst[:,1]-=1.21*np.clip((50-lengths)/22,0,1)
            for j,(row,d,t) in enumerate(zip(rows,unit(np.gradient(dst,axis=0)),unit(np.gradient(centres,axis=0)))):
                a=unit(np.cross(t,d))
                R=Rotation.from_rotvec(d*1.35*min(1,j/6)**1.35)*Rotation.from_rotvec(a*np.arccos(t@d))
                q[row]=R.apply(local[row]-centres[j])+dst[j]
            continue
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centres,axis=0),axis=1))]
        for j,row in enumerate(rows[1:],1):
            t=unit(np.gradient(centres,axis=0)[j])
            across=unit(np.cross([0,1,0],t))
            v=(local[row]-centres[j])@np.array([across,np.cross(t,across),t]).T
            theta=(centres[0,2]-74+length[j]-[3.95,5.25,3.8,2.7][i-1])/33.
            r=[25.9,25.85,25.18,25.5][i-1]+max(6.6,-v[:,1].min())
            x=[-29.7,-9.6,10.1,28.7][i-1]*(1-.135*(j/10)**2)
            q[row]=Rotation.from_euler('x',theta).apply(v+[0,r,0])+[x,-41,74]
    return q

def dot(a,b):
    return np.einsum('...i,...i->...',a,b)

def edges(v):
    return v,np.roll(v,-1,axis=1)-v

def distance(a,b):
    # All vertex/face, edge/edge and piercing cases on the surviving pairs of filled triangles.
    def face(p,t):
        x,u=edges(p)
        y=t[:,0:1]
        e,f=t[:,1:2]-y,t[:,2:]-y
        n=unit(np.cross(e,f))
        h=dot(x-y,n)
        t0=-h/np.where(abs(dot(u,n))>1.e-10,dot(u,n),1.e-10)
        def inside(q):
            a=dot(np.cross(q-y,f),n)
            b=dot(np.cross(e,q-y),n)
            return (a>=0)&(b>=0)&(a+b<=dot(np.cross(e,f),n))
        hit=(t0>=0)&(t0<=1)&inside(x+t0[:,:,None]*u)
        return np.where(hit,0,np.where(inside(x),abs(h),1.e4)).min(1)
    x,u=edges(a)
    y,v=edges(b)
    r=x[:,:,None]-y[:,None]
    u=u[:,:,None]
    v=v[:,None]
    A,B,C,D,E=dot(u,u),dot(u,v),dot(v,v),dot(u,r),dot(v,r)
    t=np.clip((B*E-C*D)/np.maximum(A*C-B*B,1.e-12),0,1)
    s=np.clip((E+B*t)/C,0,1)
    t=np.clip((B*s-D)/A,0,1)
    g=r+t[...,None]*u-s[...,None]*v
    return np.minimum.reduce([np.sqrt(dot(g,g).min((1,2))),face(a,b),face(b,a)])

def check(q):
    a,b=q[ht],pole[pt]
    def candidates(c,pad):
        return np.where(((a.max(1)[:,None]+pad>=c.min(1))&(a.min(1)[:,None]-pad<=c.max(1))).all(2))
    i,j=candidates(b,6)
    d=distance(a[i],b[j])
    result={}
    for k,label in enumerate(labels):
        pick=np.where(groups[i]==k)[0]
        m=pick[d[pick].argmin()]
        result[label]=round(float(d[m]),4)
        assert result[label]>0,label
    i,j=candidates(a,0)
    keep=(i<j)&~(ht[i,:,None]==ht[j,None,:]).any((1,2))
    i,j=i[keep],j[keep]
    hits=distance(a[i],a[j])==0
    result['self_hits']=int(hits.sum())
    return result

if __name__=='__main__':
    q=wrap()
    gaps=check(q)
    print('Trial grip, mm',gaps)
    np.savez(W/'trial.npz',q=q,ht=ht,pole=pole,pt=pt)
    (out/'grip.json').write_text(json.dumps(gaps,indent=2))
