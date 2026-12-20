"""Add the two approved UV layers as one UV set on separate slots without changing the bind."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
w=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'original_s2/m322_astra.blend'))
bpy.context.preferences.filepaths.save_version=0
ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
me=ob.data
d=np.load(w/'motion.npz')
assert np.max(abs(np.array([v.co[:] for v in me.vertices])-d['v']))<1.e-7
assert np.array_equal([p.vertices[:] for p in me.polygons],d['tri'])
me.materials.clear()
uv=np.zeros((len(me.loops)//3,3,2),'f')
slots=np.full(len(uv),-1,'i')
for i,name in enumerate(('body','head')):
    entry=json.loads((P/f'review/s3/{name}_before.json').read_text())
    assert entry['file_sha256']==hashlib.sha256((w/f'{name}.glb').read_bytes()).hexdigest()
    assert json.loads((P/f'review/s3/{name}_gap.json').read_text())['overlap_px2']<1.e-5
    a=np.load(w/f'{name}_uv.npz')
    me.materials.append(bpy.data.materials.new(name))
    uv[a['which']]=a['uv']
    slots[a['which']]=i
assert slots.min()==0
me.polygons.foreach_set('material_index',slots)
layer=me.uv_layers.new(name='UVMap')
layer.data.foreach_set('uv',uv.ravel())
labels,idx=np.unique(d['tag'],return_inverse=True)
me['parts']=','.join(labels)
me.attributes.new('part','INT','FACE').data.foreach_set('value',idx.astype('i'))
edges={}
for loop in me.loops:
    edge=edges.setdefault(loop.edge_index,{})
    j=loop.index
    for i in (j,j-j%3+(j+1)%3):
        v=me.loops[i].vertex_index
        p=tuple(uv.reshape(-1,2)[i])
        if edge.setdefault(v,p)!=p: me.edges[loop.edge_index].use_seam=True
me.update()
bpy.ops.wm.save_as_mainfile(filepath=str(w/'uv.blend'))
