"""Preserve material mappings on reduced geometry and the engine's upper-body/look joint names."""
from pathlib import Path
import copy,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parents[2]/'tools'))
from build_actor_lods import read_glb,write_glb
d,b=read_glb(P/'work/09_lods.glb')
ext={p['material']:p['extensions'] for p in d['meshes'][0]['primitives']}
for i in d['meshes'][0]['extras']['openyamm_lods']:
    for prim in d['meshes'][i]['primitives']:prim['extensions']=copy.deepcopy(ext[prim['material']])
for n in d['nodes']:
    alias={'Bip01 Spine1':'B_Spine','Bip01 Neck':'B_Neck','Bip01 Head':'B_Head'}.get(n['name'])
    if alias:n['name']=alias
write_glb(P/'work/09_variants.glb',d,b)
