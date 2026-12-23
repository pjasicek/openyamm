import bpy, sys, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(P/'scripts')); pass
s=np.load(P/'work/head_al.npz'); v,f=s['v'],s['f']; H=np.unique(f[s['hair']]); print('hair box',v[H].min(0).round(4),v[H].max(0).round(4),'tris',s['hair'].sum(),'skin',s['skin'].sum()); vl=v.tolist(); bh=BVHTree.FromPolygons(vl,f[s['hair']].tolist()); bs=BVHTree.FromPolygons(vl,f[s['skin']].tolist()); h=bs.ray_cast(Vector((.0283,-1,1.598)),Vector((0,1,0))); print('iris y',h[0])
C=np.array([0,(v[H,1].min()+v[H,1].max())/2,1.58]); print('C',C); az=np.radians(np.arange(-180,180,2.)); el=np.radians(np.arange(-70,91,2.)); R=np.full((len(el),len(az)),np.nan); 
for i,e in enumerate(el):
    for j,a in enumerate(az):
        d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); o=Vector(C+d*.5); h=bh.ray_cast(o,Vector(-d)); k=bs.ray_cast(o,Vector(-d))
        if h[0] is not None and h[3]<.5 and (k[0] is None or k[3]>h[3]-.001): R[i,j]=.5-h[3]
np.savez(P/'work/env.npz',R=R,C=C,az=az,el=el)
for i in range(len(el)-1,-1,-3): print('%4.0f'%np.degrees(el[i]), ' '.join('%3d'%(R[i,j]*1000) if np.isfinite(R[i,j]) else ' ..' for j in range(0,len(az),6)))
