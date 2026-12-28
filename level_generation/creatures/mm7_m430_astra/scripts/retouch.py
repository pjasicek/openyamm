"""Only the two rigid pairs of locks and the shared orbital rim can move on the frozen mesh."""
import numpy as np

def revised(level,surface):
    x=surface['v'].copy()
    if level>=2:return x
    f=surface['f'];m=surface['labels']
    hair=np.unique(f[m=='Temple'])
    a=np.deg2rad(21)
    axis=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    x[hair,1:]=(x[hair,1:]-[-.083,1.698])@axis+[.004,1.69]
    # Turn each rigid pair inward to follow the occiput and clear the landing plane.
    b=np.deg2rad(11.6)
    dx=abs(x[hair,0])-.076
    dz=x[hair,2]-1.69
    x[hair,0]=np.sign(x[hair,0])*(.062+dx*np.cos(b)+dz*np.sin(b))
    x[hair,2]=1.69+dz*np.cos(b)-dx*np.sin(b)
    # The right root needs another 6 mm of overlap as the head rolls in Death 37.
    right=hair[x[hair,0]<0]
    x[right,:2]+=[.003,-.006]
    rim=np.intersect1d(f[m=='Socket'],f[m!='Socket'])
    u=(abs(x[rim,0])-.031)/.019
    v=(x[rim,2]-1.656)/.018
    # Flatten the brow and carry the outer corner down, keeping a rounder lower lid.
    dz=-.0029*u-.00355*v.clip(0,1)**4+.0011*(-v).clip(0,1)**4
    x[rim,2]+=np.clip(dz,-.00392,.00392)
    return x.astype('f4')
