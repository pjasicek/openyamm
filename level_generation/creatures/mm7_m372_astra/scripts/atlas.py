"""Run once per texture set on the final bind. The upload is a static, neutral Blender export."""
from pathlib import Path
import bpy,sys,json,tempfile
import numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(work)
target=sys.argv[sys.argv.index('--')+1]
locked=(P/'review/s3/freeze.json').is_file()
assert target in ('head','body') and (locked or not (work/'uv.blend').exists())
size=2048 if target=='body' else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(work/'surface.npz')
V,T,tag=d['v']/1000,d['tri'],d['tag']
rig=np.load(work/'motion.npz')
keys,W=rig['names'].tolist(),rig['weights']
sec=json.loads((work/'sections.json').read_text())
rim=np.concatenate(sec['hood'][:2])
head=(T.max(1)<sec['head'])|(tag=='Bead')|((tag=='Gold')&(V[T,2].min(1)>1.44))|np.isin(T,rim).all(1)
assert np.all(W[T[head],keys.index('B_Head')]==1) and np.isin(rim,T[head]).all()
def make(part):
    which=np.where(head==(part=='head'))[0]
    idx,t=np.unique(T[which],return_inverse=True)
    t=t.reshape(-1,3)
    me=bpy.data.meshes.new(part)
    me.from_pydata(V[idx].tolist(),[],t.tolist())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,w in zip(keys,W[idx].T):
        group=obj.vertex_groups.new(name=k)
        for i in np.flatnonzero(w): group.add([int(i)],float(w[i]),'REPLACE')
    return obj,which,idx,t
other=make('head' if target=='body' else 'body')[0]
obj,which,idx,t=make(target)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
if locked:
    sys.path.insert(0,str(P/'scripts'))
    from frozen import layout
    a=layout(target)
    assert np.array_equal(which,a['which'])
    me=obj.data
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',a['uv'].astype('f').ravel())
    assert np.array_equal(np.array([pt.uv[:] for pt in me.uv_layers.active.data]),a['uv'].reshape(-1,2))
else:
    if target=='head':
        face=np.unique(T[np.isin(tag,['Face','Lip','Nostril'])])
        obj.vertex_groups.new(name='Portrait').add(np.flatnonzero(np.isin(idx,face)).tolist(),1.,'REPLACE')
    report=uv_atlas.unwrap(obj,size=size,vis_objects=[other],group_factors={'Portrait':1.45},weld=0)
    print('LAYOUT',report,flush=True)
    (P/f'review/s3/{target}_pack.json').write_text(json.dumps(report,indent=2))
    assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
    me=obj.data
    assert np.array_equal([p.vertices[:] for p in me.polygons],t)
    assert np.allclose([v.co[:] for v in me.vertices],V[idx],atol=1e-8)
    uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    np.savez(work/f'{target}_uv.npz',uv=uv,which=which,positions=V[T[which]],tags=tag[which],weights=W[idx])

bpy.data.objects.remove(other,do_unlink=True)
obj.vertex_groups.clear()
for p in me.polygons:p.use_smooth=True
me.normals_split_custom_set(d['normals'][which].reshape(-1,3).tolist())
mat=bpy.data.materials.new(target)
me.materials.append(mat)
mat.use_nodes=True
tree=mat.node_tree
tex=tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.new(target,size,size)
tex.image.generated_color=(.62,.62,.62,1)
tex.image.pack()
tree.links.new(tex.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
(P/'requests').mkdir(exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(P/f'requests/{target}.glb'),export_format='GLB',
                          export_animations=False,export_skins=False,use_selection=True)
