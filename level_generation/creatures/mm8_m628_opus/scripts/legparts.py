"""Rest rows of the breeches in the cuff, the cuff and the shaft: heights, radii, free edges, facing (legparts.py)"""
import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('legparts.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
from collections import Counter
F=fs(''); print(len(V))
pn=[str(x) for x in sorted(set(map(str,PN)))] if 'PN' in globals() else []; print([x for x in pn if 'Boot' in x or 'Breech' in x or 'Lining' in x])
for n,ax in (('Breeches.R',-.085),('Boot.shaft',-.085),('Boot',-.085),('Breeches.L',.085),('Lining.breeches',.085)):
    f=fs(n); 
    if not len(f): continue
    i=np.unique(f); e=Counter(); key={tuple((V[k]*1e5).round()):k for k in i}; kk={k:key[tuple((V[k]*1e5).round())] for k in i}
    for t in f:
        t=[kk[k] for k in t]
        for a,b in ((0,1),(1,2),(2,0)): e[tuple(sorted((t[a],t[b])))]+=1
    fr=sorted({k for q,c in e.items() if c==1 for k in q}); print(n,len(f),'z',V[i,2].min().round(3),V[i,2].max().round(3),'free edge verts',len(fr))
    if fr: z=V[fr]; 
    for z0 in sorted({round(float(V[k,2]),2) for k in fr}): g=[k for k in fr if abs(V[k,2]-z0)<.006]; print('  free at z~',z0,len(g),'radius',np.hypot(V[g,0]-ax,V[g,1]).min().round(3),np.hypot(V[g,0]-ax,V[g,1]).max().round(3))
    for z0 in np.arange(.40,.72,.03):
        g=i[np.abs(V[i,2]-z0)<.012]
        if len(g): r=np.hypot(V[g,0]-ax,V[g,1]); print('   z %.2f'%z0,len(g),'radius',r.min().round(3),r.max().round(3))
