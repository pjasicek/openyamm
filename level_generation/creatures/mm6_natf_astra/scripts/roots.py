"""Distance from each vane attachment to the centreline of the lowest cord."""
import numpy as np
from stage import sample
from contact import s, gap, topo
cord=np.where(s.labels=='Waist')[0][:48].reshape(16,3)
roots=np.where(s.labels=='HipFur')[0].reshape(44,10)[:,8]
def spacing(v):
    c=v[cord].mean(1)
    d=np.roll(c,-1,axis=0)-c
    r=v[roots,None]-c
    t=np.clip((r*d).sum(2)/(d*d).sum(1),0,1)
    return 1000*np.linalg.norm(r-d*t[:,:,None],axis=2).min(1)
rest=spacing(s.v[:,:3])
sides=rest<12
assert sides.sum()==35
print('At belt',sides.sum(),'in front V',sum(~sides),'rest mm',rest.round(1))
for k in s.clips:
    s.load(k)
    a=np.array([spacing(s.pose(i)) for i in range(len(s.t))])
    assert np.isfinite(a).all() and a.shape==(len(s.t),44)
    assert a[:,sides].max()<6, k  # Inside the lowest cord's inscribed radius
    print(k,'largest separation mm, side/back',round(a[:,sides].max(),2),
          'V',round(a[:,~sides].max(),2),'largest increase over rest',round((a-rest).max(),2))

# Sprint f14 is the closest approach to the raised panel. Check both intervals around it.
s.load('Sprint')
panel=topo(s.f,np.isin(s.labels,['Panel.L','Edging.L']))
hip=topo(s.f,np.char.startswith(s.labels,'HipFur'))
distances=[]
for frame in np.linspace(13,15,65):
    transform=sample(s,np.interp(frame,np.arange(len(s.t)),s.t))
    v=s.pose(None,np.array([transform(n) for n in s.names])@s.ib)
    d,h=gap(v,panel,hip,{})
    assert h==0, (frame,h)
    distances.append((float(d),float(frame)))
print('Sprint panel f13–15, 65 samples, no crossings. Minimum mm and frame',min(distances))
