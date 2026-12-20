"""Refresh only the changed, rigid Head vertices in the cached half-frame probes."""
from bind import *
prev=work/'s2b/work'
assert (work/'motion.npz').read_bytes()==(prev/'motion.npz').read_bytes()
m=np.load(work/'motion.npz')
assert np.array_equal(W,m['weights'])
old=np.load(prev/'surface.npz')
moved=np.where(np.any(old['v']!=V,axis=1))[0]
assert (W[moved,keys.index('Head')]==1).all()
body=np.load(work/'body_uv.npz')['which']
assert not np.isin(T[body],moved).any()
assert np.array_equal(old['tri'][body],T[body]) and np.array_equal(old['normals'][body],src['normals'][body])
print(len(moved),'rigid head vertices, frozen motion and body verified')
for k in roles:
    v=np.array([skin(x,r,moved) for x,r in zip(m[k+'X']*1000,m[k+'R'])],np.float32)
    for probe in ['skin','actual']:
        a=np.load(work/f'{k}_{probe}.npy',mmap_mode='r+')
        a[:,moved]=v
        a.flush()
