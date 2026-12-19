"""Audit the standalone export against the fitted Blender mesh, keyed motion, maps and a scratch MM6 binding."""
from pathlib import Path
import hashlib, io, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/postprocess'))
import yaml
from anatomy import roles
import stride_audit
from floor_audit import audit, glb_pose

work, review = P / 'work', P / 'review'
path = P / 'export' / (P.name + '.glb')
glb = glb_pose.Glb(path)
model = glb_pose.Model(glb)
doc = glb.json
names = [n.get('name') for n in doc['nodes']]
xb = names.index('Xbase')
assert names.index('Xmid') in doc['nodes'][xb]['children'] and xb in model.joints
node, = [n for n in doc['nodes'] if 'mesh' in n]
assert node['name'] == 'Guard' and node['skin'] == 0 and len(doc['skins']) == 1
assert set(model.clips) == set(roles) and len(model.joints) == 110
assert doc['animations'][model.clips['Attack']]['extras']['impact_s'] == .351
ext = 'KHR_materials_variants'
tiers = [v['name'] for v in doc['extensions'][ext]['variants']]
assert tiers == ['gua_a', 'gua_b', 'gua_c']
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
light = len(sys.argv)>1 and sys.argv[1]=='--light'
assert counts[0] == 11948
if light:
    assert 4500 <= counts[1] <= 5200 and 1900 <= counts[2] <= 2400 and 1000 <= counts[3] <= 1250
else:
    assert counts[-1] >= .12 * counts[0]
assert all(a>b for seq in (counts, shadows) for a,b in zip(seq,seq[1:]))
assert max(weights) < .0001

