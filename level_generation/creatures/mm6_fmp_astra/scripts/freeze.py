"""Reapply the two saved layouts to exactly the triangles, normals and weights that were gated."""
from pathlib import Path
import bpy,bmesh,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
me=ob.data
data=np.load(work/'bound.npz')
V,T,W,tags=[data[k] for k in ('v','tri','W','tag')]
assert np.array_equal([v.co[:] for v in me.vertices],V)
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
normals=data['normals']
sharp=set(map(tuple,data['sharp']))
# The accepted quads can straddle chart borders. Keep their exact evaluated diagonals.
me=bpy.data.meshes.new('PeasantF2')
ob.data=me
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
target=normals.reshape(-1,3)
# Preserve small authored normal splits too. Blender can otherwise average nearly parallel fans.
fans={}
for t,ns in zip(T,normals):
    for i in range(3):
        a,b=sorted([i,(i+1)%3],key=lambda j:t[j])
        key=(t[a],t[b])
        n=ns[[a,b]]
        if np.max(abs(fans.setdefault(key,n)-n))>1.e-5: sharp.add(key)
for e in me.edges: e.use_edge_sharp=e.key in sharp
me.normals_split_custom_set(target.tolist())
err=np.linalg.norm(target-np.array([n.vector[:] for n in me.corner_normals]),axis=-1)
if err.max()>.002:
    # Very narrow fans can put the custom normal close to the pole of Blender's encoding.
    split=set(T.ravel()[err>.002])
    print('isolate normal fans',split,target[err>.002])
    for e in me.edges:
        if split.intersection(e.key): e.use_edge_sharp=True
    me.update()
    me.normals_split_custom_set(target.tolist())
    err=np.linalg.norm(target-np.array([n.vector[:] for n in me.corner_normals]),axis=-1)
print('NORMAL',err.max(),np.count_nonzero(err>.002))
# Blender's custom normals are quantised. Require agreement within 0.15 degrees.
assert err.max()<2*np.sin(np.deg2rad(.15)/2),(err.max(),T.ravel()[err.argmax()])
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
bpy.ops.wm.save_as_mainfile(filepath=str(work/'uv.blend'))
# Isolate bake targets in a temporary scene while keeping the other half to cast contact shadows.
for i,name in enumerate(parts):
    mesh=me.copy()
    mesh.materials.clear()
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=i],context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert len(mesh.polygons)==int(sum(groups==i)) and mesh.uv_layers.active
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    assert obj.name==name
bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=str(work/'bake.blend'))
