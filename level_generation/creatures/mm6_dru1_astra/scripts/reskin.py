from frozen import *
d=np.load(w/'motion.npz')
assert np.array_equal(d['weights'],W)
for k in roles:
    v=np.stack([skin(a,b) for a,b in zip(d[k+'X'],d[k+'R'])])
    np.save(w/(k+'_skin.npy'),v.astype(np.float32))
