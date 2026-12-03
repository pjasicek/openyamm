from common import *
import hashlib,json,yaml
from PIL import Image
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
G=ROOT/'review/gates'; stage=ROOT/'work/stage'
read=lambda f:json.loads(f.read_text())
g,h=Glb(BODY),Glb(EXPORT);a,b=Model(g),Model(h)
assert g.json['extensions']==h.json['extensions'] and a.clips.keys()==b.clips.keys()
rows=yaml.safe_load((ROOT/'integration/mm6_actors.yml').read_text())
refrows=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
assert len(rows)==len(refrows)==3 and [r['skin'] for r in rows]==['fgt_a','fgt_b','fgt_c']
for row,old in zip(rows,refrows):
    assert {k:v for k,v in row.items() if k!='animation'}=={k:v for k,v in old.items() if k!='animation'}
    assert {k:v for k,v in row['animation'].items() if k not in ('upper_body_root','look')}=={k:v for k,v in old['animation'].items() if k not in ('upper_body_root','look')}
    assert {k:v for k,v in row['animation']['look'].items() if k!='nodes'}=={k:v for k,v in old['animation']['look'].items() if k!='nodes'}
    assert row['animation']['run']=='Walking' and row['animation']['sprint']=='Sprint'
n=names(h);assert b.parent[n['Mace']]==n['Bip01 R Hand'] and b.parent[n['Bip01 Head']]==n['Bip01 Neck']
assert b.parent[n['Bip01 R Clavicle']]==n['Bip01 Spine3'] and not any('dagger' in k.lower() for k in n)
assert abs(max(b.clip_times('Death'))-.625)<1e-5 and abs(max(b.clip_times('Hit'))-.75)<1e-5
assert sha(MACE)==sha(ROOT/'export'/MACE.name)
materials=lambda doc,pr:[{k:v for k,v in doc['materials'][item['material']]['extras'].items() if k!='openyamm_region_mask'} for item in pr['extensions']['KHR_materials_variants']['mappings']]
for x,y in zip(g.json['meshes'],h.json['meshes']):
    assert x['name']==y['name']
    for px,py in zip(x['primitives'],y['primitives']):
        assert len(g.accessor(px['indices']))==len(h.accessor(py['indices']))
        if 'extensions' in px: assert materials(g.json,px)==materials(h.json,py)
# LOD0 corner order is preserved by the UV remap. All four moving shoulder shells have known connected face counts.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pa,pb=a.primitives[0],b.primitives[0]
tri=pa['triangles'];rest=pa['positions']
_,inv=np.unique(rest.round(5),axis=0,return_inverse=True)
edges=inv[tri][:,[0,1,1,2,2,0]].reshape(-1,2)
_,parts=connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(inv.max()+1,)*2),directed=False)
tag=parts[inv[tri[:,0]]];eligible=np.isin(tag,[3,4,32,44])
assert sorted(np.bincount(tag)[[3,4,32,44]])==[73,78,101,245]
assert np.array_equal(pa['positions'][tri[~eligible]],pb['positions'][pb['triangles'][~eligible]])
ref=read(ROOT.parent/'audit_mm678_20261111/now_20261202/scores.json')['mm9_attack_reference']['biped']
def analysis(doc):
    d=doc['clips'];at=d['Attack'];excess=sorted((round(v['bad_pct']-d['Standing']['deform'][k]['bad_pct'],2),k,c) for c in d for k,v in d[c]['deform'].items())
    return dict(attack_ratio=np.mean([at[k]/ref[k] for k in ['amp_p90','body_share','peak_speed']]),worst_excess=excess[-1],lod=doc['mesh']['triangles'])
result={'before':analysis(read(G/'before/mm6_fgt.json')),'candidate':analysis(read(G/'mm6_fgt.json'))}
result['sha256']={}
for tag,folder,body,weapon in [('source_before',BEFORE,BODY.name,MACE.name),('cook_before',BEFORE/'runtime',BODY.name,MACE.name),('source_candidate',ROOT/'export',BODY.name,MACE.name),('cook_candidate',stage/'cooked/worlds/mm6/models',BODY.name,MACE.name)]:
    result['sha256'][tag]={file:sha(folder/file) for file in (body,weapon)}
for tag in ['before','candidate']:
    for file in [BODY.name,MACE.name]:
        assert sha(stage/'roots'/tag/'worlds/mm6/models'/file)==result['sha256']['cook_'+tag][file]
