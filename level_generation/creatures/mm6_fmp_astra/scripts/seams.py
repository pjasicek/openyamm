"""Report actual UV cuts on each skin surface, excluding the join of the two sets."""
import numpy as np,json,sys
from collections import Counter
from texels import P
d=np.load(P/'work/bound.npz')
for part in sys.argv[1:] or ['head','body']:
    a=np.load(P/f'work/{part}_uv.npz')
    t=d['tri'][a['which']]
    tagged={}
    stats=Counter()
    cuts=[]
    for f,uv,g in zip(t,a['uv'],a['tags']):
        for i in range(3):
            j,k=sorted([i,(i+1)%3],key=lambda j:f[j])
            edge=(f[j],f[k])
            pair=uv[[j,k]]
            u,h=tagged.setdefault(edge,(pair,g))
            if np.array_equal(pair,u):continue
            label='/'.join(sorted([g,h]))
            stats[label]+=1
            q=d['v'][list(edge)]*1000
            x,y,z=q.mean(0)
            if set((g,h))<=set('Face Ear Neck Brow Eye Limbus Pupil Iris Lash Lip'.split()) and (y<-38 or (abs(x)<45 and y<-20)):
                cuts.append((label,q.round(1).tolist()))
    print(part,stats,'front',len(cuts),cuts[:4])
    (P/f'review/s3b/{part}_cuts.json').write_text(json.dumps(dict(cuts=stats,front=cuts),indent=2))
    assert not cuts
