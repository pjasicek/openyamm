"""Record pilot-local acceptance against the source, staged desktop cook, three bindings, and captured review."""
from common import *
import hashlib,json,yaml
from PIL import Image
G=ROOT/'review/gates'
read=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
comp=read(G/'comparison.json'); assert sha(EXPORT)==comp['candidate_sha256']
assert sha(ROOT/'work/stage/source/worlds/mm7/models/mm7_m406.glb')==sha(EXPORT)
assert sha(BODY)==sha(ROOT.parents[2]/'assets_source/worlds/mm7/models/mm7_m406.glb')==comp['before_sha256']
for backup,tree,filename in [(SWORD,'assets_source','mm7_m406_sword.glb'),(BEFORE/'mm7_m406_sword_runtime.glb','assets_dev','mm7_m406_sword.glb'),(BEFORE/'mm7_m406_runtime.glb','assets_dev','mm7_m406.glb')]:
    assert sha(backup)==sha(ROOT.parents[2]/tree/'worlds/mm7/models'/filename)
assert comp['after']['attack_ratio']>=.9 and max(row[0] for row in comp['after']['excess'].values())<=12
mat=read(G/'texture.json')[0]['materials'][0];assert mat['atlas_pct']>=55 and mat['fragment_surface_pct']<5
assert read(G/'mm7_m406.json')['mesh']['triangles']['lod0']<=9000
for rep in read(G/'hands.json')['clips'].values():
    for side in rep.values():
        assert side['hand_in_body_cm']==side['forearm_in_body_cm']==0 and side['wrist_max_deg']<=60
        assert side['finger_stretch_p99_max'][1]<4.5
for rep in read(G/'clearances.json').values():
    assert rep['blade_depth_mm']==rep['hem_poke_mm']==0 and rep['sword_floor_mm']>=0
assert all(e['arm_p99_max_per_frame']<=2 for e in read(G/'jerk.json').values())
assert not any(row['problems'] for row in read(G/'floor.json'))
assert not any(row['flagged'] for row in read(G/'gait.json')+read(G/'stride.json'))
assert 'inverted closed parts: 0' in (G/'winding.log').read_text()
assert '276 descriptors on 71 models, 0 refused' in (G/'validator.log').read_text()
assert '647 descriptors on 185 models, 0 failed' in (G/'regression.log').read_text() and '[PASS]' in (G/'regression.log').read_text()
browser=read(ROOT/'work/viewer_check.log'); assert not browser['consoleErrors'] and not browser['failed'] and browser['switched']==33
shots=list((ROOT/'review/shots').glob('*.png')); assert len(shots)==26
for im in shots:
    with Image.open(im) as picture: assert picture.width>1000 and picture.height>600
games={}
for version in ['before','candidate']:
    for place in ['in','out']:
        base=ROOT/'review/game'/version/place; run=Path((base/'run.txt').read_text().strip())
        rec=read(run/'run.json'); tour=yaml.safe_load((base/'tour.yml').read_text())
        assert Path(rec['request']['assets'])==ROOT/'work/stage/roots'/version
        assert rec['status']=='completed' or 'Menu tour: saved screenshot:' in (run/'game.log').read_text()
        assert len(list(base.glob('*.png')))==5
        games[f'{version}/{place}']={'run':str(run.relative_to(ROOT)), 'camera':rec['request']['position'], 'body':comp[version+'_cooked_sha256']}
for place in ['in','out']: assert games['before/'+place]['camera']==games['candidate/'+place]['camera']
lease=read(ROOT.parents[2]/'output/creature_3d_locks/mm7_m406.json')
assert lease['identity']=='mm7:m406' and lease['owner']=='a3-swordsman-20261202'
receipt=dict(candidate=sha(EXPORT),cooked=comp['candidate_cooked_sha256'],source_sword=sha(SWORD),cooked_sword=sha(BEFORE/'mm7_m406_sword_runtime.glb'),
             browser_switches=browser['switched'],viewer_shots=len(shots),selected_game_captures=20,additional_indoor_samples=16,indoor_frames=read(ROOT/'review/game/indoor_frames.json'),games=games,lease_owner=lease['owner'],meshy_spent=0)
(G/'handoff.json').write_text(json.dumps(receipt,indent=2)+'\n')
progress=ROOT/'creature_3d_progress.json'; data=read(progress)
data.update(status='candidate_pending_orchestrator_and_user',candidate_sha256=receipt['candidate'],evidence='review/gates/handoff.json')
assert not data['meshy']['jobs'];data['meshy']['credits_spent']=0
progress.write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
