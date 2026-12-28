import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/'; z=np.load(P+'final_all.npz',allow_pickle=True); V,F=z['v'].astype(float),z['f']; pn=np.array(list(map(str,z['parts'])))[z['part']]
u,i=np.unique(np.round(V,5),axis=0,return_inverse=True); f=i.reshape(-1)[F]; n=len(u); e=np.vstack([f[:,[0,1]],f[:,[1,2]]]); lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1][f[:,0]]; lab=lab*1000+z['part']; T=V[F]; ok=0
for l in np.unique(lab):
    k=lab==l; c=T[k].mean((0,1)); vol=np.einsum('ij,ij->',T[k][:,0]-c,np.cross(T[k][:,1]-c,T[k][:,2]-c))/6; ed=np.sort(np.vstack([f[k][:,[0,1]],f[k][:,[1,2]],f[k][:,[2,0]]]),1); cnt=np.unique(ed,axis=0,return_counts=True)[1]
    if vol<0: print(pn[k][0],'faces',k.sum(),'vol',round(vol*1e9),'open',round((cnt==1).mean(),2))
    else: ok+=1
print('outward pieces',ok)
