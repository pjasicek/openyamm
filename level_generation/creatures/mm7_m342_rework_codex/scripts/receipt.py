"""Cross-check source, desktop, staged manifests and the exact still/video captures used for review."""
from common import *
import hashlib,yaml
from PIL import Image
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
r=P/'review';g=r/'gates';src=P/'export/mm7_m342.glb';after=sha(src);root=P/'work/runtime_root'
rel=Path('worlds/mm7/models/mm7_m342.glb');data=json.loads((g/'contracts.json').read_text())
assert data['source']==after and data['desktop']==sha(root/rel)
assert sha(R/'assets_source'/rel)==sha(oldpath) and sha(R/'assets_dev'/rel)==sha(P/'work/before_rework/runtime/mm7_m342.glb')
assert after==json.loads((r/'matched/capture.json').read_text())['source']==json.loads((P/'work/walk_frames/capture.json').read_text())['source']
viewer=json.loads((g/'viewer.log').read_text());assert viewer['switched']==81 and not viewer['failed'] and not viewer['consoleErrors']
assert 'inverted closed parts: 0' in (g/'winding.log').read_text()
assert 'main=Walk2 speed=140' in (r/'walk/wander.log').read_text() and 'Scenario passed:' in (r/'walk/wander.log').read_text()
assert '0 failed' in (g/'every_binding.log').read_text() and '0 differ' in (g/'xeen-world.log').read_text()
stream=json.loads((r/'walk/video_stream.json').read_text())['streams'][0];assert stream['avg_frame_rate']=='48/1' and int(stream['nb_frames'])==192
assert np.max([x['frames'] for x in json.loads((g/'robe.json').read_text()).values()])==0
with (P/'work/frozen.sha').open() as f:assert f.read().split()[0]==after
assert sha(P/'work/reproduced.glb')==after
assert not any(v['changed_original_nonhand_pixels'] for v in json.loads((g/'paint_proof.json').read_text()).values() if 'changed_original_nonhand_pixels' in v)
assert len(list((r/'arena/forced_lods').glob('*.png')))==72
assert len(list((r/'walk/live_wander').glob('*.png')))==18
assert json.loads((g/'after_metrics.json').read_text())['deform_worst']['excess_pct']<=12
mat=json.loads((g/'texture.json').read_text())[1]['materials'][0];assert mat['atlas_pct']>=55 and mat['fragment_surface_pct']<5
assert max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for sides in json.loads((g/'arms.json').read_text())['clips'].values() for v in sides.values())==0
assert all('0 refused' in (g/(w+'_actor_validation.log')).read_text() for w in ['mm7','xeen'])
assert json.loads((r/'control/capture.json').read_text())['source']==after
assert len(json.loads((r/'matched/capture.json').read_text())['poses'])==67
assert not any(v['confirmed_mm'] for v in json.loads((g/'arm_contact_proof.json').read_text()))
for clip,res in json.loads((g/'after/mm7_m342.json').read_text())['clips'].items():
    assert res['deform']['other']['bad_pct']<=12,(clip,res['deform']['other'])
assert 'screenshot_burst_count=18' in str(json.loads((r/'walk/wander-run.json').read_text()))
files={}
for f in sorted(r.rglob('*')):
    if f.is_file() and f.suffix in ('.png','.jpg','.mp4','.json','.log') and f.name!='receipt.json':
        info=dict(sha256=sha(f))
        if f.suffix in ('.png','.jpg'):
            with Image.open(f) as im:info['pixels']=im.size
        files[str(f.relative_to(r))]=info
for i in range(349,358):
    for k in ('standing','walking','attack_melee','attack_ranged','hit','face'):assert f'matched/{i}_{k}.png' in files
pinned={str(f.relative_to(P)):sha(f) for f in [src,root/rel,*sorted((P/'integration').glob('*'))]}
for t in sorted((P/'work/cooked').rglob('*.oytex')):
    private=root/t.relative_to(P/'work/cooked');assert sha(t)==sha(private);pinned[str(private.relative_to(P))]=sha(private)
(r/'receipt.json').write_text(json.dumps(dict(asset_hashes=pinned,raw_donor=sha(P/'work/control/pfemale-raw.glb'),credits=0,files=files),indent=2))
