import numpy as np
z=np.load('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/frozen/rig.npz',allow_pickle=True); V,F=z['v'],z['f']; pn=np.array(list(map(str,z['parts'])))[z['part']]
for n in ('Button.coat','Buckle.belt'):
    f=np.flatnonzero(pn==n); c=V[F[f]].mean(1); print(n,len(f)); u=np.unique(np.round(c[:,2],2)); print(u)
    k=(c[:,2]<1.108); print(' below the belt',k.sum(),c[k].round(3).tolist()[:4], 'fid', f[k].tolist())
