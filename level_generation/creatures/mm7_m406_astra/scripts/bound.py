from pathlib import Path
import bpy, numpy as np, json
w=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'stage2.blend'))
ob=bpy.data.objects['M406']
me=ob.data
d=np.load(w/'motion.npz')
V=np.array([v.co[:] for v in me.vertices])
T=np.array([t.vertices[:] for t in me.loop_triangles])
tag=np.array([me.materials[t.material_index].name for t in me.loop_triangles])
n=np.array([c.vector[:] for c in me.corner_normals])[[t.loops[:] for t in me.loop_triangles]]
W=np.zeros_like(d['weights'])
for v in me.vertices:
    for m in v.groups: W[v.index,m.group]=m.weight
old=np.load(w/'s2/motion.npz')
assert np.max(abs(W-d['weights']))<1e-6 and np.max(abs(V-d['bind']))<1e-6
assert np.array_equal(T,np.load(w/'surface.npz')['tri'])
for k in old:
    if k=='names' or k=='bind' or k.startswith('Attack'):continue
    assert np.allclose(old[k],d[k],atol=1e-7),k
start=json.loads((w/'mesh.json').read_text())['head_end']
assert np.allclose(V[start:],old['bind'][start:],atol=1e-7)
print('preserved all nine actions, weights and body',start)
np.savez(w/'bound.npz',v=V,tri=T,tag=tag,W=W,normals=n,sharp=[e.key for e in me.edges if e.use_edge_sharp],head=T.max(1)<start)
