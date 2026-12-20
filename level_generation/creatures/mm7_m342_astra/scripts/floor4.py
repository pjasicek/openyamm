"""Audit all nine MM7 bindings with the proposed settings kept in memory."""
from takes import P,sys,json
import yaml
from floor_audit import audit
path=P/'export/mm7_m342.glb'
s6=sys.argv[1:]==['s6']
if len(sys.argv)>1 and not s6:path=P/'work/s4/probe.glb'
installed=P.parents[2]/'assets_dev/worlds/mm7/models/actors.yml'
actors=[a for a in yaml.safe_load(installed.read_text())['actors'] if a['model']=='worlds/mm7/models/mm7_m342.glb']
assert len(actors)==9
for actor in actors:
    actor['model']=str(path)
    anim=actor['animation']
    anim.update(stride_length=1.28,run_stride_length=1.799)
    anim['look'].update(max_yaw_degrees=45,max_pitch_degrees=20)
res=audit('mm7',None,2.5,.01,actors=actors)
print(res[0],flush=True)
assert len(res)==9 and all(not row['problems'] for row in res)
if len(sys.argv)==1 or s6:(P/'review'/('s6' if s6 else 's4')/'floor.json').write_text(json.dumps(res,indent=2))
