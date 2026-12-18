"""Audit the standalone export against the fitted Blender mesh, keyed motion, maps and a scratch MM6 binding."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/postprocess'))
from poses_source import roles
import gait_gate
import stride_audit
from floor_audit import audit, glb_pose

work, review = P / 'work', P / 'review'
path = P / 'export' / (P.name + '.glb')
glb = glb_pose.Glb(path)
model = glb_pose.Model(glb)
doc = glb.json
names = [n.get('name') for n in doc['nodes']]
assert all(names.index(bone) in model.joints for bone in ('B_Pelvis','B_Spine','B_Spine1','B_Spine2','B_Neck','B_Head'))
node, = [n for n in doc['nodes'] if 'mesh' in n]
assert node['name'] == 'PeasantF2' and node['skin'] == 0 and len(doc['skins']) == 1
assert set(model.clips) == set(roles) and len(model.joints) == 110
ext = 'KHR_materials_variants'
tiers = [v['name'] for v in doc['extensions'][ext]['variants']]
assert tiers == ['fmp_a', 'fmp_b', 'fmp_c']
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

# UV or material splits must coincide on the skinned mesh as well as in bind.
closure=[]
for mi in lod:
    positions,weights_at_vertex,triangles=[],[],[]
    offset=0
    for pr in doc['meshes'][mi]['primitives']:
        attrs=pr['attributes']
        pos=glb.accessor(attrs['POSITION'])
        joints=glb.accessor(attrs['JOINTS_0']).astype(int)
        dense=np.zeros((len(pos),len(model.joints)))
        np.add.at(dense,(np.arange(len(pos))[:,None],joints),glb.accessor(attrs['WEIGHTS_0']))
        positions.append(pos)
        weights_at_vertex.append(dense)
        triangles.append(offset+glb.accessor(pr['indices']).reshape(-1,3).astype(int))
        offset+=len(pos)
    v,first,ids=np.unique(np.round(np.vstack(positions),6),axis=0,return_index=True,return_inverse=True)
    ids=ids.ravel()
    f=ids[np.vstack(triangles)]
    ring=np.intersect1d(*np.split(ids,[len(positions[0])]))
    w=np.vstack(weights_at_vertex)
    delta=float(np.max(abs(w-w[first[ids]])))
    assert delta<1e-5 and len(ring)==32,(mi,delta,len(ring))
    edges=np.stack((f,np.roll(f,1,1)),axis=2).reshape(-1,2)
    assert (edges[:,0]!=edges[:,1]).all()
    unique,uses=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert (uses==2).all() and len(np.unique(edges,axis=0))==len(edges)
    closure.append(dict(edges=len(unique),open=0,nonmanifold=0,common_neck=len(ring),weight_delta=delta))
print('Closure',closure,flush=True)

def png(tex):
    image = doc['images'][doc['textures'][tex['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start+view['byteLength']])

sets = json.loads((P/'textures/fmp_ramps.json').read_text())['materials']
assert len(sets) == 2 and mappings == 12
for level, mi in enumerate(lod):
    prims = doc['meshes'][mi]['primitives']
    assert len(prims) == 2
    for i, pr in enumerate(prims):
        maps = pr['extensions'][ext]['mappings']
        materials = [doc['materials'][next(v['material'] for v in maps if t in v['variants'])] for t in range(3)]
        assert materials[0] == doc['materials'][pr['material']]
        m = materials[0]
        pbr = m['pbrMetallicRoughness']
        assert pbr['metallicFactor'] == 1 and m['extras']['openyamm_specular_mask']
        images = {'basecolor':pbr['baseColorTexture'], 'normal':m['normalTexture'], 'orm':pbr['metallicRoughnessTexture']}
        stem = sets[i]['prefix']
        assert len({m['name'] for m in materials}) == 3
        mask = images['region_mask'] = m['extras']['openyamm_region_mask']
        for variant, tier in zip(materials, tiers):
            assert variant['extras']['openyamm_region_ramps'] == sets[i]['ramps'][tier]
            assert variant['pbrMetallicRoughness'] == pbr and variant['normalTexture'] == m['normalTexture']
            assert variant['extras']['openyamm_region_mask'] == mask
        for key, image in images.items():
            if level < 2:
                expected = P / 'textures' / f'{stem}_{key}.png'
            else:
                kind = {'region_mask':'mask','orm':'mr'}.get(key,key)
                expected = work / 'locked' / 'balanced' / f'lod{level}_p{i}_{kind}.png'
                size = 2048 >> (level+i)
                assert Image.open(expected).size == (size,size)
            assert png(image) == expected.read_bytes(),(level,stem,key)
assert {m['name'] for m in doc['materials'] if '_LOD' not in m['name']} == {s['prefix']+'_'+t for s in sets for t in 'ABC'}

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
for name, frames in roles.items():
    expected = np.load(work/(name+'_actual.npy'), mmap_mode='r')
    times = model.clip_times(name)
    assert np.allclose(times, np.arange(frames*2+1)/60, rtol=0, atol=1e-6)
    assert len(expected) == len(times)
    errors, floor = [], []
    for i,frame in enumerate(expected):
        world = model.world(model.sample(name, i/60))
        v = np.vstack([v for v,t in model.skinned_positions(world)])
        errors.append(np.max(np.linalg.norm(v*1000-yup(frame[indices]),axis=1)))
        floor.append(v[:,1].min()*1000)
    clips[name] = dict(keys=len(times), samples=len(expected), seconds=times[-1],
                       floor_mm=[min(floor),max(floor)], max_error_mm=max(errors))
    if name in ('Death','Dead'):
        motion, = [a for a in doc['animations'] if a['name']==name]
        scaled={}
        for channel in motion['channels']:
            target=channel['target']
            if target['path']=='scale':
                values=glb.accessor(motion['samplers'][channel['sampler']]['output'])
                if np.max(abs(values-1))>1.e-5:
                    scaled[names[target['node']]]=[float(values.min()),float(values.max())]
        assert scaled
        clips[name]['scale_ranges']=scaled
    print(name,len(times),max(errors),min(floor),max(floor),flush=True)
    assert max(errors) < .04, name

for name in ('Walking','Jog'):
    measured, contact = stride_audit.measure(model, name)
    feet = stride_audit.measure_feet(model, name)
    clips[name].update(stride_m=measured, foot_stride_m=feet, contact=contact)
height = model.highest('Standing',0)
assert abs(height-1.6497)<.0001
scale=105.656395358897
_,bindings=gait_gate.bindings('mm6','mm6_fmp.glb')
assert [r['skin'] for r in bindings] == tiers
for row in bindings:
    row['scale']=scale
    row['model']=str(path)
    a=row['animation']
    a.update(upper_body_root='B_Spine',stride_length=round(clips['Walking']['stride_m'],4),
             run_stride_length=round(clips['Jog']['stride_m'],4))
    assert a['look']==dict(nodes=['B_Neck','B_Head'],max_yaw_degrees=60,max_pitch_degrees=35)
    assert a['run']=='Jog' and a['cast']=='Standing'
    assert set(row['clips'].values()) == set(roles)-{'Jog'}
    assert row['clips']['attack_melee']==row['clips']['attack_ranged']=='Standing'
(work/'scratch_bindings.json').write_text(json.dumps(dict(actors=bindings),indent=2)+'\n')
results = audit('mm6',None,2.5,.01,actors=bindings)
(review/'floor.json').write_text(json.dumps(results,indent=2)+'\n')
assert len(results)==3 and not any(r['problems'] for r in results), results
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
if not os.environ.get('FMP_S4C'):(review/'lods/fine.tsv').write_text(probe('fine_score.py', work/'locked'/'peasant_audit'))
report = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
              closure=closure, triangles=counts, shadows=shadows, shadow_probe=sample, mapped_primitives=mappings, variants=tiers,
              bind_error_mm=rest_error, corners=counts[0]*3, joints=len(model.joints),
              max_weight_error=float(max(weights)), clips=clips, standing_height_m=height, scale=scale)
(review/'gate_s4.json').write_text(json.dumps(report,indent=2)+'\n')
print('Gate S4',counts,'height',height,'scale',scale,'weight error',max(weights),'bind error mm',rest_error)
