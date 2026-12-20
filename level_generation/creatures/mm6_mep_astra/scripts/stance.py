"""Temporary A-stance comparisons. Only joint rotations. No transforms baked into Mep."""
import numpy as np
from scipy.spatial.transform import Rotation
def place(v,sec,angles):
    p=v.copy()
    half=(len(v)-sec['arms'])//2
    for side,s in enumerate([1,-1]):
        start=sec['arms']+side*half
        arm=np.arange(start,start+half)
        f=np.ones(len(arm))
        for i,row in enumerate(sec['loops'][:3]):
            f[np.array(row)-sec['arms']]=[.33,.68,.94][i]
        a,b,c,d,e=angles[side*5:side*5+5]
        for joint,rot,w in [([s*.311,.017,1.162],[c,0,d],np.clip((1.213-v[arm,2])/.102,0,1)),
                            ([s*.165,0,1.342],[a,b,0],f)]:
            p[arm]+=w[:,None]*(Rotation.from_rotvec(rot,degrees=True).apply(p[arm]-joint)+joint-p[arm])
        leg=np.where((v[:,0]*s>.051)&(v[:,2]<.824))[0]
        pivot=[.091*s,0,.81]
        w=np.clip((.82-v[leg,2])/.165,0,1)
        p[leg]+=w[:,None]*(Rotation.from_rotvec([e,angles[10]*s,0],degrees=True).apply(v[leg]-pivot)+pivot-v[leg])
    return p
