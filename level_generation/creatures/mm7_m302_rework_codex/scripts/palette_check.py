"""Measure the cloth and beard in the same MM7 cohort camera at LOD0, 2 and 3."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
folder=P/'review/game/candidate/mm7'
shots=json.loads((folder/'receipt.json').read_text())['shots']
def sample(stem,x):
    im=np.asarray(Image.open(folder/next(f for f in shots if f.endswith(stem+'.png'))).convert('RGB'))
    h,w=im.shape[:2];col=round(x*w)
    return np.array([np.median(im[round(y*h)-4:round(y*h)+5,col-4:col+5],axis=(0,1)) for y in (.548,.646)])
out={}
for group in 'abc':
    xs=[.387 if group=='a' else .335,.5,.665]
    reference=np.array([sample('cohort_'+group,x) for x in xs])
    for lod in (2,3):
        far=np.array([sample(f'far_{group}_{lod}',x) for x in xs])
        dist=np.linalg.norm((far[:,None]-reference).reshape(3,3,6),axis=2)
        out[f'{group}_lod{lod}']=dict(near_cap_beard_rgb=reference.tolist(),far_cap_beard_rgb=far.tolist(),
            closest_near_palette=(dist.argmin(1)+1).tolist(),distance_rgb=np.round(dist,2).tolist())
(P/'review/palette_samples.json').write_text(json.dumps(out,indent=2))
for k,v in out.items():print(k,v['closest_near_palette'])
# The magnified B2 patches use the same camera across all three privately cooked versions.
comparison={}
for version in ['original','v1','candidate']:
    folder=P/'review/game'/version/'mm7';values={}
    for level in (0,2,3):
        file=next(folder.glob('*-lod_'+str(level)+'.png'))
        rgb=np.asarray(Image.open(file).convert('RGB'));h,w=rgb.shape[:2]
        values[level]={}
        for field,y in [('cap',.567),('beard',.715)]:
            v=rgb[round(y*h)-6:round(y*h)+7,w//2-6:w//2+7]
            values[level][field]=np.median(v,axis=(0,1)).tolist()
    comparison[version]=values
out['same_camera_b2']=comparison
(P/'review/palette_samples.json').write_text(json.dumps(out,indent=2))
