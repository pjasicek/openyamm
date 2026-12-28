"""How far the ends of the mane move against the chest (mm, back and sideways), the largest stretch of a hair edge, per clip."""
from check import *
t0,w0=g.world('Standing'); x0=skin(w0,0); ends=np.flatnonzero(mane&(x0[:,1]<np.percentile(x0[mane][:,1],6)))
for role in ('Walking','Running','Sprint','Hit','Attack','Fidget'):
    t,w=g.world(role); q=[]; e=F[mane[F].all(1)][:,[0,1,1,2,2,0]].reshape(-1,2); r=(0,)
    for i in range(len(t)):
        x=skin(w,i); M=w['B_Spine2'][i]; q.append(((x[ends]-M[:3,3])@M[:3,:3]).mean(0)*1000); z=norm(x[e[:,0]]-x[e[:,1]],axis=1)/norm(V[e[:,0]]-V[e[:,1]],axis=1); r=max(r,(round(float(z.max()),2),i,*(V[e[z.argmax()]]*1000).round().astype(int).ravel().tolist()))
    q=A(q); print(role,'back-forth',np.ptp(q[:,2]).round(),'sideways',np.ptp(q[:,0]).round(),'up-down',np.ptp(q[:,1]).round(),'stretch',r)
