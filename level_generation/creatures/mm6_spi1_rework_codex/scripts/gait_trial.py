"""Copy an updated local gait onto the already painted shoulder trial for quick physical checks."""
from common import P
from glb import Glb
dest=Glb(P/'work/shoulder.glb')
rig=Glb(P/'work/rig.glb')
for a,b in zip(dest.doc['animations'],rig.doc['animations']):
    if a['name'] not in ['Walk2','Run2','Sprint']:continue
    assert a['channels']==b['channels']
    inputs=set()
    for x,y in zip(a['samplers'],b['samplers']):
        if x['input'] not in inputs:
            dest.set_accessor(x['input'],rig.accessor(y['input']))
            inputs.add(x['input'])
        dest.set_accessor(x['output'],rig.accessor(y['output']))
dest.save(P/'work/lanes.glb')
