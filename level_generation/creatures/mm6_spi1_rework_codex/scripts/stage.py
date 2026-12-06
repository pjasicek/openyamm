"""Finish the multi-walled shadow casters, audit the submitted bytes and build the private desktop mount."""
from common import P,OUT,REPO
import subprocess,sys
def run(script,*args,log=None):
    cmd=[sys.executable,str(script),*map(str,args)]
    if log is None:subprocess.run(cmd,check=True)
    else:
        with (P/'review/logs'/log).open('w') as stream:subprocess.run(cmd,stdout=stream,check=True)
shared=P.parent/'claude_shared'
run(P/'scripts/caster.py',P/'work/rooted.glb',OUT)
run(REPO/'level_generation/decorations/mm8_3d/animated/scripts/check_winding.py',OUT,log='winding.log')
run(shared/'detached_parts_audit.py',OUT,'--json',P/'review/after/attachments.json',log='attachments.log')
run(shared/'motion_audit.py',OUT,'--out',P/'review/after')
run(shared/'texture_quality.py',OUT,'--json',P/'review/after/texture.json')
run(P/'scripts/cook.py')
run(shared/'postprocess/gait_gate.py','--model',OUT.name,'--world','mm6','--candidate',OUT,log='gait.log')
