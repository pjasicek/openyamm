"""Half-frame self-contact census of reopened GLB skin. Skip only triangles sharing a vertex."""
from pathlib import Path
import numpy as np,json,sys
from collections import Counter
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
w=P/'work'
surface=np.load(w/'surface.npz')
wand=np.load(w/'wand.npz')
tri=np.vstack([surface['tri'],len(surface['v'])+wand['tri']])
t=tri.tolist()
tags=np.r_[surface['tag'],wand['tag']]
labels={'Binding':'Cape','Border':'Cape','Cloak':'Cape','Gold':'Trim','Lining':'Skirt',
        'Ring':'Wand','Knob':'Wand','Bronze':'Wand','Crystal':'Wand','Wing':'Wand','Cup':'Wand'}
label=[labels.get(k,k) for k in tags]
report={}
selected=sys.argv[sys.argv.index('--')+1:]
for name in selected or 'Standing Walking Jog Attack Cast Hit Death Dead Fidget'.split():
    f=np.load(w/(name+'.npz'))
    pairs=Counter()
    records=[]
    for frame,(body,staff) in enumerate(zip(f['v'],f['staff'])):
        v=np.vstack([body,staff])
        tree=BVHTree.FromPolygons(v.tolist(),t,all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(t[i])&set(t[j])]
        if hits:
            keys=set()
            for i,j in hits:
                k='/'.join(sorted((label[i],label[j])))
                keys.add(k)
                records.append((frame,i,j))
            pairs.update(keys)
    print(name,len(set(z[0] for z in records)),dict(pairs),flush=True)
    report[name]=dict(frames=len(f['v']),pairs=dict(pairs),contact_frames=len(set(z[0] for z in records)))
    np.save(w/(name+'_hits.npy'),np.asarray(records,dtype=int).reshape(-1,3))
if not selected:(P/'review/s3/contacts.json').write_text(json.dumps(report,indent=2))
