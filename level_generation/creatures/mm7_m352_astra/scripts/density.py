"""One uninterrupted chart over the cheeks, mouth and beard. Bias texels toward the eyes."""
from pathlib import Path
import numpy as np,sys
P=Path(__file__).resolve().parents[1]
w=P/'work'
assert not (w/'uv.blend').exists()
d=dict(np.load(w/'flat_head.npz'))
q=d['positions'].astype(float)
f=d['group']==1
face=d['tags'][f]=='Face'
uv=d['uv']
v=q[f].mean(1)
xy=uv[f].view(np.complex128)[...,0]
center=xy[(abs(v[:,0])<.01)&(abs(v[:,2]-1.521)<.01)].mean()
direction=xy[v[:,2]>1.59].mean()-xy[v[:,2]<1.44].mean()
z=(xy-center)*1j*np.conj(direction)/abs(direction)
def area(a):
    return np.linalg.det(a[:,1:]-a[:,:1])/2
def layout(bias,wide):
    # This conformal map changes density continuously, with no cuts inside the face.
    t=z/(1+bias*1j*z)
    a=np.stack([t.real*wide,t.imag/wide],-1)
    return a*np.sqrt(.358/area(a)[face].sum())
def stretch(uv):
    a,b,c=q.transpose(1,0,2)
    u=b-a
    u/=np.linalg.norm(u,axis=1,keepdims=True)
    n=np.cross(b-a,c-a)
    w=np.linalg.norm(n,axis=1)
    m=np.stack([u,np.cross(n/w[:,None],u)],-1)
    jacobian=np.linalg.inv((q[:,1:]-q[:,:1])@m)@(uv[:,1:]-uv[:,:1])
    s=np.linalg.svd(jacobian,compute_uv=False)
    r=s[:,0]/s[:,1]
    ids=np.argsort(r)
    return np.interp(.90,np.cumsum(w[ids])/w.sum(),r[ids])
uv[f]=layout(3.04,1.172)
g=d['group']
for k,share in [(g==4,.089),(g==5,.025),(g==3,.033),(g>=100,.022)]:
    uv[k]*=np.sqrt(share/area(uv[k]).sum())
assert min(area(uv))>0 and stretch(uv)<1.5
print('Head',area(uv).sum(),area(uv[f])[face].sum(),stretch(uv))
np.savez(w/'cut_head.npz',**d)
