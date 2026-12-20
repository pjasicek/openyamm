"""Apply the gated UVs to the saved rig without rebuilding any triangles or split normals."""
from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve().parents[1]
w=P/'work'
assert not (w/'uv.blend').exists() and not (P/'requests').exists()
bpy.ops.wm.open_mainfile(filepath=str(w/'stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
d=np.load(w/'bound.npz')
ob=bpy.data.objects['Mep']
me=ob.data
T=d['tri']
assert len(bpy.data.actions)==12 and not me.uv_layers
assert np.array_equal(T,[p.vertices[:] for p in me.polygons])
assert np.array_equal(d['v'],[v.co[:] for v in me.vertices])
W=np.zeros_like(d['W'])
for v in me.vertices:
    for m in v.groups:W[v.index,m.group]=m.weight
assert np.array_equal(W,d['W'])
uv=np.zeros((*T.shape,2),'f')
me.materials.clear()
for k,name in enumerate(('body','head')):
    a=np.load(w/f'{name}_uv.npz')
    ix=a['which']
    assert np.array_equal(ix,np.flatnonzero(d['head']==k))
    assert np.array_equal(a['positions'],d['v'][T[ix]])
    assert np.array_equal(a['weights'],W[np.unique(T[ix])])
    uv[ix]=a['uv']
    me.materials.append(bpy.data.materials.new(name))
me.polygons.foreach_set('material_index',d['head'].astype('i'))
names,ids=np.unique(d['tag'],return_inverse=True)
me['parts']=','.join(names)
me.attributes.new('part','INT','FACE').data.foreach_set('value',ids.astype('i'))
me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
edges={}
for p in me.polygons:
    for j,k in enumerate(p.vertices):
        e=me.edges[me.loops[p.loop_start+j].edge_index]
        edge=edges.setdefault(e.index,{})
        for i in [j,(j+1)%3]:
            u=tuple(uv[p.index,i])
            if edge.setdefault(p.vertices[i],u)!=u:e.use_seam=True
me.update()
assert np.array_equal(d['normals'].reshape(-1,3),[n.vector[:] for n in me.corner_normals])
bpy.ops.wm.save_as_mainfile(filepath=str(w/'uv.blend'))
