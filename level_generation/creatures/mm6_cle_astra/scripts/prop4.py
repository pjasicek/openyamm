"""Static staff retains its grip origin, ring centre and three named skins at every distance."""
from pathlib import Path
import sys,numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'lod_repair_claude/scripts'),str(P.parent/'claude_shared')]
import build_lods as lod
from region_variants import _compact
doc,buf=lod.read_glb(P/'work/staff_paint.glb')
assert doc['nodes']==[{'name':'Staff','mesh':0}] or (len(doc['nodes'])==1 and doc['nodes'][0]['name']=='Staff')
buf=bytearray(buf)
mesh,=doc['meshes']
mesh.update(name='Staff',extras={'openyamm_lods':[1,2,3]})
mat,=doc['materials']
del mat['extensions'],mat['doubleSided']
mat['extras']=dict(openyamm_specular_mask=True,openyamm_specular=1.)
mat['pbrMetallicRoughness'].update(metallicFactor=1,roughnessFactor=1)
ext='KHR_materials_variants'
doc['extensionsUsed']=[ext]
doc['extensions']={ext:dict(variants=[dict(name='cle_'+k) for k in 'abc'])}
prim,=mesh['primitives']
prim['extensions']={ext:dict(mappings=[dict(material=0,variants=[0,1,2])])}
for i,ratio in enumerate((.56,.33,.21),1):
    p=lod.subset_primitive(doc,buf,prim,*lod.decimate_primitive(doc,buf,prim,ratio))
    p['extensions']=prim['extensions']
    doc['meshes'].append(dict(name=f'Staff_LOD{i}',primitives=[p]))
    v=lod.floats(doc,buf,p['attributes']['POSITION'])
    print(i,v.min(0),v.max(0),len(lod.source_faces(doc,buf,p)),flush=True)
    assert abs(v[:,1].min()+1.082)<.005 and abs(v[:,1].max()-.520)<.004
doc,buf=_compact(doc,buf)
out=P/'export'
out.mkdir(exist_ok=True)
assert len(doc['images'])==3
lod.write_glb(out/'mm6_cle_staff_astra.glb',doc,buf)
# A single-mesh copy per distance for GLTFLoader, which does not select OpenYAMM LODs.
import copy
for i in range(4):
    piece=copy.deepcopy(doc)
    piece['meshes']=[piece['meshes'][i]]
    piece['meshes'][0].pop('extras',None)
    x,y=_compact(piece,bytearray(buf))
    lod.write_glb(P/f'work/staff_lod{i}.glb',x,y)
