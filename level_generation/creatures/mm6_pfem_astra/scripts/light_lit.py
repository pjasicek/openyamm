"""Directional self-shadow test on the exported actor. Sample directly from the light."""
import json
import numpy as np
from scipy.ndimage import label,minimum_filter,maximum_filter
from light import folder,Glb,poses,posed,unit,sys
from light_views import meshdata,visible,frame,sizes

trial=folder/sys.argv[1]
g=Glb(trial/'pfem.glb')
directions=unit(np.array([[-.65,.7,1],[1,.65,.3],[.4,.8,-1],[-1,.35,-.3]]))
frames=poses+[('Death',23,0,0),('Death',35,0,0),('Dead',0,0,0)]
data={}
for l,size in enumerate(sizes,1):
    surface,shadow=[posed(g,k,frames) for k in (l,l+4)]
    tc,ts=[meshdata(g,k)[0] for k in (l,l+4)]
    hits=[]
    for body,cast in zip(surface,shadow):
        a,b,c=body[tc].transpose(1,0,2)
        n=unit(np.cross(b-a,c-a))
        for light in directions:
            rot,offset,w,h=frame(body,light,size,4)
            ix,z=visible(body@rot+offset,tc,4*w,4*h,depth=True)
            _,q=visible(cast@rot+offset,ts,4*w,4*h,depth=True)
            # Discard grazing angles and depth jumps on the receiver. Count caster edges separately.
            direct=(ix>=0)&((n@light)[ix]>.5)
            lit=direct&((maximum_filter(z,3)-minimum_filter(z,3))<.5/size*4)
            delta=np.where(lit,(z-q)*106.6034,0)
            area,_=label(delta>1)
            caster_interior=(maximum_filter(q,3)-minimum_filter(q,3))<2/size
            interior=delta[caster_interior]
            largest=np.bincount(area.ravel())[1:].max(initial=0)/16
            hits.append([int(lit.sum()),float(delta.max()),int((delta>1).sum()),float(largest),
                         float(interior.max(initial=0)),int((interior>1).sum())])
    data[l]=dict(samples=sum(h[0] for h in hits),peak_u=max(h[1] for h in hits),
        above_1u=sum(h[2] for h in hits),largest_area_px2=max(h[3] for h in hits),
        interior_peak_u=max(h[4] for h in hits),interior_above_1u=sum(h[5] for h in hits))
    print(l,data[l],flush=True)
(trial/'lit_shadow.json').write_text(json.dumps(dict(directions=directions.tolist(),poses=frames,results=data),indent=2)+'\n')
assert all(item['largest_area_px2']<1 for item in data.values())
