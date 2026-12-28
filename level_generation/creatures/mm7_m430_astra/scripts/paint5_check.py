"""Sample the embedded knife textures and compute the three switch statistics from the comparison log."""
from pose import *
from surface_view import pixels
from bake import lookup
import re
assert final
blade=knife.j['meshes'][0]['primitives'][0]
m=knife.j['materials'][blade['material']]['pbrMetallicRoughness']
base=pixels(knife,m['baseColorTexture']['index'])
orm=pixels(knife,m['metallicRoughnessTexture']['index'])
f=knife.acc(blade['indices']).reshape(-1,3)
uv=knife.acc(blade['attributes']['TEXCOORD_0'])
y,x,i,_=lookup(uv[f],len(base))
rgb=base[y,x].astype(float)
spec,rough,metal=orm[y,x].T
k=(rgb[:,0]>85)&(rgb[:,1]<34)&(rgb[:,2]<35)
# Separate the dried edges from highlights smoother than the surrounding scratched steel (113).
for title,mask in [('dry',k&(rough>=150)),('wet',k&(rough<=100))]:
    assert mask.sum()>500
    mid=np.median(rgb[mask],0)
    if title=='wet':
        assert 153<mid[0]<177 and np.median(spec[mask])>172
    else:
        assert 110<mid[0]<130 and np.median(spec[mask])<130
    print(title,mask.sum(),'texels, median RGB',np.median(rgb[mask],0),'specular',np.median(spec[mask]),'roughness',np.median(rough[mask]))
print('blood RGB p05,p95',np.percentile(rgb[k],[5,95],axis=0))
for root in [P/'review/stopB/final',B]:
    rows=(root/'diff.txt').read_text().splitlines()
    print(root)
    for level in range(4):
        values=np.array([[np.fromstring(chunk,sep=' ') for chunk in re.findall(r'\[([^]]+)\]',line)]
                         for line in rows if line.startswith(str(level)+' ')])
        assert len(values)==8
        print(level,'old/new, prior step, candidate step',values.mean(0).round(4))
        if level:print('step over 110% of installed',sum(values[:,2,0]>values[:,1,0]*1.1),'of',len(values))
