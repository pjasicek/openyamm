"""Evaluate the frozen mesh with the accepted half-frame motion and look limits."""
from look import *
import sys
hem='hem' in sys.argv
d=np.load(work/('hem.npz' if hem else 'bound.npz'))
P0,W0=d['v']*1000,d['W']
j=np.argsort(-W0,axis=1)[:,:4]
weights0=np.take_along_axis(W0,j,axis=1)
def deform(X,R):
    q=np.zeros_like(P0)
    for k,w in zip(j.T,weights0.T):
        q+=(X[k]+mv(R[k],P0-heads[k]))*w[:,None]
    return q
dst=work/('raised' if hem else 'prepaint')
dst.mkdir(exist_ok=True)
same=np.where(mag(P0[:len(V)]-V)<.001)[0]
for k in roles:
    v=np.array([deform(x*1000,r) for x,r in zip(m[k+'X'],m[k+'R'])],np.float32)
    assert np.abs(v[:,same]-np.load(work/(k+'_actual.npy'))[:,same]).max()<.04
    np.save(dst/(k+'.npy'),v)
v=np.array([aim(x*1000,r,y,p,deform) for y,p in [(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]
            for x,r in zip(m['StandingX'],m['StandingR'])],np.float32)
assert np.abs(v[:,same]-np.load(work/'Look_skin.npy',mmap_mode='r')[:,same]).max()<.04
np.save(dst/'Look.npy',v)
