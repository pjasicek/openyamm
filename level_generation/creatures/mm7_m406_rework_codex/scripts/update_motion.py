"""Replace only the final animation accessors in an already baked review GLB."""
from common import *
from head_bob_fix import fix_gaits
from copy import deepcopy
sys.path.insert(0,str(ROOT.parents[2]/'tools'))
from merge_head_material import compact
g=Glb(EXPORT); h=Glb(ROOT/'work/final-motion.glb')
assert g.json['nodes']==h.json['nodes']
lookup={}
g.json['animations']=deepcopy(h.json['animations'])
for clip in g.json['animations']:
    for s in clip['samplers']:
        for k in ('input','output'):
            key=s[k]
            if key not in lookup: lookup[key]=g.append_accessor(h.accessor(key),h.json['accessors'][key]['type'])
            s[k]=lookup[key]
g.json,g.bin=compact(g.json,g.bin); g.json['buffers'][0]['byteLength']=len(g.bin)
fix_gaits(g).write(EXPORT)
