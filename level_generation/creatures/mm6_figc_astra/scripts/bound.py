from pathlib import Path
import bpy,numpy as np
work=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'rig.blend'))
ob=bpy.data.objects['FighterChain']
me=ob.data
m=np.load(work/'motion.npz')
V=np.array([v.co[:] for v in me.vertices])
T=np.array([t.vertices[:] for t in me.loop_triangles])
tags=np.array([me.materials[t.material_index].name for t in me.loop_triangles])
W=np.zeros_like(m['weights'])
for v in me.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
assert np.array_equal(T,m['tri']) and np.max(np.abs(V*1000-m['v']))<.001
assert np.allclose(W,m['weights']) and np.array_equal(tags,np.load(work/'surface.npz')['tags'])
normals=np.array([n.vector[:] for n in me.corner_normals])[[list(t.loops) for t in me.loop_triangles]]
np.savez(work/'bound.npz',v=V,tri=T,W=W,tag=tags,normals=normals,sharp=[e.key for e in me.edges if e.use_edge_sharp])
