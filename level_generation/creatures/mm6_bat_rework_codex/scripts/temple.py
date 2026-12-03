from common import P
import json,numpy as np
from shapely import Polygon,Point,STRtree
fac=[];poly=[]
for f in json.loads((P/'work/temple.json').read_text())['faces']:
    q=np.array(f['points']);n=np.cross(q[1]-q[0],q[2]-q[0])
    if not f['visible'] or abs(n[2])<1:continue
    fac.append((q,n,f['index']));poly.append(Polygon(q[:,:2]).buffer(0))
tree=STRtree(poly)
def probe(x,y):
    hs=[]
    for i in tree.query(Point(x,y),predicate='intersects'):
        q,n,f=fac[i];z=q[0,2]-(n[0]*(x-q[0,0])+n[1]*(y-q[0,1]))/n[2]
        hs.append((int(round(z)),f))
    return sorted(hs)
if __name__=='__main__':
    for x in range(15700,17451,125):print(x,-18300,probe(x,-18300))
    print('low nearby')
    candidates=[]
    for x in range(13500,19000,140):
        for y in range(-20700,-15800,140):
            h=probe(x,y)
            for (fl,f),(ce,c) in zip(h,h[1:]):
                if 105<ce-fl<235 and fac[next(i for i,v in enumerate(fac) if v[2]==f)][1][2]>0:
                    candidates.append((np.hypot(x-16000,y+18300),x,y,fl,ce))
    print(sorted(candidates)[:22])
