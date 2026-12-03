"""Locate the sub-key floor witness on the installed fall transferred to the fitted skeleton."""
from common import *
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
g=gg.Glb(EXPORT)
meshes=gg.load_meshes(g)
anim=next(a for a in g.doc['animations'] if a['name']=='Death')
times=np.linspace(0,1.4,1201)
poses=g.pose(anim,times)
for mesh in meshes[:4]:
    hit=[]
    for t,b in zip(times,poses):
        pos=mesh.posed(b)
        i=pos[:,2].argmin()
        if pos[i,2]<0:hit.append([t,pos[i,2],i])
    if hit:
        t,h,i=min(hit,key=lambda a:a[1]);print(mesh.label,hit[0][0],hit[-1][0],t,h,mesh.rest[i],flush=True)
        print({bone:round(mesh.weight([bone])[i],4) for bone in g.names if mesh.weight([bone])[i]>.001})
