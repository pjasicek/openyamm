"""Pin screenshots, checks, cook and bindings to the exact review candidate."""
from pathlib import Path
import csv,hashlib,json,sys,yaml
from PIL import Image
P=Path(__file__).resolve().parents[1];repo=P.parents[2];r=P/'review';g=r/'gates'
digest=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
after=P/'export/mm7_m352.glb';sha=digest(after)
contract=json.loads((g/'13_contracts.json').read_text());assert contract['sha256']==sha
viewer=json.loads((g/'11_viewer.json').read_text());assert viewer['switched']==72 and not viewer['failed'] and not viewer['consoleErrors']
assert 'PASSED' in (g/'10_gait.log').read_text() and 'JITTER fails 0' in (g/'10_jitter.log').read_text()
assert '647 descriptors on 185 models, 0 failed' in (g/'13_every_binding.log').read_text()
rel='worlds/mm7/models/mm7_m352.glb'
private=P/'work/runtime_root';setup={}
for path in [rel,'worlds/mm7/models/actors.yml','worlds/xeen/models/actors.yml']:
    rt=private/path;live=repo/'assets_dev'/path
    assert (rt.stat().st_dev,rt.stat().st_ino)!=(live.stat().st_dev,live.stat().st_ino)
    setup[path]=dict(private_sha256=digest(rt),installed_sha256=digest(live),separate_inodes=True)
    if path.endswith('actors.yml'):
        old=yaml.safe_load(live.read_text());new=yaml.safe_load(rt.read_text())
        rows=list(zip(old['actors'],new['actors']));modified=[x['descriptor'] for x,y in rows if x!=y]
        assert len(modified)==(1 if 'xeen' in path else 9);setup[path]['changed_rows']=modified
        preview=P/'work/game_root'/path
        if preview.exists():assert digest(preview)==digest(rt)
        world=Path(path).parts[1]
        baseline_rows=yaml.safe_load((P/f'work/before_rework/{world}_actors.yml').read_text())
        staged_rows=yaml.safe_load((P/f'integration/{world}_actors.yml').read_text())
        assert [x for x in old['actors'] if x['descriptor'] in modified]==baseline_rows
        assert [x for x in new['actors'] if x['descriptor'] in modified]==staged_rows
baseline_cook=json.loads((P/'work/01_cook_receipt.json').read_text())
assert baseline_cook['output']==setup[rel]['installed_sha256']
(g/'13_private_root.json').write_text(json.dumps(setup,indent=2)+'\n')
cook=json.loads((P/'work/cook_source/.cook-cache/models/desktop.json').read_text())['model:'+rel]
assert cook['inputs']['source']==sha and cook['output']==setup[rel]['private_sha256']
files=sorted((r/'matched').glob('*.png'))+sorted((r/'arena_mm7/after').glob('*.png'))
assert len(files)==58+9 and all(f.stat().st_mtime>after.stat().st_mtime for f in files)
for f in files:
    assert min(Image.open(f).size)>700
forced=sorted((r/'arena_mm7/forced_lods').glob('*.png'))
assert len(forced)==72 and all(f.stat().st_mtime>after.stat().st_mtime for f in forced)
tour=yaml.safe_load((r/'arena_mm7/forced_lods.yml').read_text())
game_log=(r/'arena_mm7/forced_game.log').read_text()
assert game_log.count('saved screenshot:')==len(forced)
for shot in tour['shots']:
    x,y,z=shot['position']
    assert f"name={shot['name']} x={x} y={y} z={z}" in game_log
    if shot['name'].startswith('far_'):assert abs(shot['yaw']-1.5708)>.5
scores={int(row['lod']):row for row in csv.DictReader((g/'14_lods/scores.tsv').read_text().splitlines(),delimiter='\t')}
assert sorted(scores)==[1,2,3]
assert float(scores[2]['outline_pct'])<=6 and float(scores[2]['colour_diff'])<=max(16,float(scores[1]['colour_diff'])+3)
assert float(scores[3]['outline_pct'])<=13 and float(scores[3]['colour_diff'])<=19.5
levels=contract['colour_triangles']
assert all(a>b for a,b in zip(levels,levels[1:])) and levels[-1]>=.12*levels[0]
arms=json.loads((g/'10_arms.json').read_text());assert len(arms['clips'])==7
for role,sides in arms['clips'].items():
    assert all(v['wrist_max_deg']<=60 and v['hand_in_body_cm']<=1 and v['forearm_in_body_cm']<=1 for v in sides.values()),role
metrics=json.loads((g/'10_after_metrics.json').read_text());assert metrics['deform_worst']['excess_pct']<=12
# Both attack aliases use the civilian walk. Validate its donor, ground contact and cyclic acceleration.
walk=json.loads((r/'walk_revision1/walk_audit.json').read_text())
assert walk['revised']['sha256']==sha and walk['private']['sha256']==cook['output']
assert walk['revised']['joints']==walk['private']['joints']
assert len(walk['preservation']['bit_identical_clips'])==6
base=P/'work/before_rework/mm7_m352.glb';assert digest(base)==digest(repo/'assets_source'/rel)
# Use the proposed scale and both worlds’ actual rows when testing the game-space floor tolerance.
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from floor_audit import audit
floors={}
for world in ['mm7','xeen']:
    rows=yaml.safe_load((P/f'integration/{world}_actors.yml').read_text())
    for row in rows:row['model']=str(after)
    floors[world]=audit(world,None,2.5,.01,rows)
    assert len(floors[world])==len(rows) and all(not row['problems'] for row in floors[world])
(g/'17_staged_floors.json').write_text(json.dumps(floors,indent=2)+'\n')
receipt=dict(model_sha256=sha,baseline_source=digest(base),desktop_sha256=cook['output'],
             viewer_switches=viewer['switched'],shots={f.relative_to(P).as_posix():digest(f) for f in files+forced})
revision=r/'walk_revision1'
stream=json.loads((revision/'video_stream.json').read_text())['streams'][0]
clock=json.loads((revision/'viewer_timing.json').read_text())
assert stream['avg_frame_rate']=='48/1' and int(stream['nb_frames'])==192
assert abs(clock['measurement']['cycles_per_s']-1)<.025
assert any('rev='+sha[:16] in url for url in clock['resources'])
assert 'main=Walking speed=140' in (revision/'wander.log').read_text()
assert 'Scenario passed: mm7.m352_walk_review' in (revision/'wander.log').read_text()
assert (revision/'reproduction.log').read_text().count(sha)==2
receipt['walk_revision1']={name:digest(revision/name) for name in ['walk_audit.json','wander.log','reproduction.log',
    'viewer_timing.json','video_stream.json','walk_eighths.jpg','walk_1x.mp4','native_1x.mp4','native_eighths.png']}
(r/'17_review_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
