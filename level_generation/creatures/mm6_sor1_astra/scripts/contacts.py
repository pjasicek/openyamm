"""Half-frame triangle test with the separate staff attached in the grip frame."""
import numpy as np,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import defaultdict, Counter
P=Path(__file__).resolve().parents[1]
W=P/'work/s2'
A=np.load(W/'rig.npz')
tri=A['tri']
wood=A['staff']
tags=A['tags']
v=A['v']
N=A['names'].tolist()
J=A['joints']
B=A['bind']
WT=A['weights']
s=json.loads((P/'work/sections.json').read_text())
keys=np.array(['top']*len(v),dtype='<U10')
keys[:s['head']]='head'
keys[s['legStart']:s['legEnd']]='leg'
keys[s['legEnd']:s['arms']]='robe'
keys[s['armEnd']:]='belt'
keys[np.ravel(s['collar'])]='collar'
keys[s['roses'][-1][-1]+1:]='jewel'
for i,side in enumerate('LR'):
    off=(s['armEnd']-s['arms'])//2
    for a,b,n in [(s['arms'],s['sleeve'][9][0],'bag'),(s['sleeve'][9][0],s['sleeve'][-1][0],'cuff'),(s['sleeve'][-1][0],s['arms']+off,'hand')]:
        keys[a+i*off:b+i*off]=side+n
    keys[s['wings'][1-i]]=side+'wing'
group=keys[tri[:,1]]
group[np.isin(tags,['Hand','Nail'])&(v[tri[:,1],0]>0)]='Lhand'
group[np.isin(tags,['Hand','Nail'])&(v[tri[:,1],0]<0)]='Rhand'
group[tags=='Sleeve']=np.where(v[tri[tags=='Sleeve',1],0]>0,'Lbag','Rbag')
group[np.isin(tags,['Trousers','Shoe','Sole'])]='leg'
group[(tags=='Robe')&(v[tri[:,1],2]>1101)&(tri[:,1]<s['legStart'])]='top'
tri=tri.tolist()
tset=list(map(set,tri))
shaft=wood.tolist()
ids=sys.argv[sys.argv.index('--')+1:]
step=int(ids[0])
T=np.c_[v,np.ones(len(v))]
for role in ids[1:] or ['Standing','Walking','Jog','Attack','Strike','Cast','Hit','Fidget','Death','Dead']:
    G=np.load(W/(role+('_half' if step==1 else '')+'.npy'))
    count=defaultdict(set)
    bad={}
    for k in range(0,len(G),max(1,step//2)):
        g=G[k]
        mat=np.einsum('nk,nkij->nij',WT,g[J,:3])
        pts=np.einsum('nij,nj->ni',mat,T)
        tree=BVHTree.FromPolygons((pts*.001).tolist(),tri,all_triangles=True)
        M=g[N.index('B_Staff')]@B[N.index('B_Staff')]
        pole=A['wood']@M[:3,:3].T+M[:3,3]
        other=BVHTree.FromPolygons((pole*.001).tolist(),shaft,all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and tset[i].isdisjoint(tset[j])]
        hits.extend((i,-1) for i,j in tree.overlap(other))
        if hits:bad[k]=hits
        for i,j in hits:count[group[i]+'/'+(group[j] if j>=0 else 'Staff')].add(k)
    print(role,len(bad),' '.join(f'{r}={len(a)}' for r,a in sorted(count.items())),flush=True)
    (W/(role+'.contacts.json')).write_text(json.dumps(dict(samples=len(G),hits=bad,groups={k:sorted(v) for k,v in count.items()})))