result['textures']={i.name:sha(i) for i in sorted((stage/'cooked/worlds/mm6/models/textures').glob('*.oytex'))}
assert all(sha(stage/'roots/candidate/worlds/mm6/models/textures'/n)==v for n,v in result['textures'].items())
result['binding_fragment_sha256']={'before':sha(BEFORE/'actors_entries.yml'),'candidate':sha(ROOT/'integration/mm6_actors.yml')}
result['ruleset_rates']={key:read(G/(name+'.json')) for key,name in [('standard','gait'),('maw','gait_maw')]}
assert not any(r['problems'] for r in read(G/'floor.json')) and not any(r['flagged'] for r in read(G/'stride.json'))
viewer=read(G/'viewer.json')
assert viewer['switched']==30 and not viewer['failed'] and not viewer['consoleErrors']
assert '647 descriptors on 185 models, 0 failed' in (G/'regression.log').read_text()
assert '[PASS] mm6_thug_actor_model_tiers_and_mace' in (G/'thug-regression.log').read_text()
games={}
for ver in ['before','candidate']:
    for place in ['in','out']:
        base=ROOT/'review/game'/ver/place;run=Path((base/'run.txt').read_text().strip());meta=read(run/'run.json')
        assert Path(meta['request']['assets'])==stage/'roots'/ver
        shots=list(base.glob('*.png'));assert len(shots)==6
        games[f'{ver}/{place}']=dict(camera=meta['request']['position'],run=run.relative_to(ROOT).as_posix(),captures={f.stem:sha(f) for f in shots})
result.update(viewer_switches=viewer['switched'],game_captures=games,credits_spent=0)
for tier in 'abc':
    for role in ['standing','walk','attack','hit','face','grip','shoulders']:
        with Image.open(ROOT/f'review/shots/{tier}_{role}.png') as im:assert im.width>1000
assert result['candidate']['attack_ratio']>=.90 and result['candidate']['worst_excess'][0]<=12
tex=read(G/'texture.json')[0]['materials'][0];assert tex['atlas_pct']>=55 and tex['fragment_surface_pct']<5
assert sha(EXPORT)==read(ROOT/'review/head_bob/verification.json')['sources']['candidate']['sha256']
contacts=read(G/'contacts-candidate.json')['clips']
assert len(contacts)==9 and all(not row[field] for row in contacts.values() for field in ('shoulder','mace_body','mace_glove'))
assert all(max(r['cap_support_max_mm'])<.1 for r in contacts.values())
assert all(r['mace_floor_mm']>0 for r in contacts.values())
assert all(not r['frames_hand_over_1cm'] and r['wrist_max_deg']<=60 for clip in read(G/'hands.json')['clips'].values() for r in clip.values())
assert all(r['released_world_max_mm']<.01 and r['released_world_max_deg']<.001 for r in read(G/'socket.json').values())
assert all(games['before/'+k]['camera']==games['candidate/'+k]['camera'] for k in ('in','out'))
assert all(not r['flagged'] and not r['doubtful'] for r in read(G/'stride.json'))
assert '173 descriptors on 59 models, 0 refused' in (G/'validator.log').read_text()
assert '[PASS] mm6_mm7_mm8_actor_models_build_every_binding' in (G/'regression.log').read_text()
for tag in ('before','candidate'):
    assert all((ROOT/f'review/game/{tag}/out/lod/lod{lod}.png').is_file() for lod in range(4))
gaits=read(ROOT/'review/head_bob/metrics.json')
for clip,row in gaits['candidate'].items():
    assert row['samples']>=500 and max(row['loop_seam'])<.0001
    assert np.all(np.array(row['range_percent'])<gaits['installed'][clip]['range_percent'])
    assert all(boot['floor_min_mm']>-.35 and boot['loaded_drift_mm']<6 for boot in row['boots'])
    for case,rate in row['rates'].items():
        old=gaits['installed'][clip]['rates'][case]
        assert max(np.array(rate['step48_mm'])/old['step48_mm'])<1
        assert max(np.array(rate['accel48_heights_s2'])/old['accel48_heights_s2'])<1
assert all(h in (ROOT/'work/frames.log').read_text() for h in (sha(BODY),sha(EXPORT)))
result['identical_non_shoulder_triangles']=int((~eligible).sum())
result['texture']={k:tex[k] for k in ('atlas_pct','fragment_surface_pct','density_p50','stretch_p90')}
lod=read(ROOT/'review/lods/static.json')
assert lod['tris']==lod['shadow_tris']==[6871,3435,1717,859]
result['shadow_pair_max_outside_one_unit_pct']=100*max(v['out1u'] for v in read(ROOT/'review/lods/shadow.json')['pairs'].values())
solo={}
for quality in (1,3):
    folder=ROOT/f'review/game/candidate/out_shadow{quality}';run=read(Path((folder/'run.txt').read_text().strip())/'run.json')
    assert f'video.model_shadow_quality={quality}' in run['request']['set'] and run['request']['position']==games['candidate/out']['camera']
    assert Path(run['request']['assets'])==stage/'roots/candidate'
    solo[str(quality)]={f.stem:sha(f) for f in folder.glob('*.png')}
    assert len(solo[str(quality)])==6
assert all(not v['crossings'] for v in read(G/'face-clearance.json')['candidate'].values())
result['shadow_game_captures']=solo
result['contact_samples']=sum(r['samples'] for r in contacts.values())
(G/'handoff.json').write_text(json.dumps(result,indent=2))
