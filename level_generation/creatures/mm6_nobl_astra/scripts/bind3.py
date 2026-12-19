"""Fist bind and unchanged weapon. Retain face order for assigning regions."""
from skeleton import *
# Preserve the original bake surface. The refitted plates use the same UV corners.
lo,hi=s['collar']
head=(T.max(1)<stats['head_end'])|np.any((T>=lo)&(T<hi),axis=1)
assert np.all(head[surface['tags']=='Collar'])
np.savez(W/'bound.npz',v=fist['v'][:len(V)]*.001,tri=T,tag=surface['tags'],W=weights,normals=fist['n'][:len(T)],names=keys,head=head)
tags=np.select([blade['tone']==n for n in (.15,.54,.46,.13)],['Grip','Gold','Sword','Recess'],default='?')
assert '?' not in tags
np.savez(W/'bound_sword.npz',v=blade['v']*.001,tri=blade['tri'],tag=tags,normals=blade['n'],
         W=np.ones((len(blade['v']),1)),names=['Sword'],head=np.zeros(len(tags),bool))
print(np.unique(surface['tags'][head],return_counts=True))
