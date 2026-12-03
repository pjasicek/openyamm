"""One front-view envelope for original, v1 and corrected living clips, including the complete swung club."""
from pathlib import Path
import json,sys
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
prop=Glb(P/'export/mm7_m302_club.glb')
points=prop.accessor(prop.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])
lo=np.full(3,np.inf);hi=-lo
for folder in ('work/before_rework','work/review1_before/export','export'):
    m=Model(Glb(P/folder/'mm7_m302.glb'))
    j=next(i for i,v in enumerate(m.glb.json['nodes']) if v['name']=='Sword')
    for role in ['Standing','Walking','Jog','Hit','Fidget']:
        dur=max(m.clip_times(role))
        for t in np.linspace(0,dur,int(np.ceil(48*dur))+1):
            w=m.world(m.sample(role,t));xyz=m.skinned_positions(w)[0][0]
            club=points@w[j,:3,:3].T+w[j,:3,3]
            lo=np.minimum(lo,np.minimum(xyz.min(0),club.min(0)));hi=np.maximum(hi,np.maximum(xyz.max(0),club.max(0)))
(P/'review/camera.json').write_text(json.dumps(dict(min=lo.tolist(),max=hi.tolist(),clips=['Standing','Walking','Jog','Hit','Fidget'],hz=48),indent=2))
