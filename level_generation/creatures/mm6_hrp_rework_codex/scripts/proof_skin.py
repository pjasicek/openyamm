from pathlib import Path
import json,os,subprocess,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts/shell_audit'))
from detached_parts_audit import audit
os.environ['A10_MESH']='3'
for step in range(2):
    result=audit(P/'export/mm6_hrp.glb',fps=8.,log=lambda *x:None)
    (P/'work'/f'far-root-proof-{step}.json').write_text(json.dumps(result,default=str))
    if not result['parts']:break
    if step==0:
        subprocess.run([sys.executable,P/'scripts/skin_paths.py','--firm'],check=True)
