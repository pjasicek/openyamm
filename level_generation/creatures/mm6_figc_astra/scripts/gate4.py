"""Audit the standalone export against the fitted Blender mesh, keyed motion, maps and a scratch MM6 binding."""
from pathlib import Path
import hashlib, io, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/postprocess'))
import yaml
from motion import roles, timekeys, ref, C, props, spec
from fit_check import hits, idx, weights as fitted_weights, names as fitted_names, out
from steel import plates, sides, source, chest
motion = np.load(out / "motion.npz")
import stride_audit
from floor_audit import audit, glb_pose

work, review = P / 'work', P / 'review'
path = P / 'export' / (P.name + '.glb')
glb = glb_pose.Glb(path)
model = glb_pose.Model(glb)
doc = glb.json
names = [n.get('name') for n in doc['nodes']]
assert len(spec['joints']) == 58 and set(spec['joints']) <= {names[i] for i in model.joints}
for file, digest in json.loads((work/'frozen.json').read_text()).items():
    assert hashlib.sha256((work/file).read_bytes()).hexdigest() == digest, file
for prop in props:
    file = f'mm6_figc_{prop.lower()}.glb'
    assert (work/file).read_bytes() == (P.parents[2]/'assets_source/worlds/mm6/models'/file).read_bytes()
node, = [n for n in doc['nodes'] if 'mesh' in n]
assert node['name'] == 'FighterChain' and node['skin'] == 0 and len(doc['skins']) == 1
assert set(model.clips) == set(roles) and len(model.joints) == len(fitted_names)
assert doc['animations'][model.clips['Attack']]['extras']['impact_s'] == .85
ext = 'KHR_materials_variants'
tiers = [v['name'] for v in doc['extensions'][ext]['variants']]
assert tiers == ['figc_a', 'figc_b', 'figc_c']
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
assert counts[0] == 11998 and counts[-1] >= .12 * counts[0]
assert all(a>b for seq in (counts, shadows) for a,b in zip(seq,seq[1:]))
assert max(weights) < .0001

