"""Add two checked UV sets to the saved rig. Keep the existing split normals and actions."""
from pathlib import Path
import bpy,json,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
target=work/'uv.blend'
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(P/'scripts'))
from frozen import layout
assert (work/'s3/orig/uv.blend').exists()
source=np.load(work/'surface.npz')
V,T,tags=source['v']/1000,source['tri'],source['tag']
rig=np.load(work/'motion.npz')
uv=np.empty((*T.shape,2),np.float32)
groups=np.full(len(T),-1)
parts=['body','head']
for k,part in enumerate(parts):
    a=layout(part)
    ix=a['which']
    assert (groups[ix]<0).all()
    groups[ix]=k
    uv[ix]=a['uv']
assert groups.min()==0 and np.isfinite(uv).all()

def open_rig(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
    me=obj.data
    assert np.array_equal([v.co[:] for v in me.vertices],V)
    assert np.array_equal([p.vertices[:] for p in me.polygons],T)
    assert np.allclose([n.vector[:] for n in me.corner_normals],source['normals'].reshape(-1,3),atol=1e-6)
    assert [g.name for g in obj.vertex_groups]==rig['names'].tolist()
    w=np.zeros_like(rig['weights'])
    for v in me.vertices:
        for g in v.groups:w[v.index,g.group]=g.weight
    assert np.allclose(w,rig['weights'],atol=1e-7)
    assert set(bpy.data.actions.keys())=={k[:-1] for k in rig.files if k.endswith('X')}
    return me

me=open_rig(work/'rig.blend')
assert not me.uv_layers
assert np.array_equal([me.materials[p.material_index].name for p in me.polygons],tags)
me.materials.clear()
for part in parts:me.materials.append(bpy.data.materials.new(part))
me.polygons.foreach_set('material_index',groups.astype('i'))
me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
labels,idx=np.unique(tags,return_inverse=True)
me['parts']=','.join(labels)
me.attributes.new('part','INT','FACE').data.foreach_set('value',idx.astype('i'))
edges={}
flat=uv.reshape(-1,2)
for loop in me.loops:
    edge=edges.setdefault(loop.edge_index,{})
    j=loop.index
    for i in [j,j-j%3+(j+1)%3]:
        v=me.loops[i].vertex_index
        p=tuple(flat[i])
        if edge.setdefault(v,p)!=p:me.edges[loop.edge_index].use_seam=True
me.update()
tmp=work/'verified_uv.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(tmp))
me=open_rig(tmp)
assert np.array_equal([p.uv[:] for p in me.uv_layers.active.data],flat)
assert np.array_equal([p.material_index for p in me.polygons],groups)
assert np.array_equal(labels[[d.value for d in me.attributes['part'].data]],tags)
tmp.rename(target)
print('Verified frozen UVs, two materials, tags, split normals, weights and all eight actions.')
