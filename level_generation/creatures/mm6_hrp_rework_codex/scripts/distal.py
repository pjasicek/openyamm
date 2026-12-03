"""Rest the upper-side folded wing on the same plane as the feet, preserving its inter-joint fold."""
import numpy as np
from scipy.spatial.transform import Rotation as R
def settle_wing(m,w,idx,par,surf,skin,invfit,plane,settle):
    if settle<=0:return
    pp,js,ws,dom=surf[2];keep=np.char.startswith(dom,'RWing')
    xyz=np.einsum('vk,vkij,vj->vi',ws[keep],(w@invfit)[skin][js[keep]],pp[keep])[:,:3]
    j=idx['RWing0'];root=w[j,:3,3]
    reach=np.linalg.norm(xyz-root,axis=1)
    if not np.any(reach>.16) or xyz[:,1].min()<plane+.005:return
    pts=xyz[reach>.16];tip=pts[pts[:,1].argmin()]
    axis=np.cross(tip-root,[0.,-1.,0.]);axis/=max(np.linalg.norm(axis),1e-8)
    lo,hi=0.,np.radians(52.)
    for _ in range(13):
        mid=(lo+hi)/2
        y=(R.from_rotvec(axis*mid).apply(xyz-root)+root)[:,1].min()
        if y>plane+.003:lo=mid
        else:hi=mid
    r=w[par[j],:3,:3]
    m[j,:3,:3]=r.T@R.from_rotvec(axis*hi*settle).as_matrix()@r@m[j,:3,:3]
