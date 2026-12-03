"""Verify the rollback-to-final changes and bind all round-two evidence to the exact staged files."""
import json,re
import numpy as np
from review_mesh import Glb,P
from locomotion_capture import sha
before=P/'work/before_review2';review=P/'review';out=review/'round2';body=P/'export/mm7_m398.glb'
a,b=Glb(before/body.name),Glb(body)
assert sha(P/'actors_entries.yml')==sha(before/'actors_entries.yml')
for path in body.parent.glob('*.glb'):
    if path!=body:assert sha(path)==sha(before/path.name)
def channels(g,anim):
    result={}
    for c in anim['channels']:
        ss=anim['samplers'][c['sampler']];t=c['target'];k=(g.json['nodes'][t['node']]['name'],t['path'])
        result[k]=(ss.get('interpolation','LINEAR'),g.accessor(ss['input']),g.accessor(ss['output']))
    return result
changes={}
for x,y in zip(a.json['animations'],b.json['animations'],strict=True):
    assert x['name']==y['name'];c1,c2=channels(a,x),channels(b,y)
    different=[]
    for k in c1.keys()|c2.keys():
        if k not in c1 or k not in c2 or any(not np.array_equal(u,v) for u,v in zip(c1[k],c2[k])):
            different.append(' / '.join(k))
            assert x['name'] in ('Jog','Sprint') and re.fullmatch(r'Bip01 (Pelvis|[LR] (Thigh|Calf|Foot|Toe0))',k[0]),k
    changes[x['name']]=sorted(different)
assert [n for n,d in changes.items() if d]==['Jog','Sprint']
for x,y in zip(a.json['meshes'],b.json['meshes'],strict=True):
    assert x['name']==y['name']
    for px,py in zip(x['primitives'],y['primitives'],strict=True):
        assert px['material']==py['material'] and px['attributes'].keys()==py['attributes'].keys()
        for k in px['attributes']:assert np.array_equal(a.accessor(px['attributes'][k]),b.accessor(py['attributes'][k]))
        assert np.array_equal(a.accessor(px['indices']),b.accessor(py['indices']))
raw=json.loads((review/'gates/gates.json').read_text())
assert raw['status']=='PASS' and raw['assets'][0]['sha256']==sha(body)
gate=json.loads((review/'metrics/review1-receipt.json').read_text())
assert gate['body_sha256']==sha(body) and not any(gate['supplemental'].values())
for f,h in gate['sha256'].items():assert sha(P/f)==h,f
rows=json.loads((out/'engine-stances.json').read_text());assert len(rows)==12
for row in rows:
    label=row['asset'];condition='Jog' if row['condition'].startswith('Slow') else 'Sprint'
    case=P/'work/review2'/label/(row['tier']+'-'+condition)
    assert sha(case/'engine-poses.csv')==row['trace_sha256']
    assert sha(case/'pass.mp4')==row['source_video_sha256']
    log=(case/'game.log').read_text()
    assert re.search(r'VideoCapture: wrote .+pass\.mp4 \(\d+ frames, 0 dropped\)',log)
    assert ' at 30 fps ' in log and row['bound_clip'] in (case/'ai_trace.log').read_text()
    if label=='final':
        assert row['source_sha256']==sha(body) and row['rows_sha256']==sha(P/'actors_entries.yml')
        assert row['cooked_sha256']==sha(P/'work/stage/worlds/mm7/models/mm7_m398.glb')
files=[*out.glob('*.csv'),*out.glob('*soles.json'),out/'engine-stances.json',out/'filmstrip.jpg',out/'contact-sequence.jpg',review/'locomotion-real-speed.mp4',review/'metrics/review1-receipt.json']
(out/'receipt.json').write_text(json.dumps(dict(body_sha256=sha(body),rollback_sha256=sha(before/body.name),
    rows_sha256=sha(P/'actors_entries.yml'),changed_channels=changes,gate_status=raw['status'],hand_and_arrow_checks=gate['supplemental'],
    evidence_sha256={str(f.relative_to(P)):sha(f) for f in files}),indent=2)+'\n')
