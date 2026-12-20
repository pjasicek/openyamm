"""Attach final UVs to the exact measured triangles, preserving split normals and all eight actions."""
from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve().parents[1]
w=P/'work'
assert not (w/'uv.blend').exists()
bpy.ops.wm.open_mainfile(filepath=str(w/'stage2.blend'))
bpy.context.preferences.filepaths.save_version=0
ob=bpy.data.objects['M342']
src=np.load(w/'surface.npz')
V=np.array([v.co[:] for v in ob.data.vertices])
T=src['tri']
tags=src['tags']
old=np.load(w/'s2b/work/surface.npz')
assert np.array_equal(old['tri'],[t.vertices[:] for t in ob.data.loop_triangles])
change=(src['v']!=old['v']).any(1)
V[change]=src['v'][change]/1000
W=np.load(w/'motion.npz')['weights']
def weights(ob):
    a=np.zeros_like(W)
    for vertex in ob.data.vertices:
        for g in vertex.groups:a[vertex.index,g.group]=g.weight
    return a
assert np.allclose(weights(ob),W)
uv=np.zeros((*T.shape,2),'f')
part=np.full(len(T),-1)
for k,name in enumerate(('body','head')):
    u=np.load(w/f'{name}_uv.npz')
    ix=u['which']
    assert np.max(abs(V[T[ix]]-u['positions']))<2e-7 and np.array_equal(tags[ix],u['tags'])
    assert np.allclose(W[np.unique(T[ix])],u['weights'])
    part[ix]=k
    uv[ix]=u['uv']
assert (part>=0).all()
def apply(me,layout,ns):
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',layout.astype('f').ravel())
    links={}
    for p in me.polygons:
        p.use_smooth=True
        for j,k in enumerate(p.vertices):
            other=(j+1)%3
            e=me.edges[me.loops[p.loop_start+j].edge_index]
            entry=links.setdefault(e.index,{})
            for l in (j,other):
                u=layout[p.index,l]
                n=ns[p.index,l]
                v,m=entry.setdefault(p.vertices[l],(u,n))
                if not np.array_equal(u,v):e.use_seam=True
                if not np.array_equal(n,m):e.use_edge_sharp=True
    me.update()
    me.normals_split_custom_set(ns.reshape(-1,3).tolist())
    out=np.array([c.vector[:] for c in me.corner_normals]).reshape(ns.shape)
    # Blender snaps nearly aligned custom normals to a triangle fan's average.
    # Split the affected fans so the sleeve keeps its original quad shading.
    split=np.where(np.linalg.norm(ns-out,axis=2)>.003)[0]
    if len(split):
        for f in np.unique(split):
            for loop in me.polygons[int(f)].loop_indices:me.edges[me.loops[loop].edge_index].use_edge_sharp=True
        me.update()
        me.normals_split_custom_set(ns.reshape(-1,3).tolist())
        out=np.array([c.vector[:] for c in me.corner_normals]).reshape(ns.shape)
    assert np.isfinite(out).all()
    return out


# Some PartUV cuts cross a quad diagonal. Preserve that diagonal explicitly.
me=bpy.data.meshes.new('VillageWoman')
me.from_pydata(V.tolist(),[],T.tolist())
me.update()
names=[g.name for g in ob.vertex_groups]
ob.data=me
for name in names:ob.vertex_groups.new(name=name)
for i,values in enumerate(W):
    for j in np.flatnonzero(values):
        ob.vertex_groups[j].add([i],float(values[j]),'REPLACE')
assert np.allclose(weights(ob),W)
for name in ['VillageWoman','VillageWomanHead']:
    me.materials.append(bpy.data.materials.new(name))
me.polygons.foreach_set('material_index',part.astype('i'))
names,ids=np.unique(tags,return_inverse=True)
me['parts']=','.join(names)
me.attributes.new('part','INT','FACE').data.foreach_set('value',ids.astype('i'))
N=apply(me,uv,src['normals'])
angle=np.degrees(np.arccos(np.clip((N*src['normals']).sum(-1),-1,1)))
print('Normal error (degrees)',np.percentile(angle,[50,90,99,100]),np.unravel_index(angle.argmax(),angle.shape))
assert angle.max()<.25 and np.percentile(angle,99)<.04
assert len(bpy.data.actions)==8 and len(T)==11996
before=np.load(w/'s2b/work/bound.npz')
body=~before['head']
assert np.array_equal(W,before['W']) and np.array_equal(body,part==0)
assert np.array_equal(V[np.unique(T[body])],before['v'][np.unique(T[body])])
for key,values in [('uv',uv),('tri',T),('tag',tags),('normals',N)]:
    assert np.array_equal(values[body],before[key][body]),key
np.savez(w/'bound.npz',v=V,tri=T,tag=tags,W=W,normals=N,uv=uv,head=part==1)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'uv.blend'))
bpy.ops.wm.read_factory_settings(use_empty=True)
for k,name in enumerate(('body','head')):
    m=bpy.data.meshes.new(name)
    idx,t=np.unique(T[part==k],return_inverse=True)
    v,t,layout,n=V[idx],t.reshape(-1,3),uv[part==k],N[part==k]
    m.from_pydata(v.tolist(),[],t.tolist())
    m.update()
    assert not m.validate()
    apply(m,layout,n)
    obj=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'bake.blend'))
