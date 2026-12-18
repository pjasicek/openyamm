"""Use the house CLI on copies of the three descriptors at the proposed scale."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/postprocess'))
import gait_gate
bindings=json.loads((P/'work/scratch_bindings.json').read_text())['actors']
model=Path(bindings[0]['model'])
assert len(bindings)==3 and model==P/'export'/(P.name+'.glb')
assert all(b['model']==str(model) and b['scale']==105.656395358897 for b in bindings)
# --set can override animation fields only. Supply the scratch descriptors for scale as well.
def scratch(world,name):
    assert world=='mm6' and name==model.name
    return bindings,bindings

gait_gate.bindings=scratch
sys.argv=['gait_gate.py','--world','mm6','--model',model.name,'--candidate',str(model),'--set','walking=Walking']
for key in ('run','stride_length','run_stride_length','upper_body_root'):
    sys.argv.extend(['--set',f"{key}={bindings[0]['animation'][key]}"])
print(*sys.argv,flush=True)
sys.exit(gait_gate.main())
