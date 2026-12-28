"""Confirm that walking and running preserve the closed left grip from Standing."""
from film import *
def local(c):
    _,W=g.world(c)
    v=ids('B_L_Finger')
    return np.array([((vertices(W,k)[v]@C-M[:3,3])@M[:3,:3]) for k,M in enumerate(W['B_L_Hand'])])
base=local("Standing")[0]
for c in ["Walking","Jog","Hit","Attack"]:
    d=1000*np.linalg.norm(local(c)-base,axis=-1).max()
    print(c,d)
    assert d<.01
    if c in ("Walking","Jog"):
        _,W=g.world(c)
        # Compare forward leads directly. Matching arm and leg leads produce a pacing gait.
        def lead(part):
            return (W['B_L_'+part][:-1,2,3]-W['B_R_'+part][:-1,2,3])
        corr=np.corrcoef(lead("Hand"),lead("Foot"))[0,1]
        print(c,"hand vs foot lead correlation",round(corr,4))
        assert corr<-.7



