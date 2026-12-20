from export5b import *
from floor_audit import audit
import yaml

if 's6' in sys.argv:
    from shoulder6 import candidate,out
rows=yaml.safe_load((P/'review/s4/actors.yml').read_text())['actors']
for row in rows:
    row['model']=str(candidate)
    row['attachments'][0]['model']=str(W/'before_install/mm7_m406_sword.glb')
results=audit('mm7',None,2.5,.01,actors=rows)
(out/'floor.json').write_text(json.dumps(results,indent=2))
assert len(results)==3 and not any(r['problems'] for r in results),results
