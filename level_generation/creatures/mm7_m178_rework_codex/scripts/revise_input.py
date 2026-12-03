"""Carry the revised support track into the fully painted body without resampling any other clip."""
from common import *
from copy import deepcopy
from merge_head_material import compact
g=Glb(ROOT/'work/second-fit.glb');fresh=Glb(ROOT/'work/grounded3.glb')
assert [v['name'] for v in g.json['nodes']]==[v['name'] for v in fresh.json['nodes']]
clip=deepcopy(next(a for a in fresh.json['animations'] if a['name']=='Jog'))
indices={}
for s in clip['samplers']:
    for k in ('input','output'):
        ai=s[k]
        if ai not in indices:indices[ai]=g.append_accessor(fresh.accessor(ai),fresh.json['accessors'][ai]['type'])
        s[k]=indices[ai]
g.json['animations'][next(i for i,a in enumerate(g.json['animations']) if a['name']=='Jog')]=clip
g.json,g.bin=compact(g.json,g.bin);g.write(ROOT/'work/revised-support.glb')
