"""Pin final source, private desktop cook, binding delta and actual review evidence."""
from common import *
import hashlib,json,yaml,re
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
binding=P/'integration/mm7_actors.yml'
reg=Path('worlds/mm7/models/actors.yml')
root=P/'work/runtime_root';rel=reg.parent/OUT.name
source=P/'work/cook_source'
cook=json.loads((source/'.cook-cache/models/desktop.json').read_text())['model:'+str(rel)]
assert cook['inputs']['source']==sha(OUT)==sha(source/rel)
assert cook['output']==sha(root/rel)==sha(P/'work/cooked'/rel)
old=yaml.safe_load((P/'work/before_rework/actors_entries.yml').read_text())
new=yaml.safe_load(binding.read_text());selected={r['descriptor'] for r in new}
base_registry=yaml.safe_load((ROOT/'assets_dev'/reg).read_text())['actors']
private_registry=yaml.safe_load((root/reg).read_text())['actors']
assert [r for r in base_registry if r['descriptor'] in selected]==old
assert [r for r in private_registry if r['descriptor'] in selected]==new
assert [r for r in base_registry if r['descriptor'] not in selected]==[r for r in private_registry if r['descriptor'] not in selected]
assert (root/'worlds/xeen/models/actors.yml').read_bytes()==(ROOT/'assets_dev/worlds/xeen/models/actors.yml').read_bytes()
assert not any('xeen' in r['descriptor'].lower() for r in new)
assert sha(BASE)==sha(ROOT/'assets_source'/rel) and sha(P/'work/before_rework/runtime'/OUT.name)==sha(ROOT/'assets_dev'/rel)
assert (P/'review/gates/dense-source.sha256').read_text().split()[0]==sha(OUT)
assert '0 refused' in (P/'review/gates/validator.log').read_text()
assert '[PASS] mm6_mm7_mm8_actor_models_build_every_binding' in (P/'review/gates/regression.log').read_text()
assert 'JITTER fails 0' in (P/'review/gates/jitter.log').read_text()
assert (P/'review/gates/gait.log').read_text().endswith('PASSED\n')
viewer=json.loads((P/'review/gates/viewer.json').read_text())
assert viewer['switched']==72 and not viewer['failed'] and not viewer['consoleErrors']
assert (P/'review/gates/runtime-source.sha256').read_text().split()[0]==sha(OUT)
regression=(P/'review/gates/regression.log').read_text()
assert '647 descriptors on 185 models, 0 failed' in regression
manifest=json.loads((P/'review/viewer/manifest.json').read_text())
assert sha(OUT)[:16] in manifest['models'][0]['after']
media=sorted(p for p in (P/'review').rglob('*') if p.suffix.lower() in ['.png','.jpg','.mp4'])
assert len(list((P/'review/matched').glob('*.png')))==78
for v in ('before','candidate'):
    for place in ('in','out'):
        folder=P/'review/game'/v/place
        wanted={f'{g}_{r}' for g in [367,370,373] for r in ['standing','walking','attack_melee','attack_ranged','hit']}
        assert wanted<={p.stem for p in folder.glob('*.png')}
        if v=='candidate': assert all((folder/(s+'.png')).stat().st_mtime>OUT.stat().st_mtime for s in wanted)
assert all(f.stat().st_mtime>OUT.stat().st_mtime for f in (P/'review/matched').glob('*.png'))
assert len(list((P/'review/game/distance').glob('*.png')))==27
for v in ('before','candidate'):
    for start in (367,370,373):
        tour=P/f'review/game/{v}/in/tour-{start}.yml'
        shots=yaml.safe_load(tour.read_text())['steps']
        commands=[r['console'] for r in shots if 'console' in r and r['console'].startswith('actor spawn ')]
        assert [int(r.split()[2]) for r in commands]==list(range(start,start+3))
        assert (tour.parent/f'captures-{start}.log').read_text().count('Menu tour: saved screenshot:')==5