def png(tex):
    image = doc['images'][doc['textures'][tex['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start+view['byteLength']])

sets = json.loads((P/'textures/gua_ramps.json').read_text())['materials']
palettes = {}
for level, mi in enumerate(lod):
    prims = doc['meshes'][mi]['primitives']
    assert len(prims) == 2
    for pr, item in zip(prims, sets):
        maps = pr['extensions'][ext]['mappings']
        materials = [doc['materials'][next(v['material'] for v in maps if i in v['variants'])] for i in range(3)]
        assert len({m['name'] for m in materials}) == 3
        assert len({str(m['extras']['openyamm_region_ramps'][0]) for m in materials}) == 3
        m = materials[0]
        pbr = m['pbrMetallicRoughness']
        mask = m['extras']['openyamm_region_mask']
        assert pbr['metallicFactor'] == 1 and m['extras']['openyamm_specular_mask']
        for variant, tier in zip(materials, tiers):
            assert variant['extras']['openyamm_region_ramps'] == item['ramps'][tier]
            assert variant['pbrMetallicRoughness'] == pbr and variant['normalTexture'] == m['normalTexture']
            assert variant['extras']['openyamm_region_mask'] == mask
        stem = item['mask'].removesuffix('_region_mask.png')
        rgba = np.asarray(Image.open(io.BytesIO(png(mask))).convert('RGBA'))
        palette = set(np.unique(rgba.view('u4')))
        if level == 0:
            palettes[stem] = palette
            for key, tex in [('basecolor',pbr['baseColorTexture']),('normal',m['normalTexture']),
                             ('orm',pbr['metallicRoughnessTexture']),('region_mask',mask)]:
                assert png(tex) == (P / 'textures' / f'{stem}_{key}.png').read_bytes()
        else:
            assert palette <= palettes[stem]
assert {m['name'] for m in doc['materials'] if '_LOD' not in m['name']} == {
    item['prefix']+'_'+tier for item in sets for tier in 'ABC'}

def yup(v):
    return v[..., [0,2,1]] * [1,1,-1]
bind = np.load(work/'hem.npz')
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
weapon = glb_pose.Model(glb_pose.Glb(work/'mm6_gua_halberd.glb'))
pole, = [v for v,tri in weapon.skinned_positions(weapon.world({}))]
for name, frames in roles.items():
    attachment = np.load(work/(name+'_prop.npy'), mmap_mode='r')
    prop_errors = []
    expected = np.load(work/'raised'/(name+'.npy'), mmap_mode='r')
    times = model.clip_times(name)
    assert np.allclose(times, np.arange(frames*2+1)/60, rtol=0, atol=1e-6)
    assert len(expected) == len(times) == len(attachment)
    errors, floor = [], []
    for i,frame in enumerate(expected):
        world = model.world(model.sample(name, i/60))
        v = np.vstack([v for v,t in model.skinned_positions(world)])
        mat = world[xb]
        actual = pole @ mat[:3,:3].T + mat[:3,3]
        prop_errors.append(np.linalg.norm(actual*1000 - yup(attachment[i]),axis=1).max())
        errors.append(np.max(np.linalg.norm(v*1000-yup(frame[indices]),axis=1)))
        floor.append(v[:,1].min()*1000)
    clips[name] = dict(keys=len(times), samples=len(expected), seconds=times[-1],
                       floor_mm=[min(floor),max(floor)], max_error_mm=max(errors), halberd_error_mm=max(prop_errors))
    print(name,clips[name],flush=True)
    assert max(errors + prop_errors) < .04, name

for name in ('Walk2','Jog','Running'):
    measured, contact = stride_audit.measure(model, name)
    feet = stride_audit.measure_feet(model, name)
    clips[name].update(stride_m=measured, foot_stride_m=feet, contact=contact)
height = model.highest('Standing',0)
rows = yaml.safe_load((P.parents[2]/'assets_dev/worlds/mm6/models/actors.yml').read_text())['actors']
bindings = [r for r in rows if r['descriptor'] in ('Guard A', 'Guard B', 'Guard C')]
assert [r['skin'] for r in bindings] == tiers
scale = bindings[0]['scale']
for row in bindings:
    assert row['scale'] == scale and row['model'].endswith('/mm6_gua.glb')
    row['model'] = str(path)
    prop, = row['attachments']
    assert prop['node'] == 'Xbase' and prop['model'].endswith('/mm6_gua_halberd.glb')
    prop['model'] = str(work/'mm6_gua_halberd.glb')
    a = row['animation']
    assert set(a['look']['nodes'] + [a['upper_body_root']]) <= set(names)
    assert a['events']['attack_melee']['impact'] == a['events']['attack_ranged']['impact'] == .351
(work/'scratch_bindings.json').write_text(json.dumps(dict(actors=bindings),indent=2)+'\n')
results = audit('mm6',None,2.5,.01,actors=bindings)
(review/'floor.json').write_text(json.dumps(results,indent=2)+'\n')
assert not any(r['problems'] for r in results), results
checks = P.parent/'audit_mm678_20261111/lod_audit'
def probe(script, *args):
    return subprocess.check_output([sys.executable, checks / script, *args], text=True,
                                   env=dict(os.environ, LOD_STATIC_NO_SHADOW='1'))
sample = json.loads(probe('shadow_check.py', str(max(r['scale'] for r in results)), path))
static = json.loads(probe('lod_static.py', path))
assert static['tris'] == counts and static['shadow_tris'] == shadows
for level in ['2','3']:
    body, head = static['levels'][level]['prims']
    for pr in body, head:
        assert pr['mask_mode'] == 'RGBA'
        assert pr['own_maps'] and pr['ramps_match'] and not pr.get('variant_issues')
(review/'lods/static.json').write_text(json.dumps(static,indent=2)+'\n')
audit_dir = work/'light'/sys.argv[2] if light else work/'far'/P.name
(review/'lods/fine.tsv').write_text(probe('fine_score.py', audit_dir/'guard_audit'))
report = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
              triangles=counts, shadows=shadows, shadow_probe=sample, mapped_primitives=mappings, variants=tiers,
              bind_error_mm=rest_error, corners=counts[0]*3, joints=len(model.joints),
              max_weight_error=float(max(weights)), clips=clips, standing_height_m=height, scale=scale)
(review/'gate_s4.json').write_text(json.dumps(report,indent=2)+'\n')
print('Gate S4',counts,'height',height,'scale',scale,'weight error',max(weights),'bind error mm',rest_error)
