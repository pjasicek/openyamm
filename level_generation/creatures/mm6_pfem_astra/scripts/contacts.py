"""Audit the Blender modifier on the actual reduced triangle mesh at every half frame."""
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter,defaultdict
import json,sys
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:]
d=np.load(work/'bound.npz')
V,T,tag=d['v'],d['tri'],d['tag']
def tris(*names): return np.where(np.isin(tag,names))[0]
def vertices(t): return np.unique(T[t])
hand=tris('Hand','Nail')
skirt=tris('Skirt','Hem upper','Hem lower')
boots=tris('Foot','Shoe','Strap','Calf','Sole')
# Close the two wrist cuts. A ray parity test now compares each hand with the
# entire body and both sleeves without counting its own skin on the way out.
body=T[~np.isin(tag,['Hand','Nail'])].tolist()
edges=Counter(tuple(sorted((i,j))) for a,b,c in T[hand] for i,j in [(a,b),(b,c),(c,a)])
boundary=[e for e,n in edges.items() if n==1]
assert len(boundary)==32
wrists=[np.unique([e for e in boundary if V[e[0],0]*s>0]) for s in (1,-1)]
assert all(len(w)==16 for w in wrists)
hand_only=np.setdiff1d(vertices(hand),np.unique(boundary))
for i,j in boundary:
    body.append([i,j,len(V)+int(V[i,0]<0)])
directions=[Vector(v).normalized() for v in [(.671,.459,-.636),(-.37,.581,.43),(.67,-.74,.26)]]
def inside(tree,pt,direction):
    odd=False
    while True:
        hit=tree.ray_cast(pt,direction)[0]
        if hit is None: return odd
        odd=not odd
        pt=hit+direction*1e-6

def audit(q):
    issues=Counter()
    points=q.tolist()
    tree=BVHTree.FromPolygons(points,T.tolist(),all_triangles=True)
    for i,j in tree.overlap(tree):
        if i<j and sets[i].isdisjoint(sets[j]):
            issues[' / '.join(sorted([tag[i],tag[j]]))]+=1
    capped=BVHTree.FromPolygons(points+[q[ix].mean(0) for ix in wrists],body,all_triangles=True)
    # Take a majority to disambiguate rays grazing shared edges on the far side.
    for i in hand_only:
        if sum(inside(capped,points[i],ray) for ray in directions)>=2:
            issues['hand inside']+=1
    # Signed nearest-point check above the hem in bind height, as in robe_gate.py.
    robe=BVHTree.FromPolygons(points,T[skirt].tolist(),all_triangles=True)
    for i in vertices(boots):
        p=Vector(points[i])
        closest,n,j,distance=robe.find_nearest(p)
        if distance<.08 and (p-closest).dot(n)>.003 and V[T[skirt[j]],2].mean()>.272:
            issues['leg outside']+=1
    return issues

if __name__=='__main__':
    sets=[set(t) for t in T]
    out={}
    keys=np.load(work/'motion.npz')['names'].tolist()
    digits=['Thumb','Index','Middle','Ring','Little']
    pads=[np.where(d['W'][:,keys.index(k+'L3')]>.6)[0] for k in digits]
    other=T[hand][(V[T[hand],0]<0).all(1)].tolist()
    for role in ['Standing','Walking','Running','Fidget','Attack','Hit','Death','Dead']:
        if args and role not in args: continue
        data=np.load(work/(role+'.npy'))
        issues=defaultdict(list)
        gaps=[]
        for j,q in enumerate(data):
            if role=='Standing':
                surface=BVHTree.FromPolygons(q.tolist(),other,all_triangles=True)
                gaps.append([min(surface.find_nearest(Vector(q[i]))[-1] for i in pad)*1000 for pad in pads])
            hits=audit(q)
            for k,v in hits.items(): issues[k].append(j/2)
        out[role]=dict(samples=len(data),faults=issues,hand_points=len(hand_only),leg_points=len(vertices(boots)))
        if gaps:
            out[role]['pad_to_surface_mm']={k:[round(float(a),3),round(float(b),3)] for k,a,b in
                                            zip(digits,np.min(gaps,0),np.max(gaps,0))}
            # The nearest point on a fingertip can fall between vertices. Sample its edges too.
            p=data[0]
            target=BVHTree.FromPolygons(p.tolist(),other,all_triangles=True)
            clearance={}
            for name,pad in zip(digits,pads):
                region=T[hand][np.isin(T[hand],pad).any(1)]
                e=np.unique(np.sort(np.vstack([region[:,j] for j in [[0,1],[0,2],[1,2]]]),1),axis=0)
                samples=np.linspace(p[e[:,0]],p[e[:,1]],101).reshape(-1,3)
                clearance[name]=round(min(target.find_nearest(Vector(v))[-1] for v in samples)*1000,3)
            assert max(clearance.values())<.4
            out[role]['pad_edge_to_surface_mm_frame0']=clearance
            print(clearance)
        print(role,{k:(len(f),f[:3],f[-3:]) for k,f in issues.items()},flush=True)
    if not args: (work/'contacts.json').write_text(json.dumps(out,indent=2))
