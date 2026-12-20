"""Pre-install model, Standing frame 0, using the four stage 5 cameras."""
import sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'scripts'),str(P.parent/'mm7_m274_texpass_claude/scripts')]
from company import Glb,actor
from paint_view import View
from review import sheet
from viewer_variants import image,bake

g=Glb(P/'work/s6/backup/mm7_m372.glb')
assert (P/'work/before_install/mm7_m372.glb').read_bytes()==(P/'work/s6/backup/mm7_m372.glb').read_bytes()
v,t,n=actor('installed')
p,=g.json['meshes'][0]['primitives']
uv=g.accessor(p['attributes']['TEXCOORD_0'])[t]
material=g.json['materials'][p['material']]
base=image(g.json,g.bin,material['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB')
mask=image(g.json,g.bin,material['extras']['openyamm_region_mask']['index']).convert('RGBA')
rgb=bake(base,mask,material['extras']['openyamm_region_ramps'])
group=np.zeros(len(t),int)
views=[]
for angle in (0,180,-90,90):
    view=View(508,956,.49,3800,[0,0,855],angle,pose=v,T=t,normal=n,uv=uv,group=group,tags=group,V=v)
    views.append(view.render({'body':rgb,'head':rgb}))
sheet('s6/old_standing',views,4,['Pre-install   /   '+k for k in ('Front','Back','Right','Left')])
