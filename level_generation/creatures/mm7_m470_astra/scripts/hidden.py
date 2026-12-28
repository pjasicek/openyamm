"""Faces that hardly any light reaches (share of rays that leave the figure, 8 cm): inner sides of cuffs and hair, scalp under the mane. They get half the scale in the atlas. Needs frozen.npz only. Blender: hidden.py"""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W=Path(__file__).resolve().parents[1]/'work/claude'; z=np.load(W/'frozen.npz'); v=z['verts']*.001; f=z['tri']; t=z['labels'][f[:,0]]
T=BVHTree.FromPolygons(v.tolist(),f.tolist()); n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-12)[:,None]
i=np.arange(64)+.5; r=np.sqrt(i/64); a=np.pi*(1+5**.5)*i; hemi=np.stack([r*np.cos(a),r*np.sin(a),np.sqrt(1-i/64)],1); free=np.zeros(len(f))
for k in range(len(f)):
    u=np.cross(n[k],[0,0,1.] if abs(n[k][2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); w=np.cross(n[k],u); c=v[f[k]]; o=0
    for p in (c.mean(0),(c.mean(0)+c[0])/2,(c.mean(0)+c[1])/2,(c.mean(0)+c[2])/2):
        for h in hemi[::2]: o+=T.ray_cast(Vector(p+n[k]*.0006),Vector(h[0]*u+h[1]*w+h[2]*n[k]),.08)[0] is None
    free[k]=o/128
np.save(W/'free.npy',free); h=free<.15; np.save(W/'hidden.npy',h)
for k in np.unique(t[h]): print('hidden',k,'cm2',round(ar[h&(t==k)].sum()*5000),'of',round(ar[t==k].sum()*5000))
