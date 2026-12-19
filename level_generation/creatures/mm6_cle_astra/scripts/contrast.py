"""Compare the packed Stage 3 albedo and current albedo with identical masks, pose and exposure."""
import daylight as d
from scipy.ndimage import gaussian_filter, distance_transform_edt
import numpy as np
from PIL import Image
import json
orig=d.sample
def s3(g,ref,uv):
    info=g.json['images'][g.json['textures'][ref['index']]['source']]
    if info.get('name')!='cle_basecolor':return orig(g,ref,uv)
    im=np.asarray(Image.open(d.work/'s3_packed.png'))
    coord=(uv*im.shape[1::-1]-.5).T[::-1]
    return np.stack([d.map_coordinates(c,coord,order=1,mode='nearest') for c in im.transpose(2,0,1)],1)/255.
gain=json.loads((d.out/'light.json').read_text())['gain']
report={}
for back in (False,True):
    points=[]
    for f in (s3,orig):
        d.sample=f
        a,xyz,mask,keep=d.draw(d.P/'export/mm6_cle.glb',back=back)
        x,y,z=xyz.transpose(2,0,1)
        m=(y>.16)&(y<1.10)&(mask[:,:,1]>.99) if back else (y>.3)&(y<.81)&(mask[:,:,0]>.99)
        # Match the hue and geometry in both measurements, measure the full width.
        l=d.display(a[1],gain)@d.LUMA
        # Filter within the garment to keep the silhouette and bindings out of the samples.
        field=distance_transform_edt(m)*1760/len(l)
        val=gaussian_filter(l,3)
        # Exclude seams, silhouette and belt edges up to a 30 mm margin.
        values=[l[m],val[field>30]]
        points.append(np.array([v.std()/v.mean() for v in values]))
    report['cloak' if back else 'skirt']=dict(s3=points[0].tolist(),s4=points[1].tolist(),gain_pct=(100*(points[1]/points[0]-1)).tolist())
print(report)
assert min(min(row['gain_pct']) for row in report.values())>0
(d.out/'contrast.json').write_text(json.dumps(dict(metrics=['all','folds_30mm_margin'],**report),indent=2)+'\n')
