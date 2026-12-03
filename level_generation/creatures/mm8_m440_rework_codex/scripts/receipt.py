"""Cross-check the final source, private cooks, captures, gait and gate reports against each other."""
from pathlib import Path
import csv, json, hashlib, subprocess
from PIL import Image, ImageChops
P=Path(__file__).resolve().parents[1]
G=P/'review/metrics'
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
gate=load(P/'review/gates/gates.json');assert gate['status']=='PASS'
before=load(P/'work/stage/before.json');after=load(P/'work/stage/candidate.json')
assert after['body_source']==sha(P/'export/mm8_m440.glb')==gate['assets'][0]['sha256']
assert after['club_source']==before['club_source']==gate['assets'][1]['sha256'] and after['club_runtime']==before['club_runtime']
assert '0 refused' in (G/'validator.log').read_text() and '[PASS] mm6_mm7_mm8_actor_models_build_every_binding' in (G/'regression.log').read_text()
assert load(G/'comparison.json')['candidate']['ratio']>=.90 and load(G/'comparison.json')['candidate']['worst'][0]<=12
texture=load(G/'texture.json')[0]['materials'][0];assert texture['atlas_pct']>=55 and texture['fragment_surface_pct']<5
assert 'inverted closed parts: 0' in (G/'winding.log').read_text()
for chain in load(G/'uv.json')['nodes'].values():assert all(not row['escaping'] for level in chain for row in level)
for r in load(G/'candidate-floor.json'):assert not r['problems']
for r in load(G/'candidate-stride.json'):assert not (r['flagged'] or r['doubtful'])
for r in load(G/'candidate-standard.json')+load(G/'candidate-maw.json'):assert not r['flagged']
for c,v in load(G/'hands.json')['clips'].items():
    assert all(r['hand_in_body_cm']==r['forearm_in_body_cm']==0 for r in v.values()),c
for side,d in [('candidate',after),('before',before)]:
    folder=P/'work/stage/roots'/side/'worlds/mm8/models'
    assert sha(folder/'mm8_m440.glb')==d['body_runtime'] and sha(folder/'mm8_m440_club.glb')==d['club_runtime']
    for place in ('out','in'):
        base=P/'review/game'/side/place;r=load(base/'receipt.json')
        assert r['body_runtime']==d['body_runtime'] and r['manifest']==d['manifest']
        assert all(sha(base/(name+'.png'))==h for name,h in r['captures'].items())
        assert len(r['captures'])==(14 if place=='out' else 6)
        if place=='out':assert 'grass=off deco_models=off deco_sprites=off actors=on creature_models=on' in (base/'engine.log').read_text()
        def posed_frame(name):
            with Image.open(base/(name+'.png')) as frame:
                return frame.convert('RGB').resize((160,90)).crop((24,20,136,82))
        changed=ImageChops.difference(posed_frame('standing'),posed_frame('dead')).convert('L').histogram()
        assert sum(changed[20:])>.04*sum(changed),(side,place,'standing and corpse must read differently')
expected=['Standing','Walking','Running','Jog','Sprint','Attack','Hit','Fidget','Death','Dead']
viewer=load(G/'viewer-check.json')
assert viewer['ready']=='true' and not viewer['failed'] and not viewer['consoleErrors']
assert set(viewer['clips'])=={'',*expected} and viewer['switched']==3*len(viewer['clips'])
for place in ('out','in'):
    first,last=[load(P/'review/game'/side/place/'receipt.json') for side in ('before','candidate')]
    assert first['camera']==last['camera'] and first['roles']==last['roles'] and first['binary']==last['binary']
    assert last['camera']['x']==(-12800 if place=='out' else 1673)
for row in csv.DictReader((G/'lod-switch.tsv').open(),delimiter='\t'):
    if row['model']=='candidate' and row['switch_px'] in ('180','72'):
        outline,colour=(6,16) if row['switch_px']=='180' else (13,19.5)
        assert float(row['outline_pct'])<=outline and float(row['colour_diff'])<=colour
for t in 'abc':
    for c in expected:
        for v in ['front','side','back','three-quarter']:
            assert (P/'review/shots'/f'{t}_{c}-{v}.png').is_file()
        assert (P/'review/shots'/f'{t}_grip-{c}.png').is_file()
playback=load(G/'playback.json')
assert {v['clip'] for v in playback}=={'Attack','Walking','Running','Jog','Sprint'}
assert all(v['rate']==1 and v['frames']-v['dropped']>0 for v in playback)
for c in ['Attack','Walking','Running','Jog','Sprint']:
    metadata=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration,avg_frame_rate','-of','json',str(P/'review'/(c+'.mp4'))]))
    assert metadata['streams'][0]['avg_frame_rate']=='24/1' and float(metadata['streams'][0]['duration'])>=2.4
subprocess.run(['sha256sum','-c',str(P/'work/before_rework/hashes.txt')],cwd=P.parents[2],check=True)
receipt=dict(source=after['body_source'],desktop=after['body_runtime'],body_gates=gate['counts'],
            cameras={p:load(P/'review/game/candidate'/p/'receipt.json')['camera'] for p in ['out','in']},
            viewer_switches=viewer['switched'],photos=sum(1 for _ in (P/'review/shots').glob('*.png')),game_photos=40,movies=5,meshy_credits=0)
(G/'final-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
