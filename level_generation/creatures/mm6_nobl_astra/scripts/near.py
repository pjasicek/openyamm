"""Preserve cape seams and socket silhouettes on the first switch."""
from pathlib import Path
import numpy as np
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parents[2]/'tools'))
from build_actor_lods import generate, read_glb, write_glb

w=P/'work'
d=np.load(w/'bound.npz')
pins=np.unique(d['tri'][np.isin(d['tag'],['Cape','Mantle','Panel','Cord','Moustache'])])
generate(w/'lod0.glb',w/'lods.glb','Swordsman',ratios=(.422,.24,.14),
         max_influences=4,protected_points=d['v'][pins])
doc,binary=read_glb(w/'lods.glb')
base=doc['meshes'][0]
ext={pr['material']:pr['extensions'] for pr in base['primitives']}
for i in base['extras']['openyamm_lods']+base['extras']['openyamm_shadow_lods']:
    for pr in doc['meshes'][i]['primitives']:
        pr['extensions']=ext[pr['material']]
assert [pr['material'] for pr in doc['meshes'][1]['primitives']]==[0,3]
write_glb(w/'lods.glb',doc,binary)
