"""Audit the standalone export against the fitted Blender mesh, keyed motion, maps and a scratch MM6 binding."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/postprocess'))
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from frozen import roles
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
assert node['name'] == 'Druidess' and node['skin'] == 0 and len(doc['skins']) == 1
assert set(model.clips) == set(roles) and len(model.joints) == 110
ext = 'KHR_materials_variants'
tiers = [v['name'] for v in doc['extensions'][ext]['variants']]
assert tiers == ['dru1_a', 'dru1_b', 'dru1_c']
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
assert counts[0] == 12276 and 1150<=counts[-1]<=1350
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
    assert delta<1e-5 and len(ring)==16,(mi,delta,len(ring))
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

sets = json.loads((P/'textures/dru1_ramps.json').read_text())['materials']
assert len(sets) == 1 and mappings == 12
for level, mi in enumerate(lod):
    prims = doc['meshes'][mi]['primitives']
    assert len(prims) == 2
    for i, pr in enumerate(prims):
        maps = pr['extensions'][ext]['mappings']
        materials = [doc['materials'][next(v['material'] for v in maps if t in v['variants'])] for t in range(3)]
        assert materials[0] == doc['materials'][pr['material']]
        m = materials[0]
        pbr = m['pbrMetallicRoughness']
        assert pbr['metallicFactor'] == 0 and m['extras']['openyamm_specular_mask']
        images = {'basecolor':pbr['baseColorTexture'], 'normal':m['normalTexture'], 'orm':pbr['metallicRoughnessTexture']}
        stem = 'dru1_head' if i else 'dru1'
        if i:
            assert materials.count(m)==3 and 'openyamm_region_mask' not in m['extras']
        else:
            assert len({m['name'] for m in materials})==3
            mask=images['region_mask']=m['extras']['openyamm_region_mask']
            for variant,tier in zip(materials,tiers):
                assert variant['extras']['openyamm_region_ramps']==sets[0]['ramps'][tier]
                assert variant['pbrMetallicRoughness']==pbr and variant['normalTexture']==m['normalTexture']
                assert variant['extras']['openyamm_region_mask']==mask
        for key, image in images.items():
            if level==0:
                expected = P / 'textures' / f'{stem}_{key}.png'
            else:
                kind = {'region_mask':'mask','orm':'mr'}.get(key,key)
                expected = work / 'balanced4' / f'lod{level}_p{i}_{kind}.png'
                size = [768,512,256][level-1] >> i
                assert Image.open(expected).size == (size,size)
            assert png(image) == expected.read_bytes(),(level,stem,key)
assert {m['name'] for m in doc['materials'] if '_LOD' not in m['name']} == set(tiers+['Druidess_Head'])

def yup(v):
    return v[..., [0,2,1]] * [1,1,-1]
bind = np.load(work/'s4b/surface.npz')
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
original=glb_pose.Glb(path.with_name(P.name+'_v1.glb'))
assert original.json['nodes']==doc['nodes'] and original.json['animations']==doc['animations']
assert original.json['skins']==doc['skins']
ibm=doc['skins'][0]['inverseBindMatrices']
assert np.array_equal(glb.accessor(ibm),original.accessor(ibm))
for i,image in enumerate(original.json['images'][:7]):
    if image['name'].endswith('_basecolor'):continue
    view=original.json['bufferViews'][image['bufferView']]
    start=view.get('byteOffset',0)
    assert png(dict(index=i))==original.bin[start:start+view['byteLength']],image['name']
# The corner normal splits can change, so compare attributes by face corner.
for clip in doc['animations']:
    for sampler in clip['samplers']:
        for key in ('input','output'):
            assert np.array_equal(glb.accessor(sampler[key]),original.accessor(sampler[key]))
for part,pr,ref in zip(('body','head'),base['primitives'],original.json['meshes'][0]['primitives'],strict=True):
    ids=glb.accessor(pr['indices']).astype(int).ravel()
    prev=original.accessor(ref['indices']).astype(int).ravel()
    corners=bind['tri'][np.load(work/f'{part}_uv.npz')['which']]
    touched=np.isin(corners,bind['changed'])
    for semantic,index in pr['attributes'].items():
        keep=np.ones(len(ids),bool)
        if semantic=='POSITION':keep=~touched.ravel()
        if semantic=='NORMAL':
            # Smoothing a commissure also changes the shading on its one-ring neighbours.
            keep=~np.isin(corners.ravel(),corners[touched.any(1)])
        old=original.accessor(ref['attributes'][semantic])[prev]
        assert np.array_equal(glb.accessor(index)[ids][keep],old[keep]),(part,semantic)
    print('Compared',part,len(ids),'v1 corners including all UVs and weights')
for level in (1,2,3):
    plans=np.load(work/f'plan{level}.npz')
    for pr,part in zip(doc['meshes'][lod[level]]['primitives'],('body','head')):
        attrs=pr['attributes']
        ids=glb.accessor(pr['indices']).astype(int).reshape(-1,3)
        delta,source=tree.query(glb.accessor(attrs['POSITION']))
        assert delta.max()<1e-6 and np.array_equal(source[ids],plans[part])
        dense=np.zeros((len(source),len(model.joints)))
        np.add.at(dense,(np.arange(len(source))[:,None],glb.accessor(attrs['JOINTS_0']).astype(int)),glb.accessor(attrs['WEIGHTS_0']))
        assert np.max(abs(dense-np.load(work/'motion.npz')['weights'][source]))<1e-6
clips = {}
for name, (_,_,frames) in roles.items():
    expected = np.load(work/'s4b'/(name+'_skin.npy'), mmap_mode='r')
    previous=np.load(work/(name+'_skin.npy'),mmap_mode='r')
    kept=np.setdiff1d(np.arange(len(bind['v'])),bind['changed'])
    assert np.array_equal(previous[:,kept],expected[:,kept])
    times = model.clip_times(name)
    assert np.allclose(times, np.arange(frames*2+1)/60, rtol=0, atol=1e-6)
    assert len(expected) == len(times)
    errors, floor = [], []
    for i,frame in enumerate(expected):
        world = model.world(model.sample(name, i/60))
        v = np.vstack([v for v,t in model.skinned_positions(world)])
        errors.append(np.max(np.linalg.norm((v-yup(frame[indices]))*1000,axis=1)))
        floor.append(v[:,1].min()*1000)
    clips[name] = dict(keys=len(times), samples=len(expected), seconds=times[-1],
                       floor_mm=[min(floor),max(floor)], max_error_mm=max(errors))
    print(name,len(times),max(errors),min(floor),max(floor),flush=True)
    assert max(errors) < .04, name

for name in ('Walking','Jog'):
    measured, contact = stride_audit.measure(model, name)
    feet = stride_audit.measure_feet(model, name)
    clips[name].update(stride_m=measured, foot_stride_m=feet, contact=contact)
height = model.highest('Standing',0)
assert abs(height-1.686)<.0001
scale=110.4
_,bindings=gait_gate.bindings('mm6','mm6_dru1.glb')
assert [r['skin'] for r in bindings] == tiers
for row in bindings:
    row['scale']=scale
    row['model']=str(path)
    a=row['animation']
    assert a['sockets']==dict(palm_left='Socket_Palm_Left',palm_right='Socket_Palm_Right')
    assert set(a['sockets'].values()).issubset(names)
    a.update(stride_length=1.22,run_stride_length=2.17)
    a['look'].update(max_yaw_degrees=45,max_pitch_degrees=20)
    for k,item in a['events'].items():item['impact']=.833 if k=='cast' else .7
    assert a['run']=='Jog' and a['cast']=='Cast'
    assert set(row['clips'].values()) == set(roles)-{'Jog','Cast'}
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
for level in ['1','2','3']:
    body, head = static['levels'][level]['prims']
    assert body['mask_mode']=='RGBA' and body['ramps_match']
    for pr in body, head:
        assert pr['own_maps'] and not pr.get('variant_issues')
(review/'lods/static.json').write_text(json.dumps(static,indent=2)+'\n')
report = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
              closure=closure, triangles=counts, shadows=shadows, shadow_probe=sample, mapped_primitives=mappings, variants=tiers,
              bind_error_mm=rest_error, corners=counts[0]*3, joints=len(model.joints),
              max_weight_error=float(max(weights)), clips=clips, standing_height_m=height, scale=scale)
(review/'gate_s4.json').write_text(json.dumps(report,indent=2)+'\n')
print('Gate S4',counts,'height',height,'scale',scale,'weight error',max(weights),'bind error mm',rest_error)