def png(tex):
    image = doc['images'][doc['textures'][tex['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start+view['byteLength']])

sets = json.loads((P/'textures/figc_ramps.json').read_text())['materials']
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
bind = np.load(out/'bound.npz')
tree = cKDTree(yup(bind['v']))
indices = []
for pr,part in zip(base['primitives'], ('body','head')):
    attr = pr['attributes']
    dist, ids = tree.query(glb.accessor(attr['POSITION']))
    assert max(dist) < 1e-6
    indices.append(ids)
    assert np.array_equal(glb.accessor(attr['JOINTS_0']),idx[ids])
    assert np.max(abs(glb.accessor(attr['WEIGHTS_0']) - fitted_weights[ids])) < 1e-6
    faces = glb.accessor(pr['indices']).astype(int).reshape(-1,3)
    atlas = np.load(out / (part + '_uv.npz'))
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
# The two far reductions are subsets of the original skinned points.
preserved = {}
for level in (2,3):
    kept = []
    for pr in doc['meshes'][lod[level]]['primitives']:
        dist, ids = tree.query(glb.accessor(pr['attributes']['POSITION']))
        assert dist.max() < 1e-6
        kept.extend(ids[glb.accessor(pr['indices']).astype(int).ravel()])
    kept = np.unique(kept)
    row = preserved[level] = {}
    for tag in ('Horn','Hand','Sleeve','Sash','Tabard'):
        original_ids = np.unique(bind['tri'][bind['tag']==tag])
        x = bind['v'][np.intersect1d(original_ids,kept),0]
        row[tag] = [int((x*side>0).sum()) for side in (-1,1)]
        assert min(row[tag])>1,(level,tag,row)
# Measure from the skinned GLB positions, including the hidden lining.
rigid={}
for s,b in enumerate(sides):
    ids=plates[s]
    assert np.all(fitted_weights[ids,0]==1)
    assert np.all(idx[ids,0]==fitted_names.index(b+'Plate'))
    assert np.array_equal(np.flatnonzero(idx[:,0]==fitted_names.index(b+'Plate')),ids)
    size=1000*np.ptp(bind['v'][ids],axis=0)
    assert np.max(abs(size/np.ptp(source[ids],axis=0)-1))<=.10
    rigid[b+'Plate']=dict(size_mm=size.tolist(),poses={})
clips = {}
original = np.unique(indices,return_index=True)[1]
for name in roles:
    expected = np.load(out/(name+'_skin.npy'), mmap_mode='r')
    times = model.clip_times(name)
    assert np.allclose(times, timekeys(name), rtol=0, atol=1e-6)
    assert len(expected) == len(times)
    errors, prop_errors, floor = [], [], []
    steel=[]
    for i,t in enumerate(times):
        world = model.world(model.sample(name, t))
        v = np.vstack([v for v,tr in model.skinned_positions(world)])
        points = [v[original] @ C.T * 1000]
        for prop in props:
            mat = world[names.index(prop)]
            points.append((ref[prop] @ C @ mat[:3,:3].T + 1000*mat[:3,3]) @ C.T)
        q = np.vstack(points)
        steel.append(q[plates])
        delta = np.linalg.norm(q-expected[i],axis=1)
        errors.append(delta[:len(original)].max())
        prop_errors.append(delta[len(original):].max())
        floor.append(q[:,2].min())
        assert len(hits(q)) == 0, (name, i, hits(q)[:10])
    for s,b in enumerate(sides):
        plate=rigid[b+'Plate']
        rest=bind['v'][plates[s]].astype(float)*1000
        target=np.array(steel)[:,s]
        x=rest-rest.mean(0)
        y=target-target.mean(1,keepdims=True)
        u,_,vh=np.linalg.svd(x.T@y)
        turn=u@vh
        assert np.all(np.linalg.det(turn)>0)
        bend=float(np.linalg.norm(x@turn-y,axis=-1).max())
        assert bend<=1
        rel=motion[name+'R'][:,fitted_names.index(chest)].transpose(0,2,1)@turn.transpose(0,2,1)
        from scipy.spatial.transform import Rotation
        angle=Rotation.from_matrix(rel)
        step=float(np.degrees((angle[:-1].inv()*angle[1:]).magnitude().max()))
        plate['poses'][name]=dict(count=len(target),bend_mm=bend,step_deg=step,
                                  rotation_deg=float(np.degrees(angle.magnitude().max())))
    clips[name] = dict(keys=len(times), samples=len(expected), seconds=float(times[-1]),
                       floor_mm=[min(floor),max(floor)], max_error_mm=max(errors),
                       prop_error_mm=max(prop_errors), contacts=0)
    print(name,clips[name],flush=True)
    assert max(errors + prop_errors) < .04, name

(review/'s8/rigidity.json').write_text(json.dumps(rigid,indent=2))
for name in ('Walking','Jog','Sprint','Running'):
    measured, contact = stride_audit.measure(model, name)
    feet = stride_audit.measure_feet(model, name)
    clips[name].update(stride_m=measured, foot_stride_m=feet, contact=contact)
standing = posed(model.sample('Standing',0))[original]
crown = (np.arange(len(standing))<1772) & (abs(bind['v'][:,0])<.05)
height = standing[crown,1].max()-standing[:,1].min()
assert abs(height*1000/spec['sole_crown_height_mm'][2]-1) < .005
rows = yaml.safe_load((P.parents[2]/'assets_dev/worlds/mm6/models/actors.yml').read_text())['actors']
bindings = [r for r in rows if r['descriptor'] in ('FighterChain A', 'FighterChain B', 'FighterChain C')]
assert [r['skin'] for r in bindings] == tiers
scale = bindings[0]['scale']
for row in bindings:
    assert row['scale'] == scale and row['model'].endswith('/mm6_figc.glb')
    row['model'] = str(path)
    assert {a['node'] for a in row['attachments']} == set(props)
    for prop in row['attachments']:
        file = 'mm6_figc_'+prop['node'].lower()+'.glb'
        assert prop['model'].endswith('/'+file)
        prop['model'] = str(work/file)
    a = row['animation']
    assert set(a['look']['nodes'] + [a['upper_body_root']]) <= set(names)
    assert a['events']['attack_melee']['impact'] == .85
(work/'scratch_bindings.json').write_text(json.dumps(dict(actors=bindings),indent=2)+'\n')
# Reuse the same skinned floor samples for the six binding checks.
rows = audit('mm6',None,2.5,.01,actors=bindings+[dict(row,z_offset=0) for row in bindings])
assert len(rows)==2*len(bindings)
results,ground=rows[:len(bindings)],rows[len(bindings):]
(review/'floor.json').write_text(json.dumps(results,indent=2)+'\n')
# floor_audit exempts bindings with a z_offset. Judge them explicitly and run a ground audit in model space.
for row in results:
    assert max(map(abs, row['standing']+row['walking']+[row['dead'],row['living_lowest']])) <= row['tolerance']
for clip in clips.values():
    assert min(clip['floor_mm']) * scale/1000 + bindings[0]['z_offset'] >= -2.5
(review/'floor_ground.json').write_text(json.dumps(ground,indent=2)+'\n')
assert all(r['kind']=='ground' and not r['problems'] for r in ground),ground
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
(review/'lods/fine.tsv').write_text(probe('fine_score.py', work/'final'/P.name/'fighter_audit'))
report = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
              triangles=counts, shadows=shadows, shadow_probe=sample, mapped_primitives=mappings, variants=tiers, retained_points=preserved,
              bind_error_mm=rest_error, corners=counts[0]*3, joints=len(model.joints),
              max_weight_error=float(max(weights)), clips=clips, standing_height_m=height, scale=scale)
(review/'gate_s4.json').write_text(json.dumps(report,indent=2)+'\n')
print('Gate S4',counts,'height',height,'scale',scale,'weight error',max(weights),'bind error mm',rest_error)
