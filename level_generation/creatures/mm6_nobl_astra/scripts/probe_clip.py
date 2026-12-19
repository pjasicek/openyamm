from between import *
from collections import defaultdict
for role in sys.argv[1:]:
    t,x,r=solve(role)
    np.savez(W/f'{role}.npz',t=t,x=x,r=r)
    t,x,r=half(t,x,r)
    hits=defaultdict(list)
    floor=[]
    for i,xi in enumerate(x):
        v=skin(xi,r[i])
        floor.append(v[:,2].min())
        for pair in set(map(tuple,labels[pairs(v)])):hits['/'.join(pair)].append(i)
    print(role,'floor',round(min(floor)),round(max(floor)),'wrist (min..max)',*[np.round(np.stack((a.min(0),a.max(0)))).astype(int).tolist() for a in [wrist(x,r,p) for p,_,_ in sides]],flush=True)
    for k,j in sorted(hits.items()):print(k,*j[:16],flush=True)
