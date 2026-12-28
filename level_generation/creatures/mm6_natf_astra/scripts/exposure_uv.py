"""How much of the space in front of every body triangle is open, for the UV layout (uv.py): Standing, one frame of each action, the fall and the corpse; the larger of the mean and .6 of the most open pose, so what only one clip shows is not called hidden. work/exposure_uv.npy, order of rig.npz. (exposure.py, the plain mean, was used to remove hidden triangles.)"""
from stage import *
from geo import Tree
s=Stage(P/'export/mm6_natf.glb',{}); n=len(s.f); g=np.arange(160); z=1-2*(g+.5)/160; a=g*2.39996323; D=np.c_[np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z]; E=[]
for c,i in (('Standing',0),('Walk2',6),('Sprint',4),('Attack',9),('Attack',16),('Hit',8),('Death',14),('Death',26),('Dead',0)):
    s.load(c); v=np.asarray(s.pose(i),float); t=Tree(v,s.f); w=v[s.f]; nn=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; o=w.mean(1)+nn*6e-4
    cs=np.einsum('nd,kd->nk',nn,D); I,K=np.nonzero(cs>.12); d=t.ray(o[I],D[K])[0]; free=~np.isfinite(d)|(d>1.); q=cs[I,K]; E.append(np.bincount(I,q*free,n)/np.maximum(np.bincount(I,q,n),1e-9))
e=np.maximum(np.mean(E,0),.6*np.max(E,0)); lab=s.labels[s.f[:,0]]; w=np.asarray(s.v,float)[:,:3][s.f]; area=.5*np.linalg.norm(np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]),axis=1)
for l in np.unique(lab): k=lab==l; print(l,k.sum(),'area',area[k].sum().round(3),'share below .05 .12 .2 .3',[round(float(area[k&(e<x)].sum()/area[k].sum()),2) for x in (.05,.12,.2,.3)])
# into the order of rig.npz, by label and centre of the triangle
from scipy.spatial import cKDTree
r=np.load(P/'work/rig.npz',allow_pickle=True); c=(r['v'][r['f']].mean(1))@C; ec=w.mean(1); k=np.ptp(ec,0).max()/np.ptp(c,0).max(); best=None
d,i=cKDTree(ec).query(c*k); print('scale',k,'match mm max',d.max()*1e3); assert d.max()<3e-4
np.save(P/'work/exposure_uv.npy',e[i])
