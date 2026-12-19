"""Reopen the packed scene. Check the maps on disk and the saved material slots, UVs and weights."""
import bpy,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P/'work/s3b/stage3.blend'))
mage=bpy.data.objects['Mage']
staff=bpy.data.objects['Ash staff']
bound=np.load(P/'work/s3a/bound.npz')
assert len(bpy.data.actions)==10 and mage.parent.name==staff.parent.name=='Astra'
assert [m.name for m in mage.data.materials]==['Mage_A','MageHead']
assert staff.data.materials[0].name=='Ash'
for ob,uv in [(mage,bound['uv']),(staff,np.load(P/'work/s3a/staff_uv.npz')['uv'])]:
    saved=np.array([i.uv[:] for i in ob.data.uv_layers.active.data]).reshape(-1,3,2)
    assert np.abs(saved-uv).max()<1e-6
assert np.array_equal(np.array([p.vertices[:] for p in mage.data.polygons]),bound['tri'])
assert np.array_equal(np.array([p.material_index for p in mage.data.polygons]),bound['head'])
assert abs(np.array([v.co[:] for v in mage.data.vertices])-bound['v']).max()<1e-6
W=bound['W']
for v in mage.data.vertices:
    weights=W[v.index]
    assert len(v.groups)<=4
    for g in v.groups:assert abs(g.weight-weights[g.group])<1e-6
for name in ['Mage_A','Mage_B','Mage_C','Mage_D','MageHead','Ash']:
    mat=bpy.data.materials[name]
    sources=set()
    for node in mat.node_tree.nodes:
        if node.type!='TEX_IMAGE':continue
        im=node.image
        assert im.packed_file and im.packed_file.data==(P/'textures'/im.name).read_bytes()
        sources.add(im.name)
    prefix={'MageHead':'pmn2_head','Ash':'pmn2_staff'}.get(name,'pmn2')
    expected={'basecolor','normal','orm'}
    if prefix=='pmn2':expected.add('region_mask')
    assert sources=={prefix+'_'+key+'.png' for key in expected}
    print(name,sorted(sources),flush=True)
print('Packed master passed')
