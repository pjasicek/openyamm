import numpy as np
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/'
h=np.load(P+'hidden.npz'); z=np.load(P+'final_all.npz',allow_pickle=True); pn=np.array(list(map(str,z['parts'])))[z['part']]; s=h['share']
fam=np.array([n.split('.')[0]+'.'+n.split('.')[1][:5] if '.' in n else n for n in pn])
print('max stored', s.max(), 'len', len(s), 'hide', h['hide'].sum())
for lim in (.0002,.0004,.0006,.0009,.0012,.0018): print(lim, sum((s<lim)&(~np.char.startswith(pn,'Bow'))&~np.char.startswith(pn,'Teeth')))
for lim in (.0006,.0012):
    k=(s<lim)&~h['hide']&(~np.char.startswith(pn,'Bow'))&~np.char.startswith(pn,'Teeth'); u,c=np.unique(fam[k],return_counts=True); print(lim,dict(zip(u,c)))
