"""Half-frame BVH checks on the actual Blender deformation. Pairs sharing a vertex are adjacent."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
d=np.load(work/'surface.npz')
V,T,tags=d['v'],d['tri'],d['tags']
sets=[set(t) for t in T]
body=T.tolist()
def vertices(*names):return np.unique(T[np.isin(tags,names)])
w=vertices('Hand','Nail')
hand=w[V[w,0]<0]
left=(V[T[:,0],0]>0)&(tags=='Cuff')
def tree(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
tabs=vertices('Binding','Skirt')
tabs=tabs[(V[tabs,2]<702)&(V[tabs,2]>630)]
assert len(tabs)==64
target=args[0]
step=int(args[1])
roles=args[2:] or ['Standing','Walking','Jog','Hit','Death','Dead','Fidget']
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
        trouser=tree(points,T[tags=='Trousers'].tolist())
        gaps=np.array([trouser.find_nearest(points[k])[3] for k in tabs]).reshape(16,4)
        row['tab_max']=float(gaps.max())
        row['tab_mean_max']=float(gaps.mean(1).max())
        if role=='Fidget':
            cuff=tree(points,T[left].tolist())
            row['gap']=min(cuff.find_nearest(points[k])[3] for k in hand)
        if pairs:row['example']=T[list(pairs[0])].tolist()
        report.append(row)
    if role=='Look':print(role,len(report),dict(counts))
    else:print(role,len(report),dict(counts),max(r['tab_max'] for r in report),max(r['tab_mean_max'] for r in report),min([r.get('gap',999) for r in report]),flush=True)
    (work/(role+'_contacts.json')).write_text(json.dumps(report))

    if role=='Look':
        angles=json.loads((work/'angles.json').read_text())
        lines=['clip frame yaw_deg pitch_deg crossing_pairs regions']
        for (role,frame,yaw,pitch),row in zip(angles,report,strict=True):
            labels=', '.join(sorted(row['regions']))
            lines.append(f"{role} {frame:4.1f} {yaw:3d} {pitch:3d} {row['pairs']:5d}  {labels}".rstrip())
        (P/'review/look_contacts.txt').write_text('\n'.join(lines)+'\n')
        assert not counts, counts
