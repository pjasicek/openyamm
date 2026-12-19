"""Blend the shading across the floating front panel without moving the approved surface."""
import numpy as np
def finish(vertices,triangles,labels,normals):
    n=normals.copy()
    p=vertices[triangles]
    x,y,z=p.transpose(2,0,1)
    f=np.isin(labels,['Panel','Bodice'])[:,None]*np.clip((-y-.041)/.038,0,1)
    f*=np.clip((z-.844)/.08,0,1)*np.clip((1.093-z)/.053,0,1)
    side=x*(5.2+np.clip((z-.94)*12,-1,1))
    rise=np.clip((abs(x)-.055)*2.1-.045,-.18,.1)
    target=np.stack((side,-np.sqrt(np.maximum(.1,1-side**2)),rise),-1)
    n+=f[:,:,None]*(target-n)
    return n/np.linalg.norm(n,axis=2,keepdims=True)
