"""Audit all runtime tiers, LODs, animation inputs and staged gait values on the finished uncooked GLB."""
from pathlib import Path
import hashlib,json,sys,yaml
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb
sys.path.insert(0,str(P.parent/'claude_shared/postprocess'))
import gait_audit
src=P/'export/mm7_m352.glb';g=Glb(src);d=g.json
# The close painted maps come from measured +Y-down sources. Check their converted orientation independently.
from PIL import Image
import io
sys.path.insert(0,str(P.parents[2]/'tools'))
from normal_map_convention import measure
for image in d['images']:
    if image.get('name') in ('body_normal','head_normal'):
        view=d['bufferViews'][image['bufferView']];start=view.get('byteOffset',0)
        rgb=np.array(Image.open(io.BytesIO(g.bin[start:start+view['byteLength']])).convert('RGB'))
        assert measure(rgb)>0, f"{image['name']} has inverted relief"
names={n.get('name') for n in d['nodes']};clips={a['name'] for a in d['animations']}
variants=[a['name'] for a in d['extensions']['KHR_materials_variants']['variants']]
assert len(variants)==9 and len(set(variants))==9
m=d['meshes'][0];ex=m['extras'];counts=[];issues=[]
for mi in range(len(d['meshes'])):
    count=0
    for p in d['meshes'][mi]['primitives']:
        attr={k:g.accessor(v) for k,v in p['attributes'].items()};tri=g.accessor(p['indices']).reshape(-1,3)
        assert np.isfinite(np.concatenate([v.reshape(-1) for v in attr.values()])).all()
        assert tri.max()<len(attr['POSITION'])
        assert np.abs(np.asarray(attr['WEIGHTS_0']).sum(1)-1).max()<.001
        assert np.all(attr['JOINTS_0']<len(d['skins'][0]['joints']))
        count+=len(tri)
        if mi in [0,*ex['openyamm_lods']]:
            maps=p['extensions']['KHR_materials_variants']['mappings'];assert sorted(v for u in maps for v in u['variants'])==list(range(9))
            for u in maps:
                mat=d['materials'][u['material']]
                assert len(mat['extras']['openyamm_region_ramps'])==3 and mat['extras']['openyamm_region_mask']['index']<len(d['textures'])
    counts.append(count)
timings=json.loads((P/'integration/clip_timings.json').read_text())
for a in d['animations']:
    for sam in a['samplers']:
        times=g.accessor(sam['input']).ravel();assert np.isfinite(times).all() and (np.diff(times)>0).all()
        assert np.isfinite(g.accessor(sam['output'])).all()
    assert a['name'] in timings
rows={};windows={}
for world in ['mm7','xeen']:
    rows[world]=yaml.safe_load((P/f'integration/{world}_actors.yml').read_text())
    for r in rows[world]:
        a=r['animation'];assert r['skin'] in variants and (set(r['clips'].values())|{a['cast'],a['run']})<=clips
        assert set([a['upper_body_root'],*a['look']['nodes']])<=names
        assert r['clips']['attack_melee']==r['clips']['attack_ranged']==r['clips']['walking']=='Walking'
        r['model']=str(src)
    if world=='mm7':
        for ruleset in ['standard','maw']:
            audit=gait_audit.audit(world,None,rows[world],ruleset)
            assert len(audit)==9
            assert not any(row['flagged'] for row in audit),audit
            windows[ruleset]=audit
assert len(rows['mm7'])==9 and len(rows['xeen'])==1
result=dict(sha256=hashlib.sha256(src.read_bytes()).hexdigest(),joints=len(d['skins'][0]['joints']),clips=sorted(clips),
    colour_triangles=[counts[i] for i in [0,*ex['openyamm_lods']]],shadow_triangles=[counts[i] for i in ex['openyamm_shadow_lods']],
    descriptors={w:[r['descriptor'] for r in rr] for w,rr in rows.items()},variants=variants,staged_gait=windows)
(P/'review/gates/13_contracts.json').write_text(json.dumps(result,indent=2)+'\n')
print('CONTRACTS',result['sha256'],result['colour_triangles'],len(variants),'skins')
