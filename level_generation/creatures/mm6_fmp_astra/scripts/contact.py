"""Blender BVH narrow phase on the complete posed triangle soup, excluding only topological neighbours."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
revision='s4c' in args
if revision:args.remove('s4c')
d=np.load(work/'surface.npz')
V,T,tags=d['v'],d['tri'],d['tag']
sets=[set(t) for t in T]
body=T.tolist()
def vertices(*names):return np.unique(T[np.isin(tags,names)])
skirt=T[tags=='Skirt']
cloth=vertices('Apron','Apron edge','Apron back')
assert len(cloth)==162
sole=vertices('Shoe','Sole')
w=vertices('Hand','Nail')
hand=[w[V[w,0]*s>0] for s in [1,-1]]
def tree(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
def audit(q,full=False):
    issues={}
    points=q.tolist()
    actor=tree(points,body)
    for i,j in actor.overlap(actor):
        if i<j and sets[i].isdisjoint(sets[j]):
            k=' '.join(sorted([tags[i],tags[j]]))
            issues[k]=[int(T[i,0]),int(T[j,0])]
    if role not in ('Look','Forced'):
        panel=tree(points,skirt.tolist())
        distances=[]
        for i in cloth:
            a=Vector(points[i])
            b,n,j,dist=panel.find_nearest(a)
            if (a-b).dot(n)<=0:
                issues['apron behind']=[int(i),int(skirt[j,0])]
            distances.append(dist if (a-b).dot(n)>0 else -dist)
        if 'full' in args:all_gaps.append(distances)
    return issues
out={}
roles=[k for k in args if k not in ['full','actual','detail','quick','compact']] or 'Standing Walking Jog Fidget Hit Death Dead Look Forced'.split()
for role in roles:
    v=np.load(work/(role+('_actual' if 'actual' in args and role not in ('Look','Forced') else '_skin')+'.npy'),mmap_mode='r')
    fails=defaultdict(list)
    all_gaps=[]
    gap=[]
    for f,points in enumerate(v):
        if 'quick' in args and f%6 and f!=len(v)-1:continue
        hits=audit(points,'full' in args)
        if role in ('Standing','Walking'):
            garment=tree(points.tolist(),T[np.isin(tags,['Sash','Skirt','Apron','Apron edge','Apron back'])].tolist())
            gap.append([min(garment.find_nearest(Vector(points[i]))[-1] for i in h) for h in hand])
        for k,ids in hits.items():fails[k].append([f/2,*ids])
    floors=np.stack([v[:,:,2].min(1),v[:,sole,2].min(1),v[:,hand[0],2].min(1),
                     v[:,hand[1],2].min(1),v[:,skirt,2].min((1,2))],1)
    out[role]=dict(samples=len(v),issues=fails,minimum_mm=floors.min(0).tolist(),maximum_mm=floors.max(0).tolist(),
                   last_mm=floors[-1].tolist())
    if gap:
        out[role]['hands_mm']=[float(np.min(gap)),float(np.max(gap))]
        print('hands',np.array(gap).min(0),np.array(gap).max(0))
    if all_gaps:
        np.save(work/(role+'_gap.npy'),np.asarray(all_gaps))
        out[role]['gap_mm']=[float(np.min(all_gaps)),float(np.max(all_gaps))]
    print(role,'last',floors[-1].round(1),'hits',{k:len(a) for k,a in fails.items()},flush=True)
    for k,samples in fails.items():
        if 'compact' not in args:print(' ',k,samples[0],samples[-1],samples[len(samples)//2],flush=True)
        if 'detail' in args:print(samples[:30])
if 'full' in args:
    assert 'quick' not in args
    (P/('review/s4c/contacts.json' if revision else 'review/s2/contacts.json')).write_text(json.dumps(out,indent=2))
    assert not any(c['issues'] for c in out.values())
    for name,c in out.items():
        if name not in ('Death','Dead','Look','Forced'):assert c['minimum_mm'][1]>=-20 and c['maximum_mm'][1]<=20
        # The forced corpse test rotates the skull through the floor. Report it separately.
        # All authored poses and all engine look poses must clear the floor as well as the body.
        if name!='Forced':assert c['minimum_mm'][0]>=-20 and c['maximum_mm'][0]<=20
