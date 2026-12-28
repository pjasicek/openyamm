# skin in front of the vest: rays from outside along the vest normal; list skin faces lying over vest faces, per clip
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/cr')
from view import *
import fast, collections
M=Model(face=False); sk=np.flatnonzero(M.m=='Skin'); vt=np.flatnonzero((M.m=='Vest')|(M.m=='Trousers')); ed=np.flatnonzero(np.isin(M.m,['Vest','Trousers','Edge','Pouch','Tab','Guard'])|(M.p[M.f[:,0]]=='Quiver')); c=np.load(P/'work/cr/clips.npz'); tot=collections.Counter(); fc=collections.Counter()
for k in ('Standing','Walking','Running','Hit','Attack','Fidget','Death','Dead'):
    n=len(c[k+'|R']); w=0
    for f in range(0,n,1 if n<60 else 6):
        v,nn=M.pose(c[k+'|R'][f],c[k+'|p'][f],1.); F=M.f[sk]; ctr=v[F].mean(1); fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); a=np.linalg.norm(fn,axis=1); fn=fn/a[:,None]
        # skin sample points just outside cloth: cloth lies inside within 12 mm
        for bc in ((1/3,1/3,1/3),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
            q=v[F[:,0]]*bc[0]+v[F[:,1]]*bc[1]+v[F[:,2]]*bc[2]
            d=fast.cast(q,-fn,v,M.f[vt],far=False); on=np.isfinite(d)&(d<.010)
            fw=fast.cast(q+fn*1e-4,fn,v,M.f[ed],far=False); on&=~(np.isfinite(fw)&(fw<.05))
            for i in np.flatnonzero(on): tot[k]+=1; fc[int(sk[i])]+=1; w=(w or []); w.append(f)
    print(k,tot[k],sorted(collections.Counter(w or []).items()))
r=[(n,M.v[M.f[i]].mean(0).round(3).tolist(),M.p[M.f[i][0]]) for i,n in fc.most_common(40)]
for x in r: print(x)
print('without the arms, which only lie against the vest:', sum(n for i,n in fc.items() if not str(M.p[M.f[i][0]]).startswith(('Arm','Mail'))))