assert len(list((P/'review/motion').glob('*.mp4')))==3
streams=json.loads((P/'review/motion/streams.json').read_text())
clock=json.loads((P/'review/motion/walk-clock.json').read_text())
film=streams['walk-phase-locked.mp4']
assert int(film['nb_frames'])==clock['frames_per_cycle']*clock['cycles']
assert abs(float(film['duration'])-clock['seconds_per_cycle']*clock['cycles'])<.001
assert all(v['codec_name']=='h264' for v in streams.values())
assert all(len(list((P/'work'/d).glob('*.png')))==48 for d in ('cycle-walk','cycle-jog','cycle-donor-walk','cycle-donor-jog'))
assert (P/'review/gates/xeen-validator.log').read_text().rstrip().endswith('0 refused')

assert len(list((P/'review/lods/mm7_m362').glob('*.png')))==12
assert all(not v['intersections'] for r in json.loads((P/'review/gates/clearance.json').read_text()).values() for v in r.values())
raw,desktop=Glb(OUT),Glb(root/rel)
clip_names=[]
for a,b in zip(raw.json['animations'],desktop.json['animations'],strict=True):
    assert a['channels']==b['channels'] and a['name']==b['name']
    for sam,other in zip(a['samplers'],b['samplers'],strict=True):
        assert sam.get('interpolation','LINEAR')==other.get('interpolation','LINEAR')
        for k in ('input','output'): assert np.array_equal(raw.accessor(sam[k]),desktop.accessor(other[k]))
    clip_names.append(a['name'])
assert len(clip_names)==7
arm_flags=json.loads((P/'review/gates/arm-surfaces.json').read_text())
assert all(v['absolute_winding']<.5 and v['physical_gap_mm']>1 for v in arm_flags.values())
media_hashes={p.relative_to(P).as_posix():sha(p) for p in media}
for f in ['integration/timings.json','review/gates/dense.json','review/gates/after/metrics.json','review/gates/validator.log','review/gates/xeen-validator.log','review/gates/regression.log','review/gates/clearance.json','review/gates/arms.json','review/gates/texture.json','review/gates/appearance.json','review/gates/orientation.log','review/motion/walk-clock.json','review/gates/face.json','review/gates/shadow.json','review/gates/winding.log','review/gates/gait.log','review/gates/rulesets.json','review/gates/runtime-source.sha256','review/motion/streams.json','review/gates/jitter.json','review/gates/trace/summary.json','review/gates/arm-surfaces.json','review/motion/temporal.json','review/gates/dense-source.sha256','review/gates/before/metrics.json','review/motion/contact-timing.json','review/gates/viewer.json','review/gates/lods.tsv','review/viewer/index.html','review/viewer/manifest.json']:
    media_hashes[f]=sha(P/f)
payload=[]
for revision in ('before','candidate'):
    payload.extend((P/f'review/game/{revision}/in').glob('*-*.yml'))
    payload.extend((P/f'review/game/{revision}/in').glob('captures-*.log'))
    payload.extend(P/f'review/game/{revision}/out'/name for name in ('tour.yml','captures.log'))
payload.extend((P/'review/gates/trace').glob('*.log'))
payload.extend([P/'review/game/distance/tour.yml',P/'work/native_frames.json'])
media_hashes.update({f.relative_to(P).as_posix():sha(f) for f in payload})
paths=[BASE,P/'work/before_rework/runtime'/OUT.name,DONOR,ROOT/'mm9/extracted/MODELS/MODELS/PEASANTMALE.abc',OUT,P/'work/cooked'/rel,binding,P/'work/before_rework/actors_entries.yml']
record=dict(inputs_outputs={f.relative_to(ROOT).as_posix():sha(f) for f in paths},private_registry=sha(root/reg),source=sha(OUT),cook=sha(root/rel),binding=sha(binding),credits=0,cooked_clips_verified=clip_names,images_and_movies=len(media),evidence=media_hashes)
(P/'review/receipt.json').write_text(json.dumps(record,indent=2)+'\n')
print(record['source'],record['cook'],record['binding'],len(media))
