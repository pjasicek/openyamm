"""Read the accepted Blender data, including its loop triangulation. No changes to the rig."""
from pathlib import Path
import bpy, hashlib, json
import numpy as np
P=Path(__file__).resolve().parents[1]
w=P/'work'
source=w/'stage2.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='8d5cbaab6732d94cf3fc5a929d82b5db573a5cacf9afe2bb2b43465a6f1dd3f8'
bpy.ops.wm.open_mainfile(filepath=str(source))
ob=bpy.data.objects['Peasant']
me=ob.data
v=np.array([i.co[:] for i in me.vertices])
t=np.array([i.vertices[:] for i in me.loop_triangles])
tag=np.array([me.materials[i.material_index].name for i in me.loop_triangles])
loops=np.array([i.loops[:] for i in me.loop_triangles])
n=np.array([i.vector[:] for i in me.corner_normals])[loops]
W=np.zeros((len(v),len(ob.vertex_groups)))
for i in me.vertices:
    for m in i.groups: W[i.index,m.group]=m.weight
sec=json.loads((w/'sections.json').read_text())
head=np.isin(t,list(range(sec['head']))+sum(sec['neck'][:2],[])).all(1)
assert set(np.intersect1d(t[head],t[~head]))==set(sec['neck'][1])
assert len(v)==6001 and len(t)==11998 and np.allclose(W.sum(1),1) and not me.uv_layers
print(len(t),head.sum(),np.unique(tag[head]),np.unique(tag[~head]))
np.savez(w/'bound.npz',v=v,tri=t,tag=tag,W=W,normals=n,head=head,loops=loops,sharp=[e.key for e in me.edges if e.use_edge_sharp])
