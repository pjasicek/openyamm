"""Summarize only the candidate captures and associate every measured shadow bound with its colour mate."""
import csv
import hashlib
import json
from pathlib import Path
p=Path(__file__).resolve().parents[2];out=p/'review/review1'
read=lambda f:list(csv.DictReader(f.open()))
samples=read(out/'game-captures.csv');events=read(out/'measured-switches.csv')
candidate=json.loads((p/'review/game/root_after.json').read_text())
source=hashlib.sha256((p/'export/mm6_hrp.glb').read_bytes()).hexdigest()
frames={}
for v in samples:
    if v['source_sha']!=source:continue
    frames.setdefault((v['run'],v['frame']),{})[int(v['cascade'])]=v
cross={};pairs=set();bad=[]
for (run,frame),views in frames.items():
    c=views[-1]
    if c['hysteresis'] and run in [f'after-{n}-q2-final' for n in range(556,559)]:
        cross.setdefault(frame,{})[c['actor_id']]=float(c['diameter_px'])
        if c['hysteresis']!='pass':bad.append([run,frame,c['hysteresis']])
    for cascade,v in views.items():
        if cascade>=0:pairs.add((int(c['selected']),int(v['selected'])))
initial_bad=bad.copy();supplements=[]
for tier in ['556','557','558']:
    run=f'after-{tier}-q2-final-sweep'
    for px,near in [(180,1),(72,2)]:
        choices=[(tag,v[-1]) for (name,tag),v in frames.items() if name==run and tag.startswith(f'sweep-{px}-') and tag.endswith('-auto')]
        for (prior,first),(post,second) in zip(choices,choices[1:]):
            if int(first['selected'])!=near or int(second['selected'])!=near+1 or first['handle']!=second['handle']:continue
            av,bv=float(first['diameter_px']),float(second['diameter_px'])
            if av<=px or bv>=px:continue
            keys=[post.replace('auto',f'L{l}') for l in [near,near+1]]
            forced=[frames[run,k][-1] for k in keys]
            assert [int(v['selected']) for v in forced]==[near,near+1]
            cross[f'down-{px}-pre-auto'][tier]=av
            cross[f'down-{px}-post-auto'][tier]=bv
            bad=[row for row in bad if not(row[0]==f'after-{tier}-q2-final' and row[1].startswith(f'down-{px}-'))]
            supplements.append(dict(tier=tier,threshold=px,run=run,auto=[prior,post],measured=[av,bv],forced=keys,forced_measurements=[float(v['diameter_px']) for v in forced]))
            break
shadow=read(out/'mm6_hrp-shadow.csv')
actual=[r for r in shadow if (int(r['colour']),int(r['shadow'])) in pairs]
def worst(rows,key):return max(rows,key=lambda r:float(r[key]))
r=json.loads((out/'renderer-check.json').read_text())
def events_at(bound):
    near={256:0,192:1,64:2}[bound]
    return [v for v in events if v['source_sha']==source and int(v['cascade'])>=0 and set([int(v['previous']),int(v['selected'])])=={near,near+1}]
stats=dict(source=source,cook=candidate['worlds/mm6/models/mm6_hrp.glb'],stock_binary=candidate['binary'],
      three_tier_brackets_px={k:[min(v.values()),max(v.values())] for k,v in cross.items()},bracket_exceptions=bad,initial_bracket_exceptions=initial_bad,refined_crossings=supplements,draw_choices=sum(v['draws'] for v in r.values()),
      selector_mismatches=sum(v['selector_mismatches'] for v in r.values()),observed_colour_shadow_pairs=sorted(pairs),
      measured_adjacent_shadow_switches={str(t):len(events_at(t)) for t in (256,192,64)},
      shadow_worst_all_pairs=worst(shadow,'outside1_pct'),shadow_worst_observed_level_pairs=worst(actual,'outside1_pct'),
      maximum_sampled_protrusion_world=max(float(r['maximum_world']) for r in shadow),
      texture_source_open_counts={str(f.relative_to(out)):len(f.read_text().splitlines()) for f in (out/'game').glob('*/texture-opens.log')},
      pose_sample_count=len(shadow)*6000)
verified={}
for log in (out/'game').glob('*/texture-opens.log'):
    receipt=json.loads((log.parent/'input.json').read_text())
    lines=log.read_text().splitlines()
    used=[name for name in receipt['textures'] if any(('/'+name+'"') in line for line in lines)]
    verified[log.parent.name]=dict(referenced=len(receipt['textures']),opened=len(used),used=used)
stats['harpy_os_file_opens']=verified
(out/'results.json').write_text(json.dumps(stats,indent=2))
assert len(cross)==12 and all(len(v)==3 for v in cross.values()) and not bad and not stats['selector_mismatches']
