"""Dry fit for section controls, in the bind hand's frame. The trial armature evaluates these in Blender."""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import json
P=Path(__file__).resolve().parents[1]
W=P/'work'
s=json.loads((W/'sections.json').read_text())
mesh=np.load(W/'surface.npz')
V=mesh['v']
T=mesh['tri']
tags=mesh['tags']
weapon=np.load(W/'sword.npz')
F=weapon['tri']
def unit(x):
    return x/np.linalg.norm(x)

def basis(x,z):
    y=unit(np.cross(z,x))
    return np.array([np.cross(y,z),y,z]).T

def R(axis,angle):return Rotation.from_rotvec(unit(np.array(axis))*angle).as_matrix()
def swing(a,b):
    a,b=map(unit,[a,b])
    return R(np.cross(a,b),np.arccos(np.clip(a@b,-1,1))) if abs(a@b)<.9999999 else np.eye(3)

B=np.array(s['basis']).T
base=np.array(s['base'])
local=(V-base)@B
paths=s['paths'][:5]
hand=s['hands'][0]
tri=T[np.isin(T,hand).all(1)]
def clearance(v,t):
    # Radial minimum over every triangle, including the edges between knuckles.
    a=v[t,1:]
    d=np.roll(a,1,1)-a
    cross=a[:,:,0]*d[:,:,1]-a[:,:,1]*d[:,:,0]
    inside=(cross.min(1)>0)|(cross.max(1)<0)
    k=np.clip(-(a*d).sum(2)/np.maximum((d*d).sum(2),1e-12),0,1)
    dist=np.linalg.norm(a+k[:,:,None]*d,axis=2).min(1)
    dist[inside]=0
    return dist-13
origin=np.array([0.,-29.8,94.])
# Y of Sword points out of the thumb side and X is the cutting edge. Right hand is mirrored.
axes=np.array([[0,-1,0],[0,0,1],[1,0,0]])
def close():
    controls=[]
    q=local.copy()
    def move(indices,M,a,b):
        q[indices]=(local[indices]-a)@M.T+b
        controls.append((indices,M,a,b))
    for j,path in enumerate(paths):
        pts=local[path]
        mid=pts.mean(1)
        if not j:
            aim=np.array([[-48,-17,44],[-53,-31,51],[-55,-45,60],[-53,-53,64],
                          [-47,-63,75],[-42,-68,79.6],[-34,-71.6,87.6],[-32,-72.6,91.6]],float)
            aim[3:,1]-=1.15
            for i,k in enumerate([0,1,3,5,7]):
                pair=[k,k+1] if 0<k<7 else [k]
                r=pair[0]
                left,right=(r,r+1) if r<7 else (5,6)
                Q=swing(mid[right]-mid[left],aim[right]-aim[left])
                move(sum((path[h] for h in pair),[]),Q,mid[pair].mean(0),aim[pair].mean(0))
            continue
        x=[-33.,-11.35,10.25,31.15][j-1]
        for k,angle in zip((1,3,5),[.80,1.87,2.9]):
            m=np.mean(mid[k:k+2],axis=0)
            source=basis(pts[k,3]-pts[k,7],unit(mid[k+1]-mid[k]))
            rot=R([1,0,0],angle)
            transform=rot@source.T
            pad=max(((m-local[path[k]+path[k+1]])@source[:,1]))
            dst=origin+rot@[x,13.8+pad,0]
            idx=path[k]+path[k+1]
            if k==5:idx+=path[7]
            move(idx,transform,m,dst)
        # Leather on the inside compresses at each bend. Leave the steel rigid.
        for k in range(1,7):
            a=[.30,1.18,1.51,2.20,2.53,3.21][k-1]
            for i in [4,5,6]:
                key=path[k][i]
                d=local[key]-mid[k]
                aim=origin+R([1,0,0],a)@[x+d[0],14.82+(i!=5)*3.1,0]
                q[key]=aim
    for idx in set(np.array(paths[1:])[:,0].flat):
        if q[idx,1]<-8:
            q[idx,1]=origin[1]+13.48
    return q,controls
