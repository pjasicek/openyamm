"""Keep the socket and per-corner attributes for all three rigid reductions."""
from pathlib import Path
import sys
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from build_lods import read_glb, write_glb, decimate_primitive, subset_primitive, floats, source_faces, drop_inverted_parts

doc,data=read_glb(P/'work/candidate_sword.glb')
data=bytearray(data)
base,=doc['meshes']
pr,=base['primitives']
base['extras']=dict(openyamm_lods=[1,2,3])
# Give the blade thickness weight in the collapse metric. Copy attributes from the real object.
metric=bytearray(data)
accessor=doc['accessors'][pr['attributes']['POSITION']]
offset=doc['bufferViews'][accessor['bufferView']]['byteOffset']
pos=np.frombuffer(metric,'<f4',count=accessor['count']*3,offset=offset).reshape(-1,3)
pos[pos[:,1]>.11,2]*=6
pos[pos[:,1]>.78,1]+=.15
for level,ratio in enumerate((.47,.25,.16),1):
    reduced=subset_primitive(doc,data,pr,*decimate_primitive(doc,metric,pr,ratio))
    drop_inverted_parts(doc,data,reduced)
    v=floats(doc,data,reduced['attributes']['POSITION'])
    print(level,len(source_faces(doc,data,reduced)),v.min(0),v.max(0))
    assert abs(v[:,1].max()-.785)<.001 and np.ptp(v[:,0])>.265
    doc['meshes'].append(dict(name=f'Sword_LOD{level}',primitives=[reduced]))
write_glb(P/'export/mm6_nobl_sword_astra.glb',doc,data)
