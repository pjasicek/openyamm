"""Write the reviewed candidate's measured tables, current file identities, and handoff receipt."""
from revision_common import *
from collections import Counter
import re,urllib.request,yaml
def read(p):return json.loads(Path(p).read_text())
rev=ROOT/'review';post=rev/'after';pre=rev/'before';cook=read(post/'cook.json');contract=read(rev/'contract.json');final=read(post/'body-gates/gates.json')
rec=read(V/'failure-reconciliation.json');gait=read(V/'contacts.json');ds=read(post/'dense.json');old=read(ARCH/'dense.json');engine=read(V/'engine-ground.json')
eyes=read(V/'cooked-eye-sampling.json');art=read(post/'atlas.json')[0]['materials'][0];score=read(post/'score.json');over=read(post/'overlaps.json')
package=ROOT/'export/desktop/worlds/mm7/models';source=sha(EXPORT);built=sha(package/BODY.name);url='http://127.0.0.1:8912/level_generation/creatures/mm7_m178_rework_codex/review/viewer/'
assert len(rec['entries'])>=393 and source==gait['source']==rec['source_sha256']==cook['source']==contract['models']['after']['sha']==final['assets'][0]['sha256']
assert read(V/'verified-source.json')['source_sha256']==source and read(V/'verified-cook.json')['source_sha256']==built
assert built==cook['body']==sha(ROOT/'work/stage/roots/after/worlds/mm7/models'/BODY.name)
assert {f.name:sha(f) for f in (package/'textures').glob('*.oytex')}==cook['textures']
d=read(V/'immutable.json')
for f,h in d.items():assert sha(ROOT/f)==h
for f,h in contract['production'].items():assert sha(REPO/f)==h
assert all(x['source_sha256']==source and x['cooked_sha256']==built for x in engine if x['label']=='revision')
assert len(engine)==24 and all(x['actual_eye_pixels']>=0 and x['cook']==built for x in eyes['revision'].values())
assert read(V/'clearance-frames.json')['source']==read(V/'joint-spans.json')['source']==source
assert '276 descriptors on 71 models, 0 refused' in (post/'validator.log').read_text() and '647 descriptors on 185 models, 0 failed' in (post/'regression.log').read_text() and 'passed=1 failed=0' in (post/'regression.log').read_text()
assert all(read(rev/'game/after'/place/'receipt.json')['sha256']==built for place in ('out','in','charge','combat','pursuit','gait'))
combat=(rev/'game/after/combat/engine.log').read_text();fired={}
for mid in (220,221,222):
    fired[mid]=sorted(set(re.findall(fr'monster={mid} .*?event=impact detail="(\w+) ',combat)))
    assert all(v in fired[mid] for v in ('attack1','spell1',*(('spell2',) if mid>220 else ()))),(mid,fired[mid])
vw=read(rev/'logs/viewer-check.json');assert not vw['failed'] and not vw['consoleErrors'] and vw['ready']=='true' and source[:12] in read(rev/'viewer/manifest.json')['models'][0]['after']
assert urllib.request.urlopen(url,timeout=10).status==200 and set(over)==set(ds) and all(len(r)==8 for r in over.values())
assert all(x['samples']>=481 for x in ds.values()) and all(x['phases']>=721 for x in gait['sampling'].values())
txt=['# First correction measurements','',f'Final source `{source}`. Desktop `{built}`. [The parent measurements](../../work/review1-before/MEASUREMENTS.md) and [installed baseline](../../work/before_rework/) provide the comparison.','',
'## Body, skin and motion','',
'| Measure | Installed | Archived parent | Revision |','|---|---:|---:|---:|',
f'| Attack / MM9 | 1.58 | 1.38 | {score["motion_ratio"]:.2f} |',f'| Worst deformation above Standing, pp | 12.5 | 11.6 | {score["deform_worst"]["excess_pct"]:.1f} |',
f'| Near atlas, % | 40.9 | 63.4 | {art["atlas_pct"]:.1f} |',f'| Fragmented area, % | 5.8 | 0.6 | {art["fragment_surface_pct"]:.1f} |',
f'| Whole desktop bundle, bytes | 9,268,806 | 9,171,372 | {cook["glb_bytes"]+cook["oytex_bytes"]:,} |',
'| Colour triangles | 6981 / 3489 / 2094 / 1116 | 6755 / 3357 / 2010 / 1074 | '+' / '.join(map(str,contract['models']['after']['triangles'][:4]))+' |',
f'| Common failures | 686 | 393 | {final["counts"].get("FAIL",0)} |','',
'## Toe and pad support','',
'Signed +Z travel and +Y floor in source coordinates. Each row uses the same skinned vertices over the complete loading interval, including across the loop seam. The percentages below are durations of actual pad contact below 10 mm. Gait rates come from the live rows. Raw clips use their original unbound source travel. [All absolute minima, maxima, contact intervals and eight meshes](contacts.json) · [Installed](installed-contacts.json) · [Parent](parent-contacts.json).','',
'| Clip | Parent toe L/R, mm | Revised toe L/R, mm | Revised pad L/R, mm | Pad load L/R, % | Transition, mm |','|---|---|---|---|---|---:|']
for clip in ('Walk2','Jog','Walking','Running'):
    item=gait['data'][clip]['0'];fmt=lambda vals:' / '.join(f'{v:.1f}' for v in vals)
    txt.append('| '+' | '.join([clip,fmt(old[clip]['lods']['0']['foot'][s]['slip_mm']['toe'] for s in 'LR'),fmt(item[s]['toe']['same_vertex_drift_mm'] for s in 'LR'),fmt(item[s]['pad']['same_vertex_drift_mm'] for s in 'LR'),fmt(100*item[s]['pad']['loaded_fraction'] for s in 'LR'),f'{item["max_gap_mm"]:.1f}'])+' |')
