"""Generate all LODs from the actual body, preserving the grip pads and five curled fingertips during decimation."""
from pathlib import Path
import copy
import json
import numpy as np
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parents[2]/'tools'))
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from build_actor_lods import generate
from glb_pose import Glb,Model
g=Glb(P/'work/atlas.glb')
points=json.loads((P/'scripts/grip_anchors.json').read_text())
assert len(points)==46
# A three-vertex sole loses heel/toe separation at distance. Keep the actual flat patch at every level.
body=Model(g); mesh=body.primitives[0]
xyz=mesh['positions']
names=np.array([g.json['nodes'][i]['name'] for i in body.joints])[mesh['joints']]
for side in ('Left','Right'):
    weight=(np.isin(names,[side+'Foot',side+'ToeBase'])*mesh['weights']).sum(1)
    sole=xyz[weight>.3]
    sole=np.unique(sole[sole[:,1]<=sole[:,1].min()+.008],axis=0)
    assert len(sole)>=4
    points.extend((sole[:,[0,2,1]]*[1,-1,1]).tolist())
doc=g.json
mapping=copy.deepcopy(doc['meshes'][0]['primitives'][0]['extensions'])
doc['meshes']=doc['meshes'][:1]
doc['meshes'][0].pop('extras',None)
doc.pop('animations',None)
tmp=P/'work/lod_input.glb';g.write(tmp)
out=P/'work/lods_generated.glb'
generate(tmp,out,'Cleric',ratios=(.49,.195,.095),max_influences=4,protected_points=points)
result=Glb(out)
for i in range(4):
    for primitive in result.json['meshes'][i]['primitives']:
        primitive['extensions']=copy.deepcopy(mapping)
result.write(P/'work/atlas_lods.glb')
print(len(points),'grip and sole points protected',flush=True)

