import attach,numpy as np
v,f,_,_=attach.crossbow(); print('xbow',v.min(0),v.max(0))
for z in np.arange(-.45,.4,.05):
    m=np.abs(v[:,2]-z)<.03; m&=np.abs(v[:,0])<.05
    if m.any(): print(round(z,2),v[m].min(0).round(3),v[m].max(0).round(3))
for n in ('string_l','string_r','bolt'): v=attach.simple(n)[0]; print(n,v.min(0),v.max(0))
