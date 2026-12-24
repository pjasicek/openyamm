import rt, numpy as np
r=rt.Rig('work/rig.npz'); pt=np.array([str(x) for x in r.g['parts']]); print(list(r.g.keys()) if hasattr(r.g,'keys') else r.g.files)
for i,n in enumerate(pt): print(n,(r.g['part'][r.g['f'][:,0]]==i).sum(), r.V[r.g['part']==i].min(0).round(2), r.V[r.g['part']==i].max(0).round(2))
for n in r.NM: print(n, r.Bp[r.ix[n]].round(3), end='; ')
