"""Does the gate see a penetration that is really there? The left hand is pushed by known amounts through the breastplate, the skull and the other bracer."""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus/scripts'); sys.argv=['x']
import numpy as np, gate as g
X=g.pose('Standing',0); h=g.HAND['L'].v
print('untouched', [round(g.depth(X[h],S,X)[0]*1000,1) for S in (g.TRUNK,g.HEADS,g.FORE['R'])])
tip=X[h][X[h][:,2].argmin()]
for nm,S,face in (('trunk',g.TRUNK,np.array([.05,-.25,1.2])),('head',g.HEADS,np.array([.0,-.25,1.72]))):
    T=X[S.f]; a,b,c=T[:,0],T[:,1],T[:,2]; q2=face[[0,2]]; A=a[:,[0,2]]; B=b[:,[0,2]]-A; C=c[:,[0,2]]-A; D=B[:,0]*C[:,1]-B[:,1]*C[:,0]; w=q2-A; D=np.where(abs(D)<1e-12,1e-12,D); u=(w[:,0]*C[:,1]-w[:,1]*C[:,0])/D; v=(B[:,0]*w[:,1]-B[:,1]*w[:,0])/D; m=(u>=0)&(v>=0)&(u+v<=1); y=(a[:,1]+u*(b-a)[:,1]+v*(c-a)[:,1])[m].min(); hh=X[h]; back=hh[hh[:,1].argmax()]
    for want in (0,5,10,20,40,80,150):
        q=hh-back+[face[0],y+want/1000,face[2]]; print(nm,'pushed',want,'mm -> gate says',round(g.depth(q,S,X)[0]*1000,1))
