"""Reapply the two saved layouts to exactly the triangles, normals and weights that were gated."""
from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
me=ob.data
data=np.load(work/'surface.npz')
V,T,tags=[data[k] for k in ('v','tri','tag')]
W=np.load(work/'motion.npz')['weights']
assert np.array_equal([v.co[:] for v in me.vertices],V.astype('f'))
assert np.array_equal([p.vertices[:] for p in me.polygons],T)
assert len(me.loop_triangles)==len(T)
keys=[g.name for g in ob.vertex_groups]
assert keys==np.load(work/'motion.npz')['names'].tolist()
parts=('body','head')
uv=np.zeros((*T.shape,2),np.float32)
groups=np.full(len(T),-1)
for k,name in enumerate(parts):
    a=np.load(work/(name+'_uv.npz'))
    subset=a['which']
    assert np.array_equal(a['positions'],V[T[subset]]) and np.array_equal(tags[subset],a['tags'])
    assert np.array_equal(W[np.unique(T[subset])],a['weights'])
    groups[subset]=k
    uv[subset]=a['uv']
assert groups.min()==0
assert len(bpy.data.actions)==9 and len(keys)==110
me.materials.clear()
for name in parts: me.materials.append(bpy.data.materials.new(name))
for p,k in zip(me.polygons,groups):p.material_index=int(k)
layer=me.uv_layers.new(name='UVMap')
layer.data.foreach_set('uv',uv.ravel())
labels,idx=np.unique(tags,return_inverse=True)
me['parts']=','.join(labels)
me.attributes.new('part','INT','FACE').data.foreach_set('value',idx.astype('i'))
# Mark UV cuts in the editor too.
edges={}
for loop in me.loops:
    edge=edges.setdefault(loop.edge_index,{})
    j=loop.index
    for i in (j,j-j%3+(j+1)%3):
        v=me.loops[i].vertex_index
        p=tuple(uv.reshape(-1,2)[i])
        if edge.setdefault(v,p)!=p: me.edges[loop.edge_index].use_seam=True
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(work/'stage3_unpainted.blend'))
