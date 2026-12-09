from surface import *
import hashlib,json,yaml
from PIL import Image
repo=P.parents[2];before=Glb(P/'work/mm6_pfem_before.glb');artifact=P/'export/mm6_pfem.glb';after=Glb(artifact)
assert before.j['nodes']==after.j['nodes']
assert before.j['skins'][0]['joints']==after.j['skins'][0]['joints']
assert np.array_equal(before.acc(before.j['skins'][0]['inverseBindMatrices']),after.acc(after.j['skins'][0]['inverseBindMatrices']))
def anim(g):
    out={}
    for clip in g.j['animations']:
        digest=hashlib.sha256(json.dumps(clip['channels'],sort_keys=True).encode())
        for s in clip['samplers']:
            digest.update(s.get('interpolation','LINEAR').encode())
            for key in ['input','output']:digest.update(g.acc(s[key]).tobytes())
        out[clip['name']]=digest.hexdigest()
    return out
assert anim(before)==anim(after)
assert len(after.j['skins'][0]['joints'])==108 and len(anim(after))==9
assert [v['name'] for v in after.j['extensions']['KHR_materials_variants']['variants']]==['pfem_a','pfem_b','pfem_c']
colors=[0,*after.j['meshes'][0]['extras']['openyamm_lods']];shadows=after.j['meshes'][0]['extras']['openyamm_shadow_lods']
assert len(colors)==len(shadows)==4
counts=[]
for idx in colors:
    mesh=after.j['meshes'][idx]
    assert any('KHR_materials_variants' in p.get('extensions',{}) for p in mesh['primitives'])
    counts.append(sum(after.j['accessors'][p['indices']]['count']//3 for p in mesh['primitives']))
    for i,pr in enumerate(mesh['primitives']):
        weights=sum(after.acc(pr['attributes'][key]).sum(1) for key in pr['attributes'] if key.startswith('WEIGHTS_'))
        assert abs(weights-1).max()<.002
        assert np.isfinite(after.acc(pr['attributes']['POSITION'])).all()
assert all(x>y for x,y in zip(counts,counts[1:]))
rows=yaml.safe_load((P/'work/mm6-original-bindings.yml').read_bytes())
live=repo/'assets_dev/worlds/mm6/models/actors.yml'
assert rows==[r for r in yaml.safe_load(live.read_bytes())['actors'] if r.get('model')=='worlds/mm6/models/mm6_pfem.glb']
assert (repo/'assets_source/worlds/mm6/models/mm6_pfem.glb').read_bytes()==(P/'work/mm6_pfem_before.glb').read_bytes()
result=dict(clips=anim(after),joints=108,all_joint_transforms_and_clip_samples_match=True,lod_triangles=counts,descriptors=[r['descriptor'] for r in rows],main_source_preserved=True)
(P/'review/rig-and-bindings.json').write_text(json.dumps(result,indent=2)+'\n')
