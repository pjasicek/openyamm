"""Freeze the triangulation on the closed hand and bent elbow before baking."""
from pathlib import Path
import bpy,numpy as np
work=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'pmn2_astra.blend'))
me=bpy.data.objects['Mage'].data
me.vertices.foreach_set('co',np.ascontiguousarray(np.load(work/'carry.npz')['v'],np.float32).ravel())
me.update()
me.calc_loop_triangles()
tags=np.load(work/'surface.npz')['tags']
tri=np.array([tuple(t.vertices) for t in me.loop_triangles])
# Close each side of the right bracer independently, so the wrist can
# pronate without winding the skin above the rigid leather cuff.
lip=5388+9*12
mask=(tri.min(1)>=lip-12)&(tri.min(1)<lip)&(tri.max(1)>=lip)
caps=[]
for start in [lip-12,lip]:
    row=list(range(start,start+12))
    edges={(a,b) for face in tri[mask] for a,b in zip(face,np.roll(face,-1))}
    if (start,start+1) not in edges:row.reverse()
    caps.extend([[row[0],a,b] for a,b in zip(row[1:-1],row[2:])])
assert mask.sum()==24 and len(caps)==20
np.savez(work/'bind.npz',tri=np.vstack([tri[~mask],caps]),tags=np.r_[tags[~mask],['Binding']*20])
