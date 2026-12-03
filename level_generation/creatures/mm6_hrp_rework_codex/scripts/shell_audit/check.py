from pathlib import Path
import json,os,sys
from detached_parts_audit import audit
P=Path(__file__).resolve().parents[2];out=P/'review/motion'
for label,path in [('after',P/'export/mm6_hrp.glb'),('before',P/'work/before_rework/mm6_hrp.glb')]:
    for level in range(4):
        os.environ['A10_MESH']=str(level)
        report=audit(path,fps=8.0,log=lambda *x:None)
        (out/f'shell_{label}_lod{level}.json').write_text(json.dumps(report,indent=2,default=str))
        print(label,level,report['components'],[(k,v['worst']['gap']) for k,v in report['parts'].items()],flush=True)