txt+=['','| Clip | Colour3 transition, mm | Shadow3 transition, mm | Worst toe span over eight meshes, mm | Least loaded pad across sides and meshes, % |','|---|---:|---:|---:|---:|']
for clip in ('Walk2','Jog','Walking','Running'):
    ls=gait['data'][clip]
    worst=max(r[s]['toe']['maximum_pairwise']['drift_mm'] for r in ls.values() for s in 'LR')
    duty=min(r[s]['pad']['loaded_fraction'] for r in ls.values() for s in 'LR')
    assert all(r[s][k]['loaded_fraction']>0 for r in ls.values() for s in 'LR' for k in ('pad','toe','heel'))
    txt.append(f"| {clip} | {ls['3']['max_gap_mm']:.1f} | {ls['7']['max_gap_mm']:.1f} | {worst:.2f} | {duty*100:.1f} |")
txt+=['','The far reduction changes the transition silhouette. Walk2 has a larger support gap on colour3 than on colour0. Raw Running’s maximum displacement from first contact and its maximum displacement between any two loaded positions are separately recorded, including the vertex IDs and both phases. No gait row has a zero-duration toe or pad plant.']
txt+=['','## Actual game travel','', 'The pinned game submitted each actor’s world transform, clip index and clip time. Each recorded sample uses its actual scale and rotation. Columns give the worst same-vertex travel in a complete loaded pad or toe interval. The root/phase column is the independent root-travel discrepancy over that same interval, including the simulation and render quantisation. [Recorded passes at 1×](game-side-1x.mp4) · [Phase-matched images](game-phases.jpg) · [Measurements and source recordings](engine-ground.json).','',
'| Rules | Tier | Clip | Speed, units/s | Game interval, s | Distance, units | Rate | Parent worst, mm | Revision worst, mm | Root/phase, mm |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
for x in [r for r in engine if r['label']=='revision']:
    match=next(r for r in engine if r['label']=='parent' and all(r[k]==x[k] for k in ('rule','tier','clip')))
    peak=lambda row:max((q['worst'] for q in row['markers'].values()),key=lambda z:z['drift_mm'])
    a,b=peak(match),peak(x);txt.append(f"| {x['rule']} | {x['tier']} | {x['clip']} | {x['speed_units_s']:.1f} | {x['real_s']:.3f} | {x['distance_units']:.1f} | {x['measured_clip_rate']:.3f} | {a['drift_mm']:.1f} | {b['drift_mm']:.1f} | {b['root_phase_span_mm']:.1f} |")
txt+=['','## Floor, crown and release','',
'The torso and head keep the fitted parent motion. [Joint-length check on the actual skin skeleton](joint-spans.json). Distances below are model millimetres. Steps and accelerations use actual game playback rates, measured at 48 Hz across the seam. [All crown, chest, pelvis and tail-tip vectors by rate](../after/dense.json) · [Standard](../after/gait-standard.json) · [MAW](../after/gait-maw.json) · [Independent stride](../after/stride.json).','',
'| Clip | Lowest vertex, mm | Time, s | Crown XYZ range, mm | Chest XYZ, mm | Pelvis XYZ, mm | Head pitch, ° |','|---|---:|---:|---|---|---|---|']
for c,r in ds.items():
    q=r['lods']['0'];format3=lambda vs:' / '.join(f'{z:.1f}' for z in vs)
    txt.append('| '+' | '.join([c,f'{q["floor_mm"]:.2f}',f'{q["floor_at"]:.4f}',*[format3(q['landmarks'][k]['excursion_mm']) for k in ('crown','chest','pelvis')],format3(r['head_pitch_deg'])])+' |')
a=ds['Attack'];txt+=['',f"Right wrist peak {a['R']['peak_m_s']:.2f} m/s at {a['R']['peak_s']:.4f} s, {a['R']['at_impact_m_s']:.2f} m/s at 0.886 s. Left wrist peak {a['L']['peak_m_s']:.2f} m/s at {a['L']['peak_s']:.4f} s, {a['L']['at_impact_m_s']:.2f} m/s at impact. Standing right reach is {100*contract['models']['after']['poses']['Standing 0']['R']['reach_height']:.1f}% of standing height.",'',
'## Cooked eye sampling','',
'The protected class comes from the original painted eye UVs. Surface transfer retains triangle IDs, barycentric coordinates, signed distance and normal alignment. The renderer reorders cooked triangles, so the audit rematches all three positions and UVs before checking visibility. The table counts eye-labelled screen pixels and BC7 trilinear weights exceeding 10%. A projected eye smaller than one pixel can have zero identified pixel centres. The full receipt reports every mip, the base-level test, signed concordance and mixed filter footprints. [Matched enlarged palettes](eyes.jpg) · [Per-mip measurements](cooked-eye-sampling.json) · [Original triangle correspondence](eye-transfer.json).','',
'| LOD | Actor height, px | Eye pixel centres | Parent above 10%, % | Revision above 10%, % | Revision visible base samples above 10%, % |','|---|---:|---:|---:|---:|---:|']
for l,x in eyes['revision'].items():
    y=eyes['parent'][l];pr=lambda a:f'{a["over_tenth_pct"]:.2f}' if a else 'unresolved'
    txt.append(f"| {l} | {x['whole_actor_px']} | {x['actual_eye_pixels']} | {pr(y['actual_eye_filter'])} | {pr(x['actual_eye_filter'])} | {pr(x['levels']['0'])} |")
txt+=['','## Common gates and remaining findings','',
f"Raw result **{final['status']}**, with {final['counts']}. All 393 original alarms retain their original value, threshold, time and LOD alongside installed and revised readings. Newly failing and unverified rows are included. An open native pose or ratio remains open for the coordinator. [Full raw gates](../after/body-gates/gates.json) · [Grouped comparison](failure-groups.csv) · [Row reconciliation](failure-reconciliation.json) · [Worst poses](gate-poses.jpg).",'',
'Exact triangle-pair counts cover all ten clips and eight on-screen and shadow meshes. Signed vertex/triangle tests independently check the measured original and revised contact extrema. [All posed crossings](../after/overlaps.json) · [Exact neighbours of each original contact](clearance-frames.json) · [Signed geometry](signed.json) · [Action close-ups](contact-neighbours.jpg).','']
txt+=['| Common rule | Installed failures | Parent failures | Revision failures | Unverified | Worst current result | Limit | Clip and side | Time, s | Mesh |',
      '|---|---:|---:|---:|---:|---:|---:|---|---:|---|']
baseline_gates=read(pre/'body-gates/gates.json');parent_gates=read(ARCH/'gates.json')
for gate in sorted({r['gate'] for d in (parent_gates,final) for r in d['gates'] if r['status'] in ('FAIL','UNVERIFIED')}):
    counts=[sum(r['gate']==gate and r['status']=='FAIL' for r in d['gates']) for d in (baseline_gates,parent_gates,final)]
    bad=[r for r in final['gates'] if r['gate']==gate and r['status']=='FAIL']
    uv=sum(r['gate']==gate and r['status']=='UNVERIFIED' for r in final['gates'])
    details=['—']*5
    if bad:
        q=(min if bad[0]['comparison']=='>=' else max)(bad,key=lambda r:r['worst'])
        details=[f"{q['worst']:.3f}",f"{q['comparison']} {q['threshold']:.3f}",q['clip']+' '+q['region'],f"{q['time_s']:.4f}" if q['time_s'] is not None else 'static',q['lod']]
    txt.append('| '+' | '.join(map(str,[gate,*counts,uv,*details]))+' |')
txt+=['','### Frame-specific surface findings','']
if not any(row for v in over.values() for row in v.values()):txt.append('The sampled, nonadjacent limb and body triangle groups have zero crossings at all eight detail levels.')
for c,lods in over.items():
    for k,item in lods.items():
        if item:txt.append(f'- {c}, {k}. '+', '.join(f'{pair}, {v["pairs"]} pairs at {v["time"]:.4f} s' for pair,v in item.items())+'.')
txt+=['','[MM7 validator](../after/validator.log) · [647-binding regression](../after/regression.log) · [All tier fire effects](../fire.jpg) · [Fixed-camera palm release](../palms.jpg) · [Cook and texture sidecars](../after/cook.json).']
(V/'RESULTS.md').write_text('\n'.join(txt)+'\n')
files={k:sha(V/k) for k in ('game-side-1x.mp4','game-phases.jpg','matched-game.jpg','contact-neighbours.jpg','eyes.jpg','gate-poses.jpg','engine-ground.json','contacts.json','cooked-eye-sampling.json','signed.json','clearance-frames.json','failure-reconciliation.json','joint-spans.json','verified-source.json','verified-cook.json','release-profile.json')}
save(V/'handoff.json',dict(decision='hold for coordinator review',source=source,cook=built,textures=cook['textures'],production=contract['production'],immutable_files=len(d),bindings=sha(BEFORE/'actors_entries.yml'),production_actor_table=sha(REPO/'assets_dev/worlds/mm7/models/actors.yml'),credits=0,raw_gates=final['counts'],events=fired,viewer=url,video_model=sha(EXPORT),evidence=files))
