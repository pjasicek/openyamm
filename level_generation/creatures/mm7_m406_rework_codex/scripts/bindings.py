from common import *
import yaml,json
sys.path.insert(0,str(SHARED/'postprocess'))
import stride_audit, gait_audit, floor_audit
rows=yaml.safe_load((BEFORE/'mm7_actors.yml').read_text())
m=Model(Glb(EXPORT))
strides={}
for c in ['Walking','Jog','Sprint']:
    stride,contact=stride_audit.measure(m,c); feet=stride_audit.measure_feet(m,c); strides[c]=round(stride,4)
    print(c,'stride',stride,'foot joint stride',feet,'contact',contact,flush=True)
for a in rows:
    anim=a['animation']; anim.update(upper_body_root='Bip01 Spine',stride_length=strides['Walking'],run_stride_length=strides['Jog'],sprint_stride_length=strides['Sprint'])
    anim['look']['nodes']=['Bip01 Neck','Bip01 Head']
    for role in anim['events']: anim['events'][role]['impact']=.75
(ROOT/'integration/mm7_actors.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
for row in rows: row['model']=str(EXPORT)
for name,results in [('floor',floor_audit.audit('mm7','Swordsman*',2.5,.01,rows)),('gait',gait_audit.audit('mm7','Swordsman*',rows)),('stride',stride_audit.audit('mm7','Swordsman*',.10,rows))]:
    (ROOT/f'review/gates/{name}.json').write_text(json.dumps(results,indent=2))
    print(name,results,flush=True)
