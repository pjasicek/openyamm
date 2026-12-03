from common import *
import yaml,json
sys.path.insert(0,str(SHARED/'postprocess'))
import stride_audit, gait_audit, floor_audit
rows=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
m=Model(Glb(EXPORT))
strides={}
for c in ['Walking','Sprint']:
    stride,contact=stride_audit.measure(m,c); feet=stride_audit.measure_feet(m,c); strides[c]=round(stride,4)
    print(c,'stride',stride,'foot joint stride',feet,'contact',contact,flush=True)
for a in rows:
    anim=a['animation']
    anim['upper_body_root']='Bip01 Spine'
    anim['look']['nodes']=['Bip01 Neck','Bip01 Head']
    # The boot targets use the accepted strides. The rolling heel makes the ankle a shorter path than the sole.
    assert abs(strides['Walking']/anim['stride_length']-1)<.01 and abs(strides['Sprint']/anim['sprint_stride_length']-1)<.01
(ROOT/'integration/mm6_actors.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
for row in rows: row['model']=str(EXPORT)
for name,results in [('floor',floor_audit.audit('mm6','FighterLeath*',2.5,.01,rows)),('gait',gait_audit.audit('mm6','FighterLeath*',rows)),('gait_maw',gait_audit.audit('mm6','FighterLeath*',rows,'maw')),('stride',stride_audit.audit('mm6','FighterLeath*',.10,rows))]:
    (ROOT/f'review/gates/{name}.json').write_text(json.dumps(results,indent=2))
    print(name,results,flush=True)
