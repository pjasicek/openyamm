"""Measure the actual forehead seam and test sight lines to the skin just below it."""
from details import *
rim=np.load(W/'forelock.npz')
v=surface['v']
line,skin=[v[rim[k]] for k in ('line','skin')]
tri=surface['tri']
hair=tri[surface['tags']=='Hair']
face=tri[surface['tags']=='Face']
assert set(rim['line'])<=set(hair.flat)&set(face.flat)
assert np.all(np.diff(line[:,0])>0)
centre=len(line)//2
assert np.all(np.diff(line[:centre+1,2])>0) and np.all(np.diff(line[centre:,2])<0)
outer=[stats['landmarks'][k][0] for k in ('outer','outer_R')]
drop=line[centre,2]-np.interp(outer,line[:,0],line[:,2])
def depth(f,x,z):
    a,b,c=v[f].transpose(1,0,2)
    u,w=b-a,c-a
    det=u[:,0]*w[:,2]-w[:,0]*u[:,2]
    inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1.e-9)
    dx,dz=x[:,None]-a[:,0],z[:,None]-a[:,2]
    s=(dx*w[:,2]-dz*w[:,0])*inv
    t=(dz*u[:,0]-dx*u[:,2])*inv
    inside=(s>=-1.e-7)&(t>=-1.e-7)&(s+t<=1.0000001)&(inv!=0)
    return np.where(inside,a[:,1]+s*u[:,1]+t*w[:,1],np.inf).min(1)
# Continue each vertical forehead section at its slope between the two skin rows.
x=np.linspace(-60,60,481)
z=np.interp(x,line[:,0],line[:,2])
y=np.interp(x,line[:,0],line[:,1])
slope=(y-np.interp(x,skin[:,0],skin[:,1]))/(z-np.interp(x,skin[:,0],skin[:,2]))
assert np.max(abs(depth(hair,x,z)-y))<.001
band=np.array([y+h*slope-depth(hair,x,z+h) for h in np.arange(0,15.01,.5)])
assert np.isfinite(band).all()
def hidden(yaw):
    a,e=np.deg2rad([yaw,35])
    camera=[0,21,1550]+1600*np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    p,b,c=v[np.r_[hair,face]].transpose(1,0,2)
    u,w=b-p,c-p
    o=camera-p
    q=np.cross(o,u)
    misses=[]
    for h in [.05,.5,2,5]:
        target=np.column_stack([x,depth(face,x,z-h),z-h])
        assert np.isfinite(target).all()
        d=target[:,None]-camera
        s=np.cross(d,w)
        det=(u*s).sum(2)
        i=(o*s).sum(2)/det
        j=(q*d).sum(2)/det
        t=(q*w).sum(1)/det
        hits=(i>0)&(j>0)&(i+j<1)&(t>0)&(t<1-1.e-7)
        # Exclude skin behind the silhouette of the face itself at three-quarter yaw.
        at_skin=(i>=-1e-7)&(j>=-1e-7)&(i+j<=1.0000001)&(abs(t-1)<1e-7)
        facing=(at_skin[:,len(hair):]&(det[:,len(hair):]>0)).any(1)
        blocked=facing&hits[:,:len(hair)].any(1)&~hits[:,len(hair):].any(1)
        if blocked.any():misses.append([h,float(x[blocked].min()),float(x[blocked].max())])
    return misses
report=dict(drop_mm=drop.tolist(),forward_mm=float(band.max()),worst_x_mm=float(x[band.argmax()%len(x)]),
            hidden={a:hidden(a) for a in (0,-35,35)})
print(report)
(R/'hair_gate.json').write_text(json.dumps(report,indent=2))
assert drop.min()>=18 and band.max()<=4 and not any(report['hidden'].values())
