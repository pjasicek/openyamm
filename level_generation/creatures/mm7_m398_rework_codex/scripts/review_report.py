"""Write the per-gate comparison and bind the screens and machine reports to these exact exports."""
from pathlib import Path
import csv
import hashlib
import json
import sys

P=Path(__file__).resolve().parents[1]
metrics=P/'review/metrics'
load=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
prior=load(P/'work/before_review1/gates.json')
now=load(P/'review/gates/gates.json')
exports=load(metrics/'review1-exports.json')
for asset in now['assets']:
    p=Path(asset['path'])
    assert asset['sha256']==sha(p)==exports[p.name]['export_sha256']
checks=sorted({r['gate'] for report in [prior,now] for r in report['gates'] if r['status'] in ('FAIL','UNVERIFIED','ERROR')})
with (metrics/'review1-comparison.tsv').open('w',newline='') as stream:
    writer=csv.writer(stream,delimiter='\t')
    writer.writerow(['gate','first_failed','first_worst','round1_failed','round1_worst','threshold','comparison','clip','lod','region'])
    for gate in checks:
        values=[]
        for report in [prior,now]:
            rows=[r for r in report['gates'] if r['gate']==gate and r['worst'] is not None]
            worst=max(rows,key=lambda r: (r['worst']-r['threshold'])*(1 if r['comparison']=='<=' else -1))
            values+= [sum(r['status']=='FAIL' for r in rows),round(worst['worst'],5)]
        writer.writerow([gate,*values,*[worst[k] for k in ('threshold','comparison','clip','lod','region')]])
ref=sha(P/'export/mm7_m398.glb')
mount=load(metrics/'arrow-mounts.json');assert mount['body_sha256']==ref
game=load(P/'review/arena_mm7/review1/receipt.json')
assert game['source_sha256']=={p:d['export_sha256'] for p,d in exports.items()}
view=load(metrics/'viewer-check.json');assert view['switched']==36 and not view['failed'] and not view['consoleErrors']
assert len(list((P/'review/captures').glob('*.png')))==12
clips=load(P/'work/before_review1/clips.json')
clips['source_sha256']=exports['mm7_m398.glb']['source_sha256']
clips['export_sha256']=ref
clips['stride']={r['clip']:{k:r[k] for k in ('measured','contact','feet','trusted')} for r in load(metrics/'stride.json')}
strike=next(r for r in now['gates'] if r['gate']=='blow_speed_fraction' and r['lod']=='colour0')
clips['roles'].pop('blade',None)
clips['blade']={'bound_impact_s':.75,'measured_s':strike['time_s'],'speed_fraction':strike['worst']}
(metrics/'clips.json').write_text(json.dumps(clips,indent=2)+'\n')
items=[P/'actors_entries.yml', P/'gates.json',metrics/'review1-exports.json',metrics/'arrow-anchors.json',
       metrics/'staging.json',metrics/'floor.json',metrics/'gait.json',metrics/'stride.json',metrics/'preservation.json',
       P/'review/arena_mm7/review1/model-opens.txt',*(P/'review').glob('tier-*.png'),*(P/'review/captures').glob('*.png'),*(P/'review/arena_mm7/review1').glob('*tier_*.png'),
       P/'review/arena_mm7/review1/tiers.png', P/'review/arena_mm7/review1/receipt.json', P/'review/lod-silhouettes.png',P/'review/prop-silhouettes.png',metrics/'prop-silhouettes.json', P/'review/gates/gates.json',metrics/'arm-hand.json',metrics/'comparison.json',metrics/'atlas.json',
       metrics/'material-paths.json',metrics/'review1-comparison.tsv',metrics/'clips.json',metrics/'lod-silhouettes.json',metrics/'arrow-mounts.json',metrics/'native-timing.json',
       metrics/'engine-binding.txt',metrics/'engine-regression.txt',metrics/'winding.txt',metrics/'viewer-check.json']
hand=load(metrics/'arm-hand.json')
totals=dict(hand_frames_over_1cm=sum(side['frames_hand_over_1cm'] for clip in hand['clips'].values() for side in clip.values()),
            missing_arrow_contacts=sum(row['samples']-row['plate_contact_frames'] for row in mount['rows']),
            stray_arrow_intersections=sum(row['stray_intersections'] for row in mount['rows']),
            sword_arrow_intersections=sum(row['sword_intersections'] for row in mount['rows']))
receipt=dict(supplemental=totals,body_sha256=ref,exports={p:d['export_sha256'] for p,d in exports.items()},shared_gate=now['status'],
             sha256={str(p.relative_to(P)):sha(p) for p in items})
(metrics/'review1-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
if any(totals.values()):
    sys.exit('Supplemental checks: '+str(totals))
