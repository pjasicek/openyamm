"""Cross-check the exported, displayed and staged bodies and summarize the model-specific review measurements."""
from common import *
import hashlib,collections,subprocess
from PIL import Image
def read(n):return json.loads((MET/(n+'.json')).read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
sha=digest(OUT)
assert sha==read('cook')['source_sha256']==read('preservation')['sha256']
gates=json.loads((P/'review/gates/gates.json').read_text())
assert gates['assets'][0]['sha256']==sha
viewer=read('viewer-check')
assert int((MET/'viewer-exit.txt').read_text())==0 and not viewer['failed'] and not viewer['consoleErrors']
counts=[]
for lod in range(4):
    v=read('viewer-lod'+str(lod));assert v['sha256']==sha
    for r in v['shots']:
        file=P/'review/shots'/((f'lod{lod}' if lod else 'abc'[r['tier']])+'_'+r['tag']+'.png')
        with Image.open(file) as im:im.verify()
    counts.append(len(v['shots']))
assert counts==[37,4,4,4],counts
video=P/'review/hover-collapse.mp4'
film=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=codec_name,nb_frames,duration','-of','json',str(video)]))['streams'][0]
assert film['codec_name']=='h264' and int(film['nb_frames'])==110 and float(film['duration'])>9
for ver in ['candidate','before']:
    for loc in ['in','out']:
        base=P/'review/game'/ver/loc;receipt=json.loads((base/'receipt.json').read_text())
        assert receipt['source_sha256']==(sha if ver=='candidate' else digest(OLD))
        assert Path(receipt['asset_root'])==P/'work/stage/roots'/ver
        assert len(receipt['captures'])==(10 if loc=='in' else (14 if ver=='candidate' else 6))
        for shot in receipt['captures']:
            with Image.open(base/(shot+'.png')) as im:im.verify()
assert '647 descriptors on 185 models, 0 failed' in (MET/'engine-regression.log').read_text()
assert 'inverted closed parts: 0' in (MET/'winding.txt').read_text()
assert all(not x['problems'] for x in read('candidate-floor'))
assert all(not x['flagged'] for x in read('candidate-gait'))
assert not json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
bad=collections.Counter((r['status'],r['gate']) for r in gates['gates'] if r['status'] in ['FAIL','UNVERIFIED'])
surface={key:{lod:max([entry['bind_pairs']]+[r['worst'][0] for r in entry['clips'].values()]) for lod,entry in read('cloth-'+key).items()} for key in ['before','candidate']}
arms={lod:{part:max(r[part][0] for r in rows.values()) for part in ['hand','forearm']} for lod,rows in read('arm-crossings').items()}
q=read('comparison');assert q['candidate']['attack_ratio']>=.90
assert max(r[0] for r in q['candidate']['excess'].values())<=12
assert all(x==0 for x in q['candidate']['loop'].values())
out=dict(candidate_sha256=sha,baseline_source=digest(OLD),score=q,viewer_exit=0,viewer_shots_by_lod=counts,
    hover_film=film,shared_status=gates['status'],shared_gate_exit=int((MET/'shared-exit.txt').read_text()),
    outstanding_shared={k+' '+n:v for (k,n),v in bad.items()},free_hem_intersection_pairs=surface,
    peak_arm_intersection_pairs=arms,credits_spent=0)
switch=P/'review/game/candidate/switch'
receipt=json.loads((switch/'receipt.json').read_text())
assert receipt['source_sha256']==sha and len(receipt['captures'])==6
for capture in receipt['captures']:
    with Image.open(switch/(capture+'.png')) as im:im.verify()
assert (P/'review/switch/source.sha256').read_text().split()[0]==sha
assert (P/'gates.json').read_bytes()==(P/'work/before_review1/gates.json').read_bytes()
assert (P/'work/before_review1/mm7_actors.yml').read_bytes()==(OLD.parent/'mm7_actors.yml').read_bytes()
palms=read('review1-palms')
assert palms['sha256']==sha and len(palms['rows'])==32
assert not any(item[part]['intersecting_pairs'] for item in palms['rows'] for part in ('palm','digits'))
assert not any(item[part]['enclosed_by_closed_body_components'] for item in palms['rows'] for part in ('palm','digits'))
assert {n for (status,n),v in bad.items() if status=='FAIL'}=={'palm_thigh_deg'}
assert all(v==0 for v in surface['candidate'].values())
assert all(v==0 for entry in arms.values() for v in entry.values())
import csv
with (P/'review/switch/scores.tsv').open() as switch_scores:
    levels=list(csv.DictReader(switch_scores,delimiter='\t'))
assert [r['switch_px'] for r in levels]==['450','180','72']
assert float(levels[1]['outline_pct'])<=6 and float(levels[2]['outline_pct'])<=13
assert float(levels[1]['colour_diff'])<=max(16,float(levels[0]['colour_diff'])+3)
assert float(levels[2]['colour_diff'])<=19.5
out.update(game_captures=46,switch_ranges=json.loads((switch/'ranges.json').read_text()),
    switch_scores=(P/'review/switch/scores.tsv').read_text().splitlines(),palm_surface_rows=len(palms['rows']),
    cooked_sha256=digest(P/'work/stage/roots/candidate/worlds/mm7/models/mm7_m242.glb'),
    gate_counts=gates['counts'],rollback_sha256=digest(P/'work/before_review1/mm7_m242.glb'))
stage=P/'work/stage/roots/candidate'
assert out['cooked_sha256']==(MET/'regression-input.sha256').read_text().split()[0]
assert (MET/'regression-input-check.txt').read_text().count(': OK')==2
assert Glb(stage/'worlds/mm7/models/mm7_m242.glb').json['asset']['extras']['openyamm_cooked']['source_sha256']==sha
out['staged_regression']=dict(asset_root=str(stage),test='mm6_mm7_mm8_actor_models_build_every_binding',
    descriptors=647,models=185,failed=0,staged_mm7_actor_table_sha256=digest(stage/'worlds/mm7/models/actors.yml'))
save('review-receipt.json',out)
