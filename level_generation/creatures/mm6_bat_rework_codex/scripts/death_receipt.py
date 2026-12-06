"""Verify the revision against both v1 artifacts, including every accessor outside Death."""
from common import P,REPO,OLD,OUT,save,sha,Glb,Model
from glb import Glb as Raw
import numpy as np
import json
review=P/'review';r=review/'death_revision';v1=r/'v1/review'
def read(f):return json.loads(f.read_text())
def compare(previous,new):
    a,b=Raw(previous),Raw(new)
    for k in ('nodes','scenes','skins','meshes','materials','animations','textures','samplers','extensions'):
        assert a.doc.get(k)==b.doc.get(k),k
    assert len(a.doc['images'])==len(b.doc['images'])
    for x,y in zip(a.doc['images'],b.doc['images']):
        assert {k:v for k,v in x.items() if k!='bufferView'}=={k:v for k,v in y.items() if k!='bufferView'}
        if 'bufferView' in x:assert a.view_bytes(x['bufferView'])==b.view_bytes(y['bufferView'])
    aidx={s['output'] for clip in a.doc['animations'] if clip['name']=='Death' for s in clip['samplers']}
    unchanged=[];changed=[]
    for i,(x,y) in enumerate(zip(a.doc['accessors'],b.doc['accessors'],strict=True)):
        if a.accessor(i).tobytes()==b.accessor(i).tobytes():unchanged.append(i)
        else:
            assert i in aidx
            changed.append(i)
    for clip in a.doc['animations']:
        for sampler in clip['samplers']:
            assert sampler['input'] in unchanged
            if clip['name']!='Death':assert sampler['output'] in unchanged
    assert changed
    return dict(previous=sha(previous),corrected=sha(new),changed_death_outputs=changed,
        byte_identical_accessor_count=len(unchanged),all_accessors=len(unchanged)+len(changed))
mounted=P/'work/stage/roots/after/worlds/mm6/models/mm6_bat.glb'
data=dict(source=compare(r/'previous-pilot.glb',OUT),desktop=compare(P/'work/death_revision/previous-cook.glb',mounted))
cook=read(review/'after/cook.json');oldcook=read(v1/'after/cook.json')
assert cook['receipt']['source_sha256']==sha(OUT) and cook['runtime_sha256']==sha(mounted)
assert cook['texture_hashes']==oldcook['texture_hashes'] and len(cook['texture_hashes'])==12
assert all(sha(mounted.parent/'textures'/t)==v for t,v in cook['texture_hashes'].items())
assert 'back_faces: keep' in (P/'export/mm6_bat.cook.yml').read_text().splitlines()
assert read(review/'parity-and-shadows.json')['after']['mount']==sha(mounted)
data['source_to_desktop']='All clip sampler times and values, skin matrices, weighted vertex/UV rows checked by scripts/parity.py'
data['cook_recipe']=sha(P/'export/mm6_bat.cook.yml')
data['textures']=cook['texture_hashes']
data['kinematics']={}
for label,f in [('installed',OLD),('previous',r/'previous-pilot.glb'),('corrected',OUT)]:
    info=read(r/'kinematics.json')[label];m=Model(Glb(f))
    assert m.clip_times('Death')[-1]==1 and info['settle_m']<1e-6
    root=next(i for i,n in enumerate(m.glb.json['nodes']) if n.get('name')=='Spine1')
    ts=np.linspace(0,1,385);y=np.array([m.world(m.sample('Death',t))[root,1,3] for t in ts])
    i=y.argmax();bounce=float(np.maximum(np.diff(y[i:]),0).sum())
    if label=='corrected':assert bounce<1e-5
    data['kinematics'][label]={**{k:v for k,v in info.items() if k!='intervals'},'root_crest_s':ts[i],
        'root_crest_m':y[i],'upward_travel_after_crest_m':bounce}
region=read(review/'after/mm6_bat.json')['clips']
data['death_excess_vs_fly_pp']={k:round(v['bad_pct']-region['Fly']['deform'][k]['bad_pct'],1) for k,v in region['Death']['deform'].items()}
assert max(data['death_excess_vs_fly_pp'].values())<=12
gate=read(review/'clearances.json')['after']['roles']['Death']
data['signed_floor_and_ceiling_world']=gate['tiers']
data['all_lod_ranges_world']=read(review/'parity-and-shadows.json')['after']['ranges']['Death']['all_lods_minmax_world']
data['attachment']=read(review/'after/attachment.json')[0]['component_summary']
game=read(r/'game/capture-receipt.json')
assert game['cook']==sha(mounted) and game['source']==sha(OUT) and game['actual_ids']==[481,482,483]
assert all(sha(r/'game'/f)==h for f,h in game['shots'].items())
data['game_receipt']=sha(r/'game/capture-receipt.json')
checks=read(r/'viewer-check.json')
assert checks['switched']==18 and not checks['consoleErrors'] and not checks['failed']
web=read(r/'browser.json')
assert len(web)==4 and all(s['scrub_end_error']==0 and abs(s['wall_fall_s']-1)<.11 for s in web)
data['live_browser']=[{k:v for k,v in row.items() if k!='samples'} for row in web]
data['movie']=read(r/'movie.json')['streams'][0]
assert data['movie']['nb_frames']=='138' and data['movie']['avg_frame_rate']=='60/1'
data['production_verified']=read(OLD.parent/'hashes.json')
assert all(sha(REPO/f)==h for f,h in data['production_verified'].items())
save(r/'receipt.json',data)
