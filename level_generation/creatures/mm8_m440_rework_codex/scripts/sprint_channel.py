"""Transfer the revised Sprint root trajectory to the baked body and prove all other channels match."""
from fit import Glb,P,OUT,write
import numpy as np
new=Glb(OUT);g=Glb(P/'work/before-final-sprint.glb')
def tracks(g):
    out={}
    for a in g.json['animations']:
        for c in a['channels']:
            t=c['target'];out[a['name'],g.json['nodes'][t['node']]['name'],t['path']]=a['samplers'][c['sampler']]
    return out
a,b=tracks(new),tracks(g)
assert set(a)==set(b)
change=('Sprint','B_Pelvis','translation')
for key,v in a.items():
    old=b[key]
    assert np.array_equal(new.accessor(v['input']),g.accessor(old['input']))
    x=new.accessor(v['output']);y=g.accessor(old['output'])
    if key!=change:assert np.array_equal(x,y),key
    else:
        delta=y-x
        assert np.all(delta[:,[0,2]]==0) and -.000001<=delta[:,1].min() and .009<delta[:,1].max()<.022
        assert np.array_equal(x[0],x[-1])
        old['output']=g.append_accessor(x,'VEC3')
write(g,OUT)
