"""Inspect the inner edges between successive hair rings and the world-space direction of the free ends."""
from contacts import *
surface=group(head+' Throat Wrap')[1]
def ends(h):
    axis=h[:,-1].mean(1)-h[:,-3].mean(1)
    return np.degrees(np.arctan2(axis[:,1],-axis[:,2]))
for c in clips:
    t,p,q,w=motion(c)
    worst=(-1,None);peak=(-np.inf,None);over=[]
    for i in range(len(t)):
        x=p(i);h=x[sel('Hair')].reshape(11,12,6,3)
        if c=='Standing':
            if i==0:rest=ends(h)
            # Sample between the rims as well. A straight chord over a
            # concavity can have air under it even when the rings touch.
            a=h[:,4:8];b=h[:,5:9]
            poly=(.5*(a+b)).reshape(-1,3)
            d=fast.nearest(poly,x,surface,.12)[0].reshape(11,4,6).min(2)*1000
            j,k=np.unravel_index(d.argmax(),d.shape)
            if d.max()>20:over.append(i)
            worst=max(worst,(d[j,k],(i,int(j),int(k)+4)))
        v=ends(h)-rest
        if v.max()>peak[0]:peak=(v.max(),(i,int(v.argmax())))
    if c=='Standing':print('keys over 20 mm',len(over))
    if c=='Standing':print('Standing largest mid-interval clearance mm %.3f, frame, lock (0-based), ring index'%worst[0],worst[1])
    print(c,'largest change in tip angle from rest in profile, degrees %.2f, frame and lock'%peak[0],peak[1])
