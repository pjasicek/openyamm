"""Distances from hardware to its seating surface, all in mm."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np
import json
work=Path(__file__).resolve().parents[1]/'work'
s=json.loads((work/'sections.json').read_text())
m=np.load(work/'surface.npz')
v,f,tag=m['v'],m['tri'],m['tags']
def tree(t):
    return BVHTree.FromPolygons(v,f[t],all_triangles=True)
def distances(b,k):
    return np.array([b.find_nearest(v[j])[3] for j in k])
body=tree(f[:,0]<s['legStart'])
upper=tree(f[:,0]<s['armEnd'])
belt=tree(tag=='Belt')
collar=distances(body,s['collar'][0])
wing=distances(upper,s['wings'][0])
roses=[round(float(distances(belt,row).min()),3) for row in s['roses']]
seats=dict(rosettes_mm=roses,wing_mm=round(float(wing.min()),3),collar_mm=round(float(collar.min()),3))
base=s['roses'][-1][-1]+1
for offset,n,name in [(0,36,'necklace'),(36,36,'setting'),(72,6,'drop')]:
    row=np.arange(base+offset,base+offset+n)
    seats[name+'_mm']=round(float(distances(body,row).min()),3)
print(seats)
(work/'seat.json').write_text(json.dumps(seats,indent=2))
