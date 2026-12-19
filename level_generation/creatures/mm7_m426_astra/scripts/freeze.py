"""Reapply the two saved layouts to exactly the triangles, normals and weights that were gated."""
from pathlib import Path
import bpy,bmesh,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
data=np.load(work/'bound.npz')
V,T,W,tags=[data[k] for k in ('v','tri','W','tag')]
keys=data['names'].tolist()
normals=data['normals']
parts=('body','head')
uv=np.zeros((*T.shape,2),np.float32)
groups=np.full(len(T),-1)
for k,name in enumerate(parts):
    a=np.load(work/(name+'_uv.npz'))
    subset=a['which']
    assert np.array_equal(a['positions'],V[T[subset]]) and np.array_equal(tags[subset],a['tags'])
    assert np.array_equal(W[np.unique(T[subset])],a['weights'])
    if name=='head': assert np.array_equal(a['positions'],V[T[subset]])
    groups[subset]=k
    uv[subset]=a['uv']
assert groups.min()==0
me=bpy.data.meshes.new('Warlock')
ob=bpy.data.objects.new('Warlock',me)
bpy.context.collection.objects.link(ob)
me.from_pydata(V.tolist(),[],T.tolist())
me.update()
assert not me.validate()
ob.vertex_groups.clear()
for k,w in zip(keys,W.T):
    g=ob.vertex_groups.new(name=k)
    for i in np.flatnonzero(w): g.add([int(i)],float(w[i]),'REPLACE')
for v in me.vertices:
    assert all(v.groups[i].weight==W[v.index,v.groups[i].group] for i in range(len(v.groups)))
    assert np.count_nonzero(W[v.index])==len(v.groups)
for name in parts: me.materials.append(bpy.data.materials.new(name))
for p,k in zip(me.polygons,groups):
    p.material_index=int(k)
    p.use_smooth=True
# At the tiny central chain fan the area-weighted vertex normal cancels.
missing=np.linalg.norm(normals,axis=-1)<.01
assert np.all(tags[missing.any(1)]=='Chain')
normals[missing]=np.array([p.normal[:] for p in me.polygons])[np.where(missing)[0]]
previous={}
for e in me.edges:previous[e.key]={}
for loop in me.loops:
    e=me.edges[loop.edge_index]
    for j in (loop.index,loop.index-loop.index%3+(loop.index+1)%3):
        v=me.loops[j].vertex_index
        normal=normals.reshape(-1,3)[j]
        if np.linalg.norm(previous[e.key].setdefault(v,normal)-normal)>1e-4:e.use_edge_sharp=True
me.normals_split_custom_set(normals.reshape(-1,3).tolist())
err=np.linalg.norm(normals.reshape(-1,3)-np.array([n.vector[:] for n in me.corner_normals]),axis=-1)
# Blender's custom normals are quantised. Record the worst quantisation error, including at the split hair edges.
print('maximum normal deviation in degrees:',np.rad2deg(2*np.arcsin(err.max()/2)),tags[err.argmax()//3])
assert err.max()<2*np.sin(np.deg2rad(.6)/2),(err.max(),T.ravel()[err.argmax()])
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
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'uv.blend'))
