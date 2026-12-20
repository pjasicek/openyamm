"""Half-frame BVH checks on the actual Blender deformation. Pairs sharing a vertex are adjacent."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
s6=args[0]=='s6'
if s6:
    work=work/'s6'
    args=args[1:]
d=np.load(work/'surface.npz')
V,T,tags=d['v'],d['tri'],d['tags']
sets=[set(t) for t in T]
body=T.tolist()
def vertices(*names):return np.unique(T[np.isin(tags,names)])
w=vertices('Hand','Nail')
hand=w[V[w,0]<0]
left=(V[T[:,0],0]>0)&(np.isin(tags,['Hand','Nail']))
def tree(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
target=args[0]
step=int(args[1])
roles=args[2:] or ['Standing','Walk2','Walking','Jog','Hit','Death','Dead','Fidget']
for role in roles:
    if role=='Look':
        # Only the head and neck move in the game overlay. Include the whole yoke.
        take=V[T,2].max(1)>1180
        T,tags=T[take],tags[take]
        body=T.tolist()
        sets=[set(t) for t in T]
    report=[]
    counts=Counter()
    frames=np.load(work/(role+'_'+target+'.npy'),mmap_mode='r')
    assert frames.shape[1:]==V.shape, 'Rebuild motion and deformation for this topology'
    for f,q in enumerate(frames[::step]):
        points=q.tolist()
        actor=tree(points,body)
        pairs=[(i,j) for i,j in actor.overlap(actor) if i<j and sets[i].isdisjoint(sets[j])]
        hits={}
        for i,j in pairs:
            k=' '.join(sorted([tags[i],tags[j]]))
            hits[k]=[int(T[i,0]),int(T[j,0])]
        counts.update(hits.keys())
        row=dict(frame=f*step/2,pairs=len(pairs),regions=hits)
        if role=='Look':
            if pairs:row['example']=T[list(pairs[0])].tolist()
            report.append(row)
            continue
        if role=='Fidget':
            cuff=tree(points,T[left].tolist())
            row['gap']=min(cuff.find_nearest(points[k])[3] for k in hand)
        if pairs:row['example']=T[list(pairs[0])].tolist()
        report.append(row)
    print(role,len(report),dict(counts),min([r.get('gap',999) for r in report]),flush=True)
    (work/(role+'_contacts.json')).write_text(json.dumps(report))
    if role=='Look':
        review=P/'review'/('s6' if s6 else '')
        angles=json.loads((review/'turns.json').read_text())
        rows=[dict(clip=c,half_frame=i,yaw=y,pitch=p,pairs=row['pairs'],regions=list(row['regions']))
              for (c,i,y,p,_,_),row in zip(angles,report,strict=True)]
        limited=[r for r in rows if abs(r['yaw'])<=45 and abs(r['pitch'])<=20]
        result=dict(samples=len(rows),within_45_20=len(limited),contacts=[r for r in rows if r['pairs']])
        (review/'look_contacts.json').write_text(json.dumps(result,indent=2))
        assert len(limited)==10*49+(151+61-10)*4 and not any(r['pairs'] for r in limited)
