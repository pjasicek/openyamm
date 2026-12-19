"""Audit the standalone export against the fitted Blender mesh, keyed motion, maps and a scratch MM6 binding."""
from pathlib import Path
import hashlib, io, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/postprocess'))
import gait_audit, stride_audit
from floor_audit import audit, glb_pose

work, review = P / 'work', P / 'review'
path = P / 'export' / (P.name + '.glb')
glb = glb_pose.Glb(path)
model = glb_pose.Model(glb)
doc = glb.json
source = json.loads((review / 'gate_s2.json').read_text())['clips']
node, = [n for n in doc['nodes'] if 'mesh' in n]
assert node['name'] == 'PeasantF1' and node['skin'] == 0 and len(doc['skins']) == 1
assert set(model.clips) == set(source) and len(model.joints) == 103
assert doc['animations'][model.clips['Attack']]['extras']['impact_s'] == source['Attack']['impact_s'] == .5
ext = 'KHR_materials_variants'
tiers = [v['name'] for v in doc['extensions'][ext]['variants']]
assert tiers == ['pfem_a', 'pfem_b', 'pfem_c']
base = doc['meshes'][node['mesh']]
lod = [node['mesh']] + base['extras']['openyamm_lods']
shadow = base['extras']['openyamm_shadow_lods']
assert len(lod) == len(shadow) == 4 and len(set(lod + shadow)) == 8
tris, weights, mappings = [], [], 0
for mesh in doc['meshes']:
    tris.append(sum(doc['accessors'][pr['indices']]['count'] // 3 for pr in mesh['primitives']))
    for pr in mesh['primitives']:
        attrs = pr['attributes']
        assert 'WEIGHTS_1' not in attrs and 'JOINTS_1' not in attrs
        assert glb.accessor(attrs['JOINTS_0']).max() < len(model.joints)
        w = glb.accessor(attrs['WEIGHTS_0'])
        assert w.min() >= 0 and w.shape[1] == 4
        weights.append(abs(w.sum(axis=1)-1).max())
        variants = pr['extensions'][ext]['mappings']
        assert sorted(i for v in variants for i in v['variants']) == [0,1,2]
        mappings += 1
counts, shadows = [[tris[i] for i in seq] for seq in (lod, shadow)]
assert counts[0] == 11476
light = '--light' in sys.argv
if light:
    assert counts == shadows and all(a<=n<=b for n,a,b in zip(counts[1:],[4500,1900,1000],[5200,2400,1250]))
else:
    assert counts[-1] >= .12 * counts[0]
assert all(a>b for seq in (counts, shadows) for a,b in zip(seq,seq[1:]))
assert max(weights) < .0001

def png(tex):
    image = doc['images'][doc['textures'][tex['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start+view['byteLength']])

ramps = json.loads((P/'textures/pfem_ramps.json').read_text())['materials'][0]['ramps']
def colours(data):
    rgba = np.asarray(Image.open(io.BytesIO(data)).convert('RGBA'))
    return set(np.unique(rgba.view('u4')))
for level, mi in enumerate(lod):
    body, head = doc['meshes'][mi]['primitives']
    def materials(pr):
        return [doc['materials'][next(v['material'] for v in pr['extensions'][ext]['mappings']
                                      if i in v['variants'])] for i in range(3)]
    garb, face = materials(body), materials(head)
    assert face[0] == face[1] == face[2]
    for m, tier in zip(garb, tiers):
        assert m['extras']['openyamm_region_ramps'] == ramps[tier]
        assert m['pbrMetallicRoughness'] == garb[0]['pbrMetallicRoughness']
        assert m['normalTexture'] == garb[0]['normalTexture']
        assert m['extras']['openyamm_region_mask'] == garb[0]['extras']['openyamm_region_mask']
    mask = png(garb[0]['extras']['openyamm_region_mask'])
    if level == 0:
        assert mask == (P/'textures/pfem_region_mask.png').read_bytes()
        palette = colours(mask)
    if level > 1:
        assert colours(mask) <= palette
    for m, stem in ((garb[0], 'pfem'), (face[0], 'pfem_head')):
        pbr = m['pbrMetallicRoughness']
        assert pbr['metallicFactor'] == 0 and m['extras']['openyamm_specular_mask']
        if level == 0:
            for name,tex in [('basecolor',pbr['baseColorTexture']),('normal',m['normalTexture']),
                             ('orm',pbr['metallicRoughnessTexture'])]:
                assert png(tex) == (P / 'textures' / f'{stem}_{name}.png').read_bytes()

def yup(v):
    return v[..., [0,2,1]] * [1,1,-1]
bind = np.load(work/'bound.npz')
tree = cKDTree(yup(bind['v']))
indices = []
for pr,part in zip(base['primitives'], ('body','head')):
    attr = pr['attributes']
    dist, ids = tree.query(glb.accessor(attr['POSITION']))
    assert max(dist) < 1e-6
    indices.append(ids)
    faces = glb.accessor(pr['indices']).astype(int).reshape(-1,3)
    atlas = np.load(work / (part + '_uv.npz'))
    assert np.array_equal(ids[faces], bind['tri'][atlas['which']])
    uv = glb.accessor(attr['TEXCOORD_0'])[faces]
    uv[:,:,1] = 1 - uv[:,:,1]
    assert np.max(abs(uv - atlas['uv'])) < 1e-6
indices = np.concatenate(indices)
assert len(np.unique(indices)) == len(bind['v'])
def posed(local):
    return np.vstack([v for v,t in model.skinned_positions(model.world(local))])
rest_error = np.max(np.linalg.norm(posed({})-yup(bind['v'][indices]),axis=1))*1000
assert rest_error < .01
clips = {}
for name, details in source.items():
    expected = np.load(work/(name+'.npy'), mmap_mode='r')
    times = model.clip_times(name)
    assert np.allclose(times, np.arange(details['frames'][1]+1)/30, rtol=0, atol=1e-6)
    errors, floor = [], []
    for i,frame in enumerate(expected):
        v = posed(model.sample(name, i/60))
        errors.append(np.max(np.linalg.norm(v-yup(frame[indices]),axis=1))*1000)
        floor.append(v[:,1].min()*1000)
    clips[name] = dict(keys=len(times), samples=len(expected), seconds=times[-1],
                       floor_mm=[min(floor),max(floor)], max_error_mm=max(errors))
    print(name,clips[name],flush=True)
    assert max(errors) < .02, name

# Use the same plant band, visible foot vertices and independent joint check as gait_gate.
for name in ('Walking', 'Running'):
    measured, contact = stride_audit.measure(model, name)
    feet = stride_audit.measure_feet(model, name)
    assert measured and feet and abs(feet / measured - 1) <= stride_audit.AGREE, (name, measured, feet)
    clips[name].update(stride_m=round(measured, 4), foot_stride_m=feet, contact=contact,
                       speed_m_s=measured / clips[name]['seconds'], steps_per_min=source[name]['steps_per_min'])
height = model.highest('Standing',0)
native = Image.open(P.parent/'mm6_pfem/native/pfemsta0.png').height
scale = round(native*.699997/height, 4)
binding = dict(model=str(path),scale=scale,yaw_offset=-1.570796327,
               animation=dict(run='Running',cast='Attack',stride_length=clips['Walking']['stride_m'],
                              run_stride_length=clips['Running']['stride_m'],upper_body_root='Ribs',
                              look=dict(nodes=['Neck','Head'],max_yaw_degrees=60,max_pitch_degrees=35),
                              events={k:dict(impact=.5) for k in ('attack_melee','attack_ranged')}),
               clips=dict(standing='Standing',walking='Walking',hit='Hit',dying='Death',dead='Dead',
                          attack_melee='Attack',attack_ranged='Attack',fidget='Fidget'))
bindings = [dict(binding,skin=t,descriptor=n) for t,n in zip(tiers,('PeasantF1 A','PeasantF1 B','Peasantf1 C'))]
for row in bindings[1:]:
    row['scale_reference'] = bindings[0]['descriptor']
if light:
    assert json.loads((work/'scratch_bindings.json').read_text()) == dict(actors=bindings)
else:
    (work/'scratch_bindings.json').write_text(json.dumps(dict(actors=bindings),indent=2)+'\n')
results = audit('mm6',None,2.5,.01,actors=bindings)
(review/'floor.json').write_text(json.dumps(results,indent=2)+'\n')
assert not any(r['problems'] for r in results), results
gait = {rules: gait_audit.audit('mm6', None, bindings, rules) for rules in ('standard', 'maw')}
for rows in gait.values():
    assert len(rows) == len(bindings)
    for row in rows:
        walk, chase = row['rows']
        assert not row['flagged'] and walk['clip'] == 'Walking' and chase['clip'] == 'Running', row
checks = P.parent/'audit_mm678_20261111/lod_audit'
def probe(script, *args):
    return subprocess.check_output([sys.executable, checks / script, *args], text=True,
                                   env=dict(os.environ, LOD_STATIC_NO_SHADOW='1'))
sample = json.loads(probe('shadow_check.py', str(max(r['scale'] for r in results)), path))
static = json.loads(probe('lod_static.py', path))
assert static['tris'] == counts and static['shadow_tris'] == shadows
for level in ['2','3']:
    body, head = static['levels'][level]['prims']
    assert body['mask_mode'] == 'RGBA'
    for pr in body, head:
        assert pr['own_maps'] and pr['ramps_match'] and not pr.get('variant_issues')
(review/'lods/static.json').write_text(json.dumps(static,indent=2)+'\n')
directory = work/'light'/'final'/'pfem_audit' if light else work/'far'/P.name/'audit'
(review/'lods/fine.tsv').write_text(probe('fine_score.py',directory))
report = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
              triangles=counts, shadows=shadows, shadow_probe=sample, mapped_primitives=mappings, variants=tiers,
              bind_error_mm=rest_error, corners=counts[0]*3, joints=len(model.joints),
              max_weight_error=float(max(weights)), clips=clips, gait=gait, standing_height_m=height, scale=scale)
(review/'gate_s4.json').write_text(json.dumps(report,indent=2)+'\n')
print('Gate S4',counts,'height',height,'scale',scale,'weight error',max(weights),'bind error mm',rest_error)
