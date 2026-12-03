import json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb,Model
baseline=sys.argv[1:]==['before']
assert not sys.argv[1:] or baseline
m=Model(Glb(P/('work/before_rework' if baseline else 'export')/'mm7_m302.glb'))
w=m.world({})
by={n['name']:w[i] for i,n in enumerate(m.glb.json['nodes'])}
hands={}
for s in 'LR':
    upper,fore,hand=[by[f'B_{s}_{n}'] for n in ('UpperArm','Forearm','Hand')]
    # Anatomical hinge crosses the upper-arm direction with the model's forward direction.
    hinge=np.cross(fore[:3,3]-upper[:3,3],[0,0,1.]);hinge/=np.linalg.norm(hinge)
    hands[s]={'elbow_hinge_axis':(upper[:3,:3].T@hinge).tolist(),
              'fingers':[f'B_{s}_Finger{i}' for i in range(5)]}
config=dict(version=1,clips=dict(rest=['Standing'],walk=['Walking'],run=['Jog'],attack=[]),hands=hands,
            props=[dict(name='club',file=('../../../assets_source/worlds/mm7/models/mm7_m302_club.glb' if baseline else 'export/mm7_m302_club.glb'),node='Sword',
                        kind='other',grip_point=[0,0,0],tip=[0,.49,0],hands=[dict(side='R')],
                        grip_surface={'bounds':[[-.065,-.065,-.073],[.065,.065,.09]]})],
            cloth=[],posture={'*':dict(pelvis_min_m=.40,pelvis_max_m=.78,trunk_lean_deg=40),
                               'Death':dict(pelvis_min_m=.025,pelvis_max_m=.78,trunk_lean_deg=165),
                               'Dead':dict(pelvis_min_m=.025,pelvis_max_m=.35,trunk_lean_deg=165)},
            previous_counts={'body':{'colour':[8755,4376,2188,1092],'shadow':[8755,4376,2188,1092]}})
(P/('before_gates.json' if baseline else 'gates.json')).write_text(json.dumps(config,indent=2))
