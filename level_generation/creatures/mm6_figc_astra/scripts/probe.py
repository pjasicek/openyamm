from motion import *
from collections import defaultdict
def probe(k,poses):
    issues=defaultdict(list)
    floors=[]
    heights=[]
    for i,p in enumerate(poses):
        q=p.points()
        floors.append(q[:,2].min())
        heights.append(q[:1772,2].max())
        for a,b in hits(q):
            key='/'.join([labels[a],labels[b]])
            if not issues[key] or issues[key][-1][0]!=i:issues[key].append((i,*map(int,tris[[a,b],0])))
    print(k,len(poses),'z',np.round([min(floors),max(floors),min(heights),max(heights)],2),
        ' '.join(f'{a} {len(v)}{v[0]}' for a,v in issues.items()),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k=='look':probe(k,[frame('Standing',0,a,b) for a in [-60,0,60] for b in (-35,0,35)])
        else:probe(k,[death(a) for a in np.arange(0,2.1,1/60)] if k=="fall" else sample(k,1))
