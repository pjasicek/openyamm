"""Summarize measured private outputs and bind the sign-off to their bytes."""
from common import P,REPO,OLD,OUT,save,sha
from sheets import sheet
import json,shutil
review=P/'review'
def load(path):return json.loads((review/path).read_text())
ref=json.load(open(P.parent/'audit_mm678_20261111/scores.json'))['mm9_attack_reference']['biped']
cl=load('clearances.json');parity=load('parity-and-shadows.json');switches=load('switches.json')
result=dict(attack_reference=ref,tiers=load('tiers.json'),credits=load('credits.json'))
for ver in ['before','after']:
    body=load(f'{ver}/mm6_bat.json');clips=body['clips'];attack=clips['Attack']
    excess={c:{k:round(score['bad_pct']-clips['Fly']['deform'][k]['bad_pct'],1) for k,score in r['deform'].items()} for c,r in clips.items()}
    lod={}
    for direction in ['down','up']:
        lod[direction]={}
        for level in [1,2,3]:
            rows=[r for r in switches if r['version']==ver and r.get('transition')==direction and r['level']==level]
            assert len(rows)==54
            lod[direction][level]=[max(r['scores'][i] for r in rows) for i in [0,1]]
    shadows={str(level):max(max(r['colour_pair_outline']) for r in switches if r['version']==ver and r.get('shadow_level')==level) for level in range(4)}
    outliers=[(v['pct_over_unit'],pair,tier) for pair,values in parity[ver]['shadows'].items() for tier,v in values.items()]
    result[ver]=dict(source=parity[ver]['source'],cook=parity[ver]['mount'],triangles=body['mesh']['triangles'],
        attack_to_mm9=round(sum(attack[k]/ref[k] for k in ['amp_p90','body_share','peak_speed'])/3,2),
        regional_excess_pp=excess,role_max_pp={c:max(0,max(v.values())) for c,v in excess.items()},
        deform_worst_pp=max(max(v.values()) for v in excess.values()),ladder_worst_outline_rgb=lod,
        independent_shadow_outline_pct=shadows,shadow_over_one_world_unit_worst=max(outliers),settle_error_m=cl[ver]['settle_error_m'],
        atlas=load(f'{ver}/texture.json')[0]['materials'],strike=cl[ver]['roles']['Attack']['strike'],
        fly_envelopes={k:{'min':v['min_floor'],'max':v['peak'],'over_collision_top':v['ceiling_excess']} for k,v in cl[ver]['roles']['Fly']['tiers'].items()},
        role_floor_top_m={k:v['range_m'] for k,v in cl[ver]['roles'].items()})
from glb import Glb as Source
import numpy as np
approved,candidate=Source(OLD),Source(OUT)
assert approved.doc['nodes']==candidate.doc['nodes'] and approved.doc['materials']==candidate.doc['materials']
assert approved.doc['extensions']==candidate.doc['extensions']
for level,(a,b) in enumerate(zip(approved.doc['meshes'],candidate.doc['meshes'],strict=True)):
    x,y=a['primitives'][0],b['primitives'][0]
    assert x.get('extensions')==y.get('extensions') and x['material']==y['material']
    for name in x['attributes']:
        if name=='TEXCOORD_0' and level<2:continue
        assert np.array_equal(approved.accessor(x['attributes'][name]),candidate.accessor(y['attributes'][name]))
    assert np.array_equal(approved.accessor(x['indices']),candidate.accessor(y['indices']))
assert all(approved.view_bytes(v['bufferView'])==candidate.view_bytes(w['bufferView']) for v,w in zip(approved.doc['images'][4:],candidate.doc['images'][4:],strict=True))
result['approved_surface']='All eight mesh index buffers, bind positions, normals, joints, weights, material mappings and tier ramps match the baseline. LOD2/3 atlas payloads match byte for byte.'
assert result['after']['source']==sha(OUT)
assert result['after']['deform_worst_pp']<=12
for t,r in cl['after']['roles']['Fly']['tiers'].items():assert r['peak']<=cl['before']['roles']['Fly']['tiers'][t]['peak']
for stage in ['before','after']:
    receipt=load(f'{stage}/cook.json')
    mount=P/'work/stage/roots'/stage/'worlds/mm6/models'
    checkmaps=receipt['texture_hashes'] if stage=='after' else {f.name:sha(f) for f in (OLD.parent/'runtime/textures').glob('*.oytex')}
    assert len(checkmaps)==12 and all(sha(mount/'textures'/file)==digest for file,digest in checkmaps.items())
    assert sha(mount/'mm6_bat.glb')==result[stage]['cook']
    assert receipt['receipt']['source_sha256']==result[stage]['source']
