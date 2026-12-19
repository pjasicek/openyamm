"""Ease the resting shoulder offsets out before the original poses take over."""
from poses import *
d=dict(np.load(w/'motion.npz'))
accepted=np.load(w/'s2/motion.npz')
for key in ('Attack','Cast','Hit','Fidget','Death'):
    p=d[key+'X']
    n=np.arange(len(p))
    if key!='Death':n=np.minimum(n,n[::-1])
    blend=1-smooth(n/7.)
    for side in ('L','R'):
        i=idx('B_'+side+'_UpperArm')
        # All translations in world space, including finger joints and palm sockets.
        ids=[*range(i,i+21),idx('B_'+side+'_Cap')]
        delta=d['StandingX'][0,i]-accepted['StandingX'][0,i]
        p[:,ids]+=np.where(n>0,blend,0)[:,None,None]*delta
        assert np.linalg.norm(p[1,i]-p[0,i])<.009
    assert np.allclose(p[0,[7,36]],d['StandingX'][0,[7,36]])
np.savez(w/'motion.npz',**d)
