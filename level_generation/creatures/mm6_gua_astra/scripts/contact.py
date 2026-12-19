"""Blender BVH narrow phase on the complete posed triangle soup, excluding only topological neighbours."""
import sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict,Counter
P=Path(__file__).resolve().parents[1]
work=P/'work'
args=sys.argv[sys.argv.index('--')+1:]
hem='hem' in args
if hem:args.remove('hem')
final='paint' in args
if final:
    args.remove('paint')
    d=np.load(work/('hem.npz' if hem else 'bound.npz'))
    V,T,tags=d['v']*1000,d['tri'],d['tag']
else:
    d=np.load(work/'tailored/surface.npz')
    V,T,tags=d['v'],d['tri'],d['tags']
pole=np.load(work/'reference.npz')['tri'].tolist()
sets=[set(t) for t in T]
body=T.tolist()
def vertices(*names):return np.unique(T[np.isin(tags,names)])
skirt=T[tags=='Skirt']
trousers=vertices('Trousers')
sole=vertices('Shoe','Sole')
w=vertices('Hand','Nail')
hand=[w[V[w,0]*s>0] for s in [1,-1]]
def tree(v,t):return BVHTree.FromPolygons(v,t,all_triangles=True)
# Bound the unsampled gap to the head by 16 mm via uniform triangle subdivision.
ref=np.load(work/'reference.npz')
height=(ref['x']-ref['center'])@ref['axis']
steel=np.asarray(pole)[(height[pole].max(1)>height.max()-.46)]
def sample_grid():
    p=ref['x']*1000
    for t in steel:
        a,b,c=p[t]
        count=max(1,int(np.ceil(max(np.linalg.norm(e) for e in [b-a,c-a,c-b])/16)))
        for i in range(count+1):
            for j in range(count+1-i):
                yield t,[(count-i-j)/count,i/count,j/count]
sample_tri,bary=map(np.asarray,zip(*sample_grid()))
def head_samples(p):
    return np.einsum('ij,ijk->ik',bary,p[sample_tri])
def audit(q,p,full=False):
    issues={}
    points=q.tolist()
    actor=tree(points,body)
    weapon=tree(p.tolist(),pole)
    for i,j in actor.overlap(actor):
        if i<j and sets[i].isdisjoint(sets[j]):
            k=' '.join(sorted([tags[i],tags[j]]))
            issues[k]=[int(T[i,0]),int(T[j,0])]
    for i,j in actor.overlap(weapon):
        issues['pole '+tags[i]]=[int(T[i,0]),int(pole[j][0])]
    if full and role!='Look':
        mail=tree(points,skirt.tolist())
        for i in trousers:
            a=Vector(points[i])
            b,n,j,dist=mail.find_nearest(a)
            # Below the hem there is no outer panel. Reject extrapolation of the face
            # normal past an open boundary by projecting back to the material coordinates.
            if dist>=80 or (a-b).dot(n)<=0:continue
            u,v,w=q[skirt[j]]
            co=np.linalg.lstsq(np.array([v-u,w-u]).T,np.array(b)-u,rcond=None)[0]
            z=np.r_[1-co.sum(),co]@V[skirt[j],2]
            if z>817 and (a-b).length<abs((a-b).dot(n))+.05:
                issues['leg outside']=[int(i),int(skirt[j,0])]
    if full:
        top=T[np.isin(tags,['Hauberk','Coif','Coif trim','Arm','Sleeve','Cuff','Rim','Crest','Nasal',
                          'Dome','Rivet','Collar','Face','Window'])]
        upper=tree(points,top.tolist())
        gap=min(upper.find_nearest(Vector(a))[3] for a in head_samples(p))
    else:gap=None
    return issues,gap
out={}
roles=[k for k in args if k not in ['full','actual','detail','quick','compact']] or list('Standing Walking Walk2 Jog Running Fidget Attack Attack2 Hit Death Dead Look'.split())
for role in roles:
    if final:v=np.load(work/('raised' if hem else 'prepaint')/(role+'.npy'),mmap_mode='r')
    else:v=np.load(work/(role+('_actual' if 'actual' in args and role!='Look' else '_skin')+'.npy'))
    p=np.load(work/(role+'_prop.npy'))
    fails=defaultdict(list)
    gaps=[]
    assert len(v)==len(p)
    for f,(points,prop) in enumerate(zip(v,p)):
        if 'quick' in args and f%6:continue
        hits,gap=audit(points,prop,'full' in args)
        if gap is not None:gaps.append(gap)
        for k,ids in hits.items():fails[k].append([f/2,*ids])
    floors=np.stack([v[:,:,2].min(1),v[:,sole,2].min(1),p[:,:,2].min(1),v[:,hand[0],2].min(1),
                     v[:,hand[1],2].min(1),v[:,skirt,2].min((1,2))],1)
    out[role]=dict(samples=len(v),issues=fails,minimum_mm=floors.min(0).tolist(),maximum_mm=floors.max(0).tolist(),
                   last_mm=floors[-1].tolist(),upper_gap_mm=min(gaps,default=None))
    if 'compact' in sys.argv:
        print(role,round(floors[:,0].min(),1),{k:len(v) for k,v in fails.items()},flush=True)
        continue
    print(role,'min',floors.min(0).round(1),'last',floors[-1].round(1),'gap',round(min(gaps,default=0),1),flush=True)
    for k,samples in fails.items():
        print(' ',k,len(samples),samples[0],samples[-1],samples[len(samples)//2],flush=True)
        if 'detail' in args:print(samples[:30])
if 'full' in args:
    (P/('review/s4' if hem else 'review/s3' if final else 'review/s2')/'contacts.json').write_text(json.dumps(out,indent=2))
    assert not any(c['issues'] for c in out.values())
    assert all(c['upper_gap_mm']-16 >= 50 for c in out.values())
