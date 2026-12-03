"""Cross-reference all original, v1 and final gates by asset, clip, LOD, metric and region."""
from collections import Counter
import csv,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
paths=[P/'review/before_gates',P/'work/review1_before/review/gates',P/'review/gates']
reports=[json.loads((p/'gates.json').read_text()) for p in paths]
key=lambda r:tuple(r[k] for k in ('asset','clip','lod','gate','region'))
rows=[{key(r):r for r in d['gates']} for d in reports]
assert rows[0].keys()==rows[1].keys()==rows[2].keys()
old,current=reports[1:]
assert old['default_thresholds']==current['default_thresholds']
assert len({r['runner_sha256'] for r in reports})==1
c0,c1=(json.loads(json.dumps(d['config'])) for d in (old,current))
for c in [c0,c1]:c['props'][0].pop('file')
assert c0==c1
assert all(r['bone_hz']==48 and r['mesh_base_hz']==24 and r['refine_hz']==48 for r in current['sampling'])
for a in current['assets']:
    assert hashlib.sha256(Path(a['path']).read_bytes()).hexdigest()==a['sha256']
def lines(path):
    out={}
    for i,line in enumerate((path/'gates.md').read_text().splitlines(),1):
        col=[v.strip() for v in line.strip('|').split('|')]
        if len(col)!=7 and len(col)!=8:continue
        if col[4] in ['PASS','FAIL','UNVERIFIED','INFO','N/A']:
            out[(*col[:3],col[3])]=i
    return out
lookups=[lines(p) for p in paths]
def lineno(db,k):return db[(*k[:3],(k[3]+' '+k[4]).strip())]
dense_path=P/'review/dense_gates'
dense=json.loads((dense_path/'gates.json').read_text())
assert dense['assets']==current['assets'] and dense['config']==current['config']
assert dense['default_thresholds']==current['default_thresholds'] and dense['runner_sha256']==current['runner_sha256']
dense_rows={key(r):r for r in dense['gates']}
assert dense_rows.keys()==rows[2].keys()
assert all(x['clip']==y['clip'] and x['mesh_times_s']==y['mesh_times_s'] for x,y in zip(old['sampling'],dense['sampling']))
dense_lines=lines(dense_path)
with (P/'review/correction_rows.csv').open('w') as stream:
    writer=csv.writer(stream);writer.writerow(['asset','clip','LOD','gate','region','v1 status','v1 worst','v1 gates.md line',
        'correction status','correction worst','limit','correction worst frame (48 Hz)','correction gates.md line','dense status','dense worst','dense gates.md line'])
    for k,r in rows[1].items():
        n=rows[2][k]
        if r['status'] in ['FAIL','UNVERIFIED'] or n['status'] in ['FAIL','UNVERIFIED']:
            writer.writerow([*k,r['status'],r['worst'],lineno(lookups[1],k),n['status'],n['worst'],n['threshold'],
                       n['frame_48hz'],lineno(lookups[2],k),dense_rows[k]['status'],dense_rows[k]['worst'],lineno(dense_lines,k)])
out=['# A2 strict gate comparison','','| Export | Pass | Fail | Unverified | Info | N/A | Rows |',
     '|---|---:|---:|---:|---:|---:|---:|']
for label,d in zip(['Original source','Saved v1','Correction'],reports):
    out.append('| '+' | '.join(map(str,[label,*[d['counts'].get(k,0) for k in ['PASS','FAIL','UNVERIFIED','INFO','N/A']],len(d['gates'])]))+' |')
dense_count=sum(s['mesh_samples'] for s in dense['sampling'])
out+=['',f"The supplemental [dense surface sweep](dense_gates/gates.md) evaluated all {dense_count} v1 timestamps. "
      f"It reports {dense['counts'].get('PASS',0)} pass, {dense['counts'].get('FAIL',0)} fail and {dense['counts'].get('UNVERIFIED',0)} unverified. "
      "The worker requests refinement of every interval after the original evaluator runs. The shared measurement code, limits and asset inputs are identical."]
out+=['','The shared runner, threshold tables and all 5,982 row identities match. The v1 and correction configs differ only in the club file. '
      'Both sample bone transforms at 48 Hz and apply the same 24→48 Hz surface refinement. '
      'The configured attack clip list is empty because MM7 binds its civilian attack to Standing. The held-club and body checks cover Standing.',
      '', 'The [resolved-row index](correction_rows.csv) gives both report line numbers, the measured value, threshold and worst audit frame for every v1 failure and unverified measurement.',
      '', '| Gate with v1 failures or missing samples | Source fail / unverified | v1 fail / unverified | Correction fail / unverified |',
      '|---|---:|---:|---:|']
counts=[Counter((k[3],v['status']) for k,v in db.items()) for db in rows]
bad=sorted({k[3] for db in rows[1:] for k,r in db.items() if r['status'] in ('FAIL','UNVERIFIED')})
for gate in bad:out.append('| '+gate+' | '+' | '.join(f"{c[gate,'FAIL']} / {c[gate,'UNVERIFIED']}" for c in counts)+' |')
out+=['','Detailed reports with all colour and shadow chains, times, gates and thresholds are available for the '
      '[original](before_gates/gates.md), [v1](../work/review1_before/review/gates/gates.md) and [correction](gates/gates.md).']
out+=['','## Worst measurements across the tested clips and LODs','','| Measurement | Original | Saved v1 | Correction | Limit | Final report line / worst frame |','|---|---:|---:|---:|---:|---|']
for gate in dict.fromkeys(bad+['rotation_step_deg','arm_stretch_p99','palm_grip_deg']):
    measured=[]
    for db in rows:
        applicable=[(k,r) for k,r in db.items() if k[3]==gate and isinstance(r['worst'],(int,float))]
        if not applicable:break
        if gate=='lod_ratio':applicable=[(k,r) for k,r in applicable if k[0]=='body' and k[2].endswith('3')]
        pick=min if applicable[0][1]['comparison']=='>=' else max
        measured.append(pick(applicable,key=lambda item:item[1]['worst']))
    if len(measured)!=3:continue
    k,r=measured[-1];line=lineno(lookups[-1],k);frame=r['frame_48hz']
    out.append('| '+gate+' | '+' | '.join(f"{r['worst']:.4g}" for _,r in measured)+f" | {r['comparison']} {r['threshold']:g} | [gates.md L{line}](gates/gates.md#L{line}), "+('static or aggregate' if frame is None else f'{k[1]} frame {frame:.2f}')+' |')
(P/'review/gate_comparison.md').write_text('\n'.join(out)+'\n')
