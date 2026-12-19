"""Refresh only the changed hair positions, preserving the accepted UV coordinates."""
from inputs import *
old=P/'work/s3b/original'
a=np.load(work/'actions.npz')
b=np.load(old/'actions.npz')
for k in a:
    if k!='v':assert np.array_equal(a[k],b[k]),k
v=a['v'].astype('f')
delta=v-b['v'].astype('f')
ids=np.flatnonzero(delta.any(axis=1))
assert set(ids)=={812,876,908,940,875,907,2038,2068,939,2098}
mesh=np.load(old/'bound.npz')
head=dict(np.load(old/'head_uv.npz'))
head['positions']=v[mesh['tri'][head['which']]]
np.savez(work/'head_uv.npz',**head)
print(ids,delta[ids]*1000)
