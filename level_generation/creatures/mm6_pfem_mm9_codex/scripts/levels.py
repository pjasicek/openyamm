"""Rebuild all four colour and shadow levels from the new near mesh and reproject its two distant texture sets."""
from surface import *
import subprocess,copy,os
root=P.parents[2]
sys.path.insert(0,str(root/'tools'))
from build_actor_lods import read_glb,write_glb,merge_shadow
from normal_map_convention import convert
from prepare_actor_glb import MESHY_FLIP
near=P/'work/near.glb';renderdir=P/'work/lods';renderdir.mkdir(exist_ok=True)
converted=renderdir/'near.glb'
print('Normals',convert(near,converted,threshold=MESHY_FLIP),flush=True)
d,b=read_glb(converted);b=bytearray(b);m=d['meshes'][0];m['extras']={'openyamm_lods':[1,2,3],'openyamm_shadow_lods':[4,5,6,7]}
for i in [1,2,3]:d['meshes'].append({'name':f'PeasantF1_LOD{i}','primitives':[]})
shadow=merge_shadow(d,b,m);shadow['primitives'][0]['extensions']=copy.deepcopy(m['primitives'][0]['extensions']);d['meshes'].append(shadow)
for i in [1,2,3]:d['meshes'].append({'name':f'PeasantF1_LOD{i}_Shadow','primitives':[]})
template=renderdir/'slots.glb';write_glb(template,d,bytes(b))
shared=P.parent/'claude_shared';scripts=P.parent/'lod_repair_claude/scripts'
py=shared/'meshlab_venv/bin/python';built=renderdir/'levels.glb'
env={**os.environ,'PYTHONPATH':str(next((shared/'xatlas_venv/lib').glob('python*/site-packages')))}
for cmd in [[py,scripts/'build_lods.py',template,'PeasantF1',built,'1:0.52,2:0.23,3:0.09'],
            [py,scripts/'unwrap_lods.py',built,'PeasantF1',renderdir,'2:512,3:256'],
            [py,scripts/'transfer_textures.py',built,'PeasantF1',renderdir,'2,3'],
            [py,scripts/'apply_bake.py',built,'PeasantF1',renderdir,P/'export/mm6_pfem.glb','2,3']]:
    subprocess.run(cmd,check=True,env=env)
