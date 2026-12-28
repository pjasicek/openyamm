import bpy,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(P/'work/cage.blend')); o=bpy.data.objects['Body']; m=o.data
v=np.array([p.co[:] for p in m.vertices]); f=np.array([[*p.vertices,-1][:4] for p in m.polygons]); names=[g.name for g in o.vertex_groups]; w=np.zeros((len(v),len(names)),'f4')
for p in m.vertices:
    for g in p.groups: w[p.index,g.group]=g.weight
print(v.shape,f.shape,len(names),names)
np.savez_compressed(P/'work/claude/cage.npz',v=v,f=f,w=w,names=names)
