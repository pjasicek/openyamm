import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/scripts')
from mot import *
d=np.load(P/'work/clips.npz'); E=np.unique(np.sort(np.vstack([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]),axis=1),axis=0); a,b=E.T; l=np.linalg.norm(V[a]-V[b],axis=1); ok=l>.004
for c in ('Attack','Hit','Death','Running','Talk','Fidget3'):
    X=skin(d[c+'|R'],d[c+'|p']); r=np.linalg.norm(X[:,a]-X[:,b],axis=2)/np.maximum(l,1e-6)*ok; m=r.max(0); f=r.argmax(0); o={}
    for i,n in enumerate(PARTS):
        k=np.where(part[a]==i)[0]
        if len(k) and m[k].max()>1.6: j=k[m[k].argmax()]; o[n]=(round(float(m[j]),2),int(f[j]),(V[a[j]]*100).round().astype(int).tolist(),int((m[k]>1.8).sum()))
    print(c,o)
X=skin(d['Attack|R'],d['Attack|p']); from scipy.spatial import cKDTree as KD
B=sel('Bun','Hair'); S=sel('Scissors'); BF=F_[np.isin(FP,[PARTS.index('Bun'),PARTS.index('Hair')])]
print('scissors to hair mm',{f:round(float(Tree(X[f],BF).near(X[f][S],.5)[0].min()*1000)) for f in range(12,40,1)})
