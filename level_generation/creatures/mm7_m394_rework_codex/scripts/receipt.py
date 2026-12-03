"""Bind the handoff to its source, private cook, regression logs and the staged game and viewer recordings."""
import json
import hashlib
from urllib.request import urlopen
from urllib.parse import urljoin
import yaml
from common import ABC, DONOR, OLD, OUT, P, REPO, sha, save
R=P/'review'
read=lambda f: json.loads(f.read_text())
assert sha(OUT)==read(R/'after/fit.json')['candidate_sha256']
source_cook=read(R/'after/cook.json')
assert source_cook['receipt']['source_sha256']==sha(OUT)
for side,source in [('before',OLD),('after',OUT)]:
    cook=read(R/side/'cook.json')
    assert cook['receipt']['source_sha256']==sha(source)
    for mode in ('poses','pursuit'):
        receipt=read(R/f'game/{side}/{mode}/receipt.json')
        assert receipt['map']=='7out15.odm' and cook['runtime_sha256']==receipt['runtime_sha256']
    assert len(cook['texture_hashes'])==12
assert read(R/'before/cook.json')['texture_hashes']==source_cook['texture_hashes']
assert read(R/'after/score.json')['motion_ratio']>=.9
assert read(R/'after/score.json')['deform_worst']['excess_pct']<=12
def regional_excess(clips):
    baseline=clips['Standing']['deform']
    return max(v['bad_pct']-baseline[k]['bad_pct'] for c in clips.values() for k,v in c['deform'].items())

assert regional_excess(read(R/'after/mm7_m394.json')['clips'])<=12
assert not read(R/'after/parts.json')[0]['parts']
for lod in range(1,4):
    assert not read(R/f'after/lod{lod}-parts.json')['parts']
    clips=read(R/f'after/lod{lod}-motion.json')['clips']
    assert regional_excess(clips)<=12, (lod,regional_excess(clips))
clips=read(R/'playback/playback.json')
assert {c['clip'] for c in clips}=={'Standing','Walking','Attack','Hit','Death','Dead'}
for c in clips:
    assert c['speed']==1 and (R/f"playback/{c['clip']}-1.webm").stat().st_size>10000
    assert max(s[1] for s in c['samples'])-min(s[1] for s in c['samples'])>.75
for side,motion in read(R/'game/motion.json').items():
    assert motion['stream']['avg_frame_rate']=='30/1'
    assert set(motion['travel_units'])=={'394','395','396'} and min(motion['travel_units'].values())>100
checks=read(R/'logs/viewer-check.json')
entry=read(R/'viewer/manifest.json')['models'][0]
for side,path in [('before',OLD),('after',OUT)]:
    with urlopen(urljoin(checks['url'],entry[side]),timeout=15) as response:
        assert hashlib.sha256(response.read()).hexdigest()==sha(path)
    for mode in ('poses','pursuit'):
        log=(R/f'game/{side}/{mode}/engine.log').read_text()
        assert 'map="Shoals" position=(0.000, 0.000, 641.000)' in log
assert not checks['consoleErrors'] and not checks['failed'] and checks['switched']==21
assert '647 descriptors on 185 models, 0 failed' in (R/'logs/647.log').read_text()
assert '276 descriptors on 71 models, 0 refused' in (R/'logs/validate-mm7.log').read_text()
assert 'Scenario passed: mm7.shoals_underwater_rules' in (R/'logs/shoals.log').read_text()
assert 'inverted closed parts: 0' in (R/'after/winding.txt').read_text()
shots=list((R/'shots').glob('*.png'))
assert len(shots)==27,len(shots)
for tier in ('a','b','c'): assert sum(f.name.startswith('m394_'+tier+'_') for f in shots)==9
for f in ('shoals.mp4','shoals-poses.jpg','shoals-lods.jpg','native-and-model.jpg','viewer-comparison.jpg','viewer/manifest.json',
          'after/blender.json','after/switches.tsv','after/lod-static.json','after/shadows.json'):
    assert (R/f).is_file()
assert not read(R/'after/lod-static.json').get('error')
before_rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
actual=yaml.safe_load((REPO/'assets_dev/worlds/mm7/models/actors.yml').read_text())['actors']
assert [r for r in actual if r.get('model')=='worlds/mm7/models/mm7_m394.glb']==before_rows
for f,h in read(OLD.parent/'hashes.json').items(): assert sha(REPO/f)==h
outputs=[OUT,P/'export/actors.patch',P/'work/stage/cooked/worlds/mm7/models/mm7_m394.glb',P/'work/mm7_m394_motion.blend',
    *shots,*sorted((R/'playback').glob('*.webm')),*sorted((R/'game').glob('*/*/*.mp4')),*sorted((R/'game').glob('*/*/*.png')),
    *sorted(R.glob('*.jpg')),*sorted(R.glob('*.mp4')),R/'viewer/index.html',R/'viewer/manifest.json',
    R/'logs/647.log',R/'logs/shoals.log',R/'logs/validate-mm7.log',R/'logs/viewer-check.json',
    *sorted((R/'after').glob('*.tsv')),R/'game/motion.json',*sorted((R/'after').glob('*.json'))]
inputs=[OLD,OLD.with_name('mm7_m394_runtime.glb'),OLD.parent/'mm7_actors.yml',ABC,DONOR,REPO/'build/game/openyamm']
save(P/'work/hashes.json',dict(inputs={str(f.relative_to(REPO)):sha(f) for f in inputs},
      outputs={str(f.relative_to(P)):sha(f) for f in outputs},paid_jobs=[],credits_spent=0))
progress=read(P/'creature_3d_progress.json')
assert progress['creature_3d_identity']=='mm7:m394'
progress['pilot']['source_sha256']=sha(OUT)
progress['pilot']['status']='staged for artistic review'
save(P/'creature_3d_progress.json',progress)
