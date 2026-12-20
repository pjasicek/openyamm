"""Triangle collision checks on the independent fit tests, using Blender's BVH."""
from pathlib import Path
import numpy as np,json,sys
from collections import Counter
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
work=P/'work'
shapes=np.load(work/'trials.npz')
data=np.load(work/'surface.npz')
t,tags=data['tri'],data['tags']
paths=json.loads((work/'rings.json').read_text())[5:]
def tree(q,faces):
    return BVHTree.FromPolygons(q,faces,all_triangles=True)
checks={}
for name in shapes.files:
    if name=='staff':continue
    q=shapes[name]
    b=tree(q,t)
    pairs=[(i,j) for i,j in b.overlap(b) if i<j and set(t[i]).isdisjoint(t[j])]
    a,c,d=q[t].transpose((1,0,2))
    min_area=float(np.linalg.norm(np.cross(c-a,d-a),axis=1).min()*.5)
    print(name,len(pairs),Counter((str(tags[i]),str(tags[j])) for i,j in pairs))
    if pairs and 'detail' in sys.argv:
        for i,j in pairs[::max(1,len(pairs)//4)][:5]:print(i,j,t[i],t[j],q[t[[i,j]]].mean(1).round(1))
    checks[name]=dict(crossings=len(pairs),smallest_triangle_mm2=min_area)
    if name=='grip':
        staff=tree(shapes['staff'],np.load(work/'mep_staff.npz')['tri'])
        hits=staff.overlap(b)
        print('staff',len(hits),Counter(str(tags[j]) for i,j in hits))
        if hits and 'detail' in sys.argv:print('pairs',sorted({int(k) for _,j in hits for k in t[j]}))
        hand=np.unique(t[(tags=='Hand')&(q[t[:,0],0]<0)])
        def distance(idx,mesh=staff):return min(mesh.find_nearest(q[k])[3] for k in idx)
        digits={k for path in paths for row in path for k in row}
        palm=[k for k in hand if k not in digits]
        gap=[distance(np.ravel(path)) for path in paths]
        tip=distance(np.ravel(paths[0]),tree(q,t[np.isin(t,paths[1][1:]).any(1)]))
        # A barycentric grid includes the pads between ring vertices. Distances are upper bounds.
        faces=t[np.isin(tags,['Hand','Nail'])&(q[t[:,0],0]<0)]
        groups=[np.isin(faces,path[1:]).any(1) for path in paths]
        samples=np.array([[a,b,12-a-b] for a in range(13) for b in range(13-a)])/12
        gaps=[]
        for mask in [~np.any(groups,axis=0)]+groups:
            points=(samples@q[faces[mask]]).reshape(-1,3)
            gaps.append(min(staff.find_nearest(p)[3] for p in points))
        checks[name].update(palm_vertex_mm=distance(palm),digit_vertex_mm=gap,surface_sample_mm=gaps,
                            thumb_to_index_mm=tip,staff_crossings=len(hits))
        print(checks[name])
(P/'review'/'trial_checks.json').write_text(json.dumps(checks,indent=2))
if 'detail' not in sys.argv:
    assert not any(c['crossings'] or c['smallest_triangle_mm2']<1e-6 for c in checks.values())
    assert checks['grip']['staff_crossings']==0
