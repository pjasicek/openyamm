"""Audit both assets, including a static attachment without a skin array."""
from pathlib import Path
import shutil,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from verify_far_only import mesh_key,read_glb
from repair import scores,passes
w=P/'work/s4'
out=P/'review/lods'
staff='mm6_pmn2_staff_astra'
a,ab=read_glb(w/'Staff_lods.glb')
b,bb=read_glb(P/'export'/(staff+'.glb'))
assert a['nodes']==b['nodes'] and 'skins' not in b
for i in [0,1]:
    assert mesh_key(a,ab,a['meshes'][i])==mesh_key(b,bb,b['meshes'][i])
table=scores(w/'audit')
print(table)
shutil.copyfile(w/'audit/scores.tsv',out/'scores.tsv')
for model in (P.name,staff):
    for image in (w/'audit'/model).glob('lod*.png'):
        shutil.copyfile(image,out/(('staff_' if model==staff else '')+image.name))
    assert all(passes(table[model,l],l,table[model,1]) for l in [2,3]),model
