"""Move the frozen head around its crown, leaving triangulation, UVs and weights untouched."""
import numpy as np,json
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
src=w.parent/'review/before_4'
surface=dict(np.load(src/'surface.npz'))
sec=json.loads((w/'sections.json').read_text())
v=surface['v']
delta=np.zeros_like(v)
delta[:sec['head']]=.07*(v[:sec['head']]-[0,-33,1770])
ear=np.unique(surface['tri'][surface['tag']=='Earring'])
delta[ear]=.07*(v[ear]-[0,-33,1770])
for i,r in enumerate(sec['neck']):
    delta[r]=.07*(v[r]-[0,-33,1770])*[0,.62,.86]*[.91,.54,.24,0][i]
for i,r in enumerate(sec['fall']):
    delta[r]*=np.interp(i,[0,1,2,3,5],[1,.93,.58,.35,0])
    delta[r,1]+=np.interp(i,[0,1,3,6,9],[0,1,12,5,0])
# Even out the turn between the short strands and the long fall.
delta[2002:2006,2]+=[6,10,7,5]
delta[2002:2006,1]-=[5,4,2,1]
delta[2006:2011,2]+=[6,7,6,4,2]
delta[2044:2051,2]-=[1,3,4,4,3,2,1]
delta[2041:2044,2]+=[2,4,2]
v+=delta
assert abs(v[:,2].max()-1770)<.01
np.savez(w/'surface.npz',**surface)
from bind import bind,T,weight,bones
d=dict(np.load(src/'bound.npz'))
assert np.array_equal(T,d['tri']) and np.allclose(weight,d['W']) and bones==list(d['names'])
assert abs((bind-d['v']*1000)-delta).max()<.001
d['v']=(bind*.001).astype(d['v'].dtype)
np.savez(w/'bound.npz',**d)
for part in ['body','head']:
    a=dict(np.load(src/(part+'_uv.npz')))
    a['positions']=d['v'][T[a['which']]]
    np.savez(w/(part+'_uv.npz'),**a)
