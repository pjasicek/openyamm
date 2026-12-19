"""Final tuck of the under hand and close the guard in the chest frame."""
from poses import *
d=dict(np.load(w/'fitted.npz'))
d['weights']=W
frames=[]
for f,(x,r) in enumerate(zip(d['FidgetX'],d['FidgetR'])):
    t=np.clip(min(f-22,92-f)/11,0,1)
    t=t*t*(3-2*t)
    x[6:28]-=.011*r[3,:,1]*t
    x[35:57]+=.016*r[3,:,1]*t
    for i,angle,ids in [(9,-.345,[9,*range(12,28)]),(37,-.04,[37,38,*range(40,57)])]:
        m=rot(r[3,:,2],angle*t)
        x[ids]=(x[ids]-x[i])@m.T+x[i]
        r[ids]=m@r[ids]
    # Lead with the upper hand through the crossing.
    u=envelope(f,9,16,24,33)+envelope(f,81,89,96,103)
    for i,ids in [(8,[8,9,*range(11,28)]),(37,[37,38,*range(40,57)])]:
        m=rot(r[3,:,1],(-.385 if i==8 else -.231)*u-.15*envelope(f,11,16,18,22))
        x[ids]=(x[ids]-x[i])@m.T+x[i]
        r[ids]=m@r[ids]
    frames.append(skin(x,r))
np.save(w/'Fidget_skin.npy',np.asarray(frames,np.float32))
np.savez(w/'motion.npz',**d)
