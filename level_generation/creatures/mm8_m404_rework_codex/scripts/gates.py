"""Run the shared Blender gate on the private source selected on the command line."""
from pathlib import Path
import runpy,sys
p=Path(__file__).resolve().parents[1]
side=sys.argv[-1]
source=(p/'work/before_rework' if side=='before' else p/'export')/'mm8_m404.glb'
config=p/'gates.json'
if side=='after':
    import json,numpy as np
    sys.path.insert(0,str(p.parent/'claude_shared/gates'))
    import run_gates as gg
    prior=gg.Glb(p/'work/before_rework/mm8_m404.glb')
    final=gg.Glb(source);doc=json.loads(config.read_text())
    repairs=p/'work/correction1/cloth-regions.json'
    if repairs.exists():doc['lod_regions']=json.loads(repairs.read_text())
    for arm in 'LR':
        bone=f'B_{arm}_UpperArm'
        a=prior.rest[prior.names[bone],:3,:3];b=final.rest[final.names[bone],:3,:3]
        hinge=np.linalg.solve(b,a@np.array([0.,0.,-1.]))
        doc['hands'][arm]['elbow_hinge_axis']=(hinge/np.linalg.norm(hinge)).tolist()
    config=p/'gates-after.json';config.write_text(json.dumps(doc,indent=2)+'\n')
sys.argv=['run_gates.py','--',str(source),'--config',str(config),'--out',str(p/'review'/side/'body-gates')]
runpy.run_path(str(p.parent/'claude_shared/gates/run_gates.py'),run_name='__main__')
