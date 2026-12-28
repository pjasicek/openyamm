"""Compare silhouettes and colour changes at the actual small size in sheets.sizes."""
from PIL import Image
from export import Glb,P,names
import numpy as np
D=P/'review/stop_b'
for key,name in names.items():
    for path in [P.parents[2]/'assets_source/worlds/mm6/models'/(name.removesuffix('_astra')+'.glb'),
                 P/'ready'/(name+'.glb')]:
        g=Glb(path)
        counts=[sum(g.d['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in g.d['meshes']]
        print(path.name,path.stat().st_size,'bytes',counts)
print('level, frame px, subject, silhouette intersection/union %, RGB mean absolute change and p99 inside common area')
for title,heights in [('switch',[500,200,80]),('shade',[256,192,64])]:
    for level,h in enumerate(heights,1):
        a=np.array(Image.open(D/f'{title}_{level}.png'),dtype=float)
        w=int(h*.73)
        assert a.shape==(3*615,(w+438)*2,3)
        for i,k in enumerate(['assembled','blade','shield']):
            y=615*i+(600-h)//2
            left,right=[a[y:y+h,x:x+w] for x in [0,a.shape[1]//2]]
            l,r=[(z!=z[0,0]).any(2) for z in [left,right]]
            assert min(l.sum(),r.sum())>5
            delta=np.abs(left-right)[l&r]
            print(title,level,h,k,round(100*(l&r).sum()/(l|r).sum(),2),round(delta.mean(),2),np.percentile(delta,99).round(2))
