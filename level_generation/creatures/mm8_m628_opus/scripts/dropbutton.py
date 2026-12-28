"""dropbutton.py: takes the fourth button (below the belt, sunk in the skirt's edge: only a shard showed) out of the frozen body UV file; and out of the detailed coat, so that it is not baked. Once."""
import numpy as np
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/frozen/'
g=dict(np.load(P+'geo_Body.npz')); k=~((g['fid']>=4972)&(g['fid']<=4987)); assert (~k).sum()==16
n=len(k); o={a:(b[k] if len(b)==n else b) for a,b in g.items()}; np.savez(P+'geo_Body.npz',**o); print({a:(g[a].shape,o[a].shape) for a in g})
s=dict(np.load(P+'s_coat.npz',allow_pickle=True)); v,f=s['Button.coat|hv'],s['Button.coat|hf']; m=v[f].mean(1)[:,2]>1.13; s['Button.coat|hf']=f[m]; np.savez(P+'s_coat.npz',**s); print('detailed',len(f),'->',m.sum())
