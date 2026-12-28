import bpy,json
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P/'work/cage.blend'))
o=bpy.data.objects['Body']
j=json.loads((P/'work/joints.json').read_text())
m=o.data
v=np.array([p.co[:] for p in m.vertices])
x,y,z=v.T
m.calc_loop_triangles()
f=np.array([p.vertices[:] for p in m.loop_triangles])
names=[g.name for g in o.vertex_groups]
w=np.zeros((len(v),len(names)))
for p in m.vertices:
    for g in p.groups:w[p.index,g.group]=g.weight
q=(x>.35)&(z<1.04)
print([(n,np.sum((w[:,i]>.1)&q)) for i,n in enumerate(names) if np.any((w[:,i]>.1)&q)])
np.savez(P/'work/hand_base.npz',v=v,f=f,w=w,names=names)