result['flight_phase']={k:{field:x for field,x in row.items() if field!='samples'} for k,row in load('flight-phase.json').items() if isinstance(row,dict)}
result['paint_fidelity']=load('paint-fidelity.json')['levels']
result['attachment']=load('after/attachment.json')[0]['component_summary']
result['viewer']=load('logs/viewer.json')
assert not result['viewer']['failed'] and not result['viewer']['consoleErrors'] and result['viewer']['switched']==18
assert '647 descriptors on 185 models, 0 failed' in (review/'game/mm6_mm7_mm8_actor_models_build_every_binding.log').read_text()
assert '173 descriptors on 59 models, 0 refused' in (review/'game/validate.log').read_text()
for f in (review/'game').glob('*/capture-receipt.json'):
    data=json.loads(f.read_text());name=f.parent.name.split('-')[0]
    launch=(f.parent/'launch.log').read_text()
    run_path=P/launch.split('Isolated run: ')[1].splitlines()[0]/'run.json'
    assert sha(run_path)==data['run_json_sha']
    shutil.copyfile(run_path,f.parent/'run.json')
    expected=result[name]
    if name=='after' and data['source']!=expected['source']:
        archived=load('death_revision/v1/review/after/cook.json')
        assert data['source']==archived['receipt']['source_sha256'] and data['cook']==archived['runtime_sha256']
    else:
        assert data['source']==expected['source'] and data['cook']==expected['cook']
    assert all(sha(f.parent/path)==h for path,h in data['shots'].items())
revision=review/'death_revision/receipt.json'
if revision.exists():
    result['death_revision']=json.loads(revision.read_text())
save(review/'metrics.json',result)
rows=[]
for level in [1,2,3]:
    for direction in ['down','up']:
        source=[r for r in switches if r['version']=='after' and r.get('transition')==direction and r['level']==level]
        r=max(source,key=lambda x:x['scores'][0])
        rows.append((f'{r["projected_px"]} px · {r["view"]} · {r["phase_s"]:.3f}s · {r["scores"][0]:.2f}% outline',review/'switches'/r['image']))
rows.extend((f'S{level} vs C0 · {texels} shadow texels',review/'switches'/f'shadow-0.52-{level}-colour0.png') for level,texels in [(1,220),(3,48)])
sheet(rows,review/'lod-switches.jpg',530,242,2,'Adjacent colour levels · worst outline over 3 views × 6 phases × 3 skins; final row shows shadow masks')
production=json.load(open(OLD.parent/'hashes.json'))
assert all(sha(REPO/f)==h for f,h in production.items())
live=REPO/'assets_dev/worlds/mm6/models/mm6_bat.glb'
assert sha(OLD.parent/'runtime/mm6_bat.glb')==sha(live)
for f in (OLD.parent/'runtime/textures').glob('*.oytex'):assert sha(f)==sha(live.parent/'textures'/f.name)
files=[OUT,OUT.with_suffix('.cook.yml'),OLD,P/'work/BAT.abc',P/'work/donor/bat.glb',P/'integration/mm6_actors.yml',REPO/'anim_library/index.json']
files+=[P/'work/stage/cooked/worlds/mm6/models/mm6_bat.glb']+list((P/'work/stage/cooked/worlds/mm6/models/textures').glob('*.oytex'))
files+=list((OLD.parent).glob('*.json'))+list(OLD.parent.glob('*.yml'))
files+=list((P.parent/'mm6_bat_claude/references').glob('*.png'))+list((P.parent/'mm6_bat_claude/references_hd').glob('[0-9][0-9]_*.png'))
files+=list((P.parent/'mm6_bat/native').glob('batwa?0.png'))+list((P.parent/'mm6_bat/native_variants').glob('batwae0_*.png'))
files+=list((P.parent/'mm6_bat_reduce_claude/textures').glob('*.png'))+list((P.parent/'mm6_bat_reduce_claude/meshy/bat_texture_r1').glob('texture_urls_0_*.png'))
for ver in ['before','after']:
    folder=P/'work/stage/roots'/ver/'worlds/mm6/models';files+=[folder/'mm6_bat.glb']
    names=load(f'{ver}/cook.json')['texture_hashes'] if ver=='after' else [f.name for f in (OLD.parent/'runtime/textures').glob('*.oytex')]
    files.extend(folder/'textures'/name for name in names)
for d in ['viewer','shots','switches','playback','before','after']:
    files+=list(f for f in (review/d).glob('*') if f.is_file())
files+=list(f for f in review.glob('*') if f.is_file() and f.name!='evidence-sha256.json')
files+=list((review/'game').glob('*-comparison.jpg'))+[review/'game'/f for f in ['three-variants.jpg','three-variants.json','distance-shadows.jpg','validate.log','mm6_mm7_mm8_actor_models_build_every_binding.log']]
files.extend(review/'logs'/f for f in ['viewer.json','winding.log','attachment.log','shots.log','playback.log'])
for f in (review/'game').glob('*/capture-receipt.json'):
    files.extend([f,f.parent/'engine.log',f.parent/'tour.yml',f.parent/'run.json'])
    files.extend(f.parent/n for n in json.loads(f.read_text())['shots'])
if revision.exists():
    files.extend(f for f in revision.parent.rglob('*') if f.is_file() and f.name!='SHA256SUMS')
    files.extend([P/'work/death_revision/previous-cook.glb',P/'work/death_revision/previous-evidence-sha256.json'])
save(review/'evidence-sha256.json',dict(algorithm='SHA-256',paths_relative_to=str(REPO),production_verified=production,files={str(f.relative_to(REPO)):sha(f) for f in sorted(set(files))}))
