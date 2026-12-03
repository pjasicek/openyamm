"""Verify the painted body, tier ramps and attachment contracts and compare like-for-like body motion."""
from fit import P, C, B, BODY, OUT, SRC, Model, Glb
from pathlib import Path
import json, sys, hashlib
import yaml
import numpy as np
sys.path.insert(0,str(C/'claude_shared'))
from motion_audit import Audit
G=P/'review/metrics'
old,new=Glb(BODY),Glb(OUT)
m=Model(new); md=new.json; olddoc=old.json
skin=lambda d:[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
assert skin(md)==skin(olddoc) and len(m.clips)==10
assert {a['name'] for a in olddoc['animations']}==set(m.clips)
assert md['materials'][:len(olddoc['materials'])]==olddoc['materials'] and md['extensions']==olddoc['extensions']
def image_hashes(g):
    hashes=[]
    for im in g.json['images']:
        v=g.json['bufferViews'][im['bufferView']]
        k=v.get('byteOffset',0)
        hashes.append(hashlib.sha256(g.bin[k:k+v['byteLength']]).hexdigest())
    return hashes
assert image_hashes(new)[:len(olddoc['images'])]==image_hashes(old)
n={v['name']:i for i,v in enumerate(md['nodes'])}
assert m.parent[n['Club']]==n['B_R_Hand']
assert [v['name'] for v in md['meshes']]==[v['name'] for v in olddoc['meshes']]
for mesh,orig in zip(md['meshes'],olddoc['meshes']):
    for a,b in zip(mesh['primitives'],orig['primitives'],strict=True):
        if 'LOD' not in mesh['name']:assert a.get('extensions')==b.get('extensions') and a.get('material')==b.get('material')
        if 'LOD' in mesh['name'] and 'Shadow' not in mesh['name']:
            for v,z in zip(a['extensions']['KHR_materials_variants']['mappings'],b['extensions']['KHR_materials_variants']['mappings'],strict=True):
                assert v['variants']==z['variants']
                orig=olddoc['materials'][z['material']];cur=md['materials'][v['material']]
                assert cur['name'].split('_LOD')[0]==orig['name']
                assert {k:v for k,v in cur.get('extras',{}).items() if k!='openyamm_region_mask'}=={k:v for k,v in orig.get('extras',{}).items() if k!='openyamm_region_mask'}
        if 'WEIGHTS_0' in a['attributes']:assert np.max(abs(new.accessor(a['attributes']['WEIGHTS_0']).sum(1)-1))<.001
rows=yaml.safe_load((P/'integration/mm8_actors.yml').read_text())
assert len(rows)==3
for tier,r in zip('abc',rows):
    assert r['skin']=='m440_'+tier and r['clips']['attack_melee']==r['clips']['attack_ranged']=='Attack'
ref=json.loads((C/'audit_mm678_20261111/now_20261202/scores.json').read_text())['mm9_attack_reference']['biped']
keys=['amp_p90','body_share','peak_speed']
def summary(d):
    standing=d['Standing']['deform']; a=d['Attack']
    return dict(ratio=sum(a[k]/ref[k] for k in keys)/3,attack={k:a[k] for k in keys},worst=max(
        (round(v['bad_pct']-standing[r]['bad_pct'],1),c,r) for c,row in d.items() for r,v in row['deform'].items()))
raw=Glb(SRC)
for n in raw.json['nodes']:
    if n.get('name')=='spikedclub.mesh': del n['mesh']
roles={'stand':'Standing','Hattack1':'Attack','walk':'Walking','run':'Running','die1':'Death','fidget1':'Fidget','wince1':'Hit'}
raw.json['animations']=[a for a in raw.json['animations'] if a['name'] in roles]
for a in raw.json['animations']:a['name']=roles[a['name']]
tmp=P/'work/donor-body-control.glb';raw.write(tmp)
audit=Audit(tmp)
report={'before':summary(json.loads((P/'review/before/mm8_m440.json').read_text())['clips']),
        'candidate':summary(json.loads((G/'mm8_m440.json').read_text())['clips']),
        'donor_body':summary({c:audit.clip(c,30)[0] for c in roles.values()}),
        'biped_reference':ref,'images_sha256':image_hashes(new)}
# Uniformly lengthen the untouched ABC blow to the candidate duration for a second speed comparison.
a=next(v for v in raw.json['animations'] if v['name']=='Attack')
cache={}
for s in a['samplers']:
    i=s['input']
    if i not in cache:
        t=raw.accessor(i).reshape(-1);cache[i]=raw.append_accessor(t*(1.45/t[-1]),'SCALAR')
    s['input']=cache[i]
raw.write(tmp)
a=Audit(tmp).clip('Attack',30)[0]
report['donor_uniform_1_45s']={'ratio':sum(a[k]/ref[k] for k in keys)/3,'attack':{k:a[k] for k in keys}}
(G/'comparison.json').write_text(json.dumps(report,indent=2))
