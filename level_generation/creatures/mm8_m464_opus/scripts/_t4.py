from geo import *
g=np.load(P/'work/final.npz'); v,f=g['v'],g['f']; PN=[str(x) for x in g['parts']]
fn=un(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])); d=(g['nrm'][f]*fn[:,None]).sum(2).max(1)
for i in np.flatnonzero(d<.1): print(PN[g['part'][f[i,0]]],f[i],(v[f[i]].mean(0)*1000).round(1),d[i].round(2),'area',(np.linalg.norm(np.cross(v[f[i,1]]-v[f[i,0]],v[f[i,2]]-v[f[i,0]]))*5e5).round(2))
