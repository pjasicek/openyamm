"""On the 2B pose cache only replaced triangles need re-testing."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np,sys,json
from collections import Counter
P=Path(__file__).resolve().parents[1]
w=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
wood=np.load(w/'mep_staff.npz')['tri'].tolist()
d=np.load(w/'bound.npz')
look=args[0]=='look'
for name in args[int(look):]:
    a=np.load(w/'s4'/name/'level0.npz')
    t=a['tri']
    ids=np.where((t!=d['tri'][a['source']]).any(1))[0]
    tag=a['tags']
    f=t.tolist()
    changed=t[ids].tolist()
    sets=list(map(set,f))
    results={}
    looking='Look40_16'
    for role in ([looking] if look else
                 'Standing Walking Walk2 Jog Running Sprint Hit Attack Cast Fidget Death Dead'.split()):
        base=role!=looking
        v=np.load(w/(role+('_actual.npy' if base else '_skin.npy')),mmap_mode='r')
        shaft=np.load(w/(role+('_wood.npy' if base else '_stick.npy')),mmap_mode='r')
        hits=[]
        for k,x in enumerate(v):
            points=(x/1000).tolist()
            sub=BVHTree.FromPolygons(points,changed,all_triangles=True)
            tree=BVHTree.FromPolygons(points,f,all_triangles=True)
            other=BVHTree.FromPolygons((shaft[k]/1000).tolist(),wood,all_triangles=True)
            hits.extend((k,int(ids[i]),j) for i,j in sub.overlap(tree) if sets[ids[i]].isdisjoint(sets[j]))
            hits.extend((k,int(ids[i]),-1) for i,j in sub.overlap(other))
        results[role]=dict(frames=len(v),hits=hits)
        if hits:
            print(name,role,hits[:2],Counter(tag[i]+'/'+(tag[j] if j>=0 else 'Staff') for k,i,j in hits),flush=True)
    file='look' if looking in results else 'contacts'
    print(name,len(changed),file,sum(len(x['hits']) for x in results.values()),flush=True)
    (w/'s4'/name/(file+'.json')).write_text(json.dumps(results))
