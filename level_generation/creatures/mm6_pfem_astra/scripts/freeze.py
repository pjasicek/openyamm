"""Reapply the two saved layouts to exactly the triangles, normals and weights that were gated."""
from pathlib import Path
import bpy,bmesh,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'rig.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
me=ob.data
data=np.load(work/'bound.npz')
V,T,W,tags=[data[k] for k in ('v','tri','W','tag')]
assert np.array_equal([v.co[:] for v in me.vertices],V)
assert len(me.loop_triangles)==len(T)
keys=[g.name for g in ob.vertex_groups]
assert keys==np.load(work/'motion.npz')['names'].tolist()
normals=data['normals']
sharp={e.key for e in me.edges if e.use_edge_sharp}
parts=('body','head')
uv=np.zeros((*T.shape,2),np.float32)
groups=np.full(len(T),-1)
for k,name in enumerate(parts):
    a=np.load(work/(name+'_uv.npz'))
    subset=a['which']
    assert np.array_equal(a['positions'],data['uploaded'][T[subset]]) and np.array_equal(tags[subset],a['tags'])
    assert np.array_equal(W[np.unique(T[subset])],a['weights'])
    if name=='head': assert np.array_equal(a['positions'],V[T[subset]])
    groups[subset]=k
    uv[subset]=a['uv']
assert groups.min()==0
me=bpy.data.meshes.new('PeasantF1')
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
for e in me.edges: e.use_edge_sharp=e.key in sharp
for name in parts: me.materials.append(bpy.data.materials.new(name))
for p,k in zip(me.polygons,groups):
    p.material_index=int(k)
    p.use_smooth=True
moved=(V!=data['uploaded']).any(1)[T]
fresh=np.array([n.vector[:] for n in me.corner_normals]).reshape(-1,3,3)
normals[moved]=fresh[moved]
# Continue the forehead plane through the glabella. Keep the nose, lids and brow hairs.
x,y,z=V[T].transpose(2,0,1)*1000
fade=np.clip((z-1533)/10,0,1)*np.clip((1581-z)/20,0,1)*np.clip((32-abs(x))/14,0,1)
fade*=np.clip((-y-74)/10,0,1)*np.isin(T,np.unique(T[tags=='Face']))
plane=np.stack([x/83,-np.ones_like(x),np.clip((z-1555)/49,-.47,.04)],2)
normals+=.78*fade[:,:,None]*(plane-normals)
normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
me.normals_split_custom_set(normals.reshape(-1,3).tolist())
err=np.linalg.norm(normals.reshape(-1,3)-np.array([n.vector[:] for n in me.corner_normals]),axis=-1)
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
