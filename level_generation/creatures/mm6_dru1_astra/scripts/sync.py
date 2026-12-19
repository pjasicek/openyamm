from poses import *
from review import stats
assert stats['intersection_pairs']==0
for k,v in stats['dihedral'].items():
    assert v['maximum_deg']<=35,(k,v)
for rail in section['rails']:
    u=unit(np.diff(V[rail[0]],axis=0))
    angle=np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1))).max()
    print('Rail turn',angle)
    assert angle<25
d=dict(np.load(w/'free.npz'))
d['weights']=W
np.savez(w/'free.npz',**d)
