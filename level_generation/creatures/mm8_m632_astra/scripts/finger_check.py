"""Check the hands and the three moving skirt layers for triangles crossing as they bend."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from read import *
from mathutils.bvhtree import BVHTree
only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert set(only)<=set(clips)
for name in ('PalmR','PalmL','Apron','Mantle','Scales'):
    ind,face=np.unique(F[names[F[:,0]]==name],return_inverse=True)
    faces=face.reshape(-1,3)
    print(name,len(ind),len(faces))
    if name.startswith('Palm'):
        assert len(faces)==2*len(ind)-4
    for clip in only or clips:
        ts,w=g.world(clip)
        intersections=[]
        for i,t in enumerate(ts):
            pos=sample(w,i)[ind]
            tree=BVHTree.FromPolygons(pos.tolist(),faces.tolist(),all_triangles=True)
            hits=[(j,k) for j,k in tree.overlap(tree) if j<k and not set(faces[j]).intersection(faces[k])]
            if hits:
                if not intersections:print(clip,t,len(hits),[(faces[j].tolist(),faces[k].tolist()) for j,k in hits[:6]])
                intersections.append(t)
        print(clip,'intersections',len(intersections),'of',len(ts))
        assert not intersections, (name,clip,intersections[0])
