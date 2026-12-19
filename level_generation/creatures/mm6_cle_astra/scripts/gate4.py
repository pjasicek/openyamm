"""Audit the standalone export against the fitted Blender mesh, keyed motion, maps and a scratch MM6 binding."""
from pathlib import Path
import hashlib, io, json, os, subprocess, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared/postprocess'))
import yaml
from bind import roles,prop,keys
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
import stride_audit
from floor_audit import audit, glb_pose

work, review = P / 'work', P / 'review/s4'
s5 = 's5' in sys.argv
samples = work/'s5' if s5 else work
if s5:review = P/'review/s5'
path = P / 'export' / 'mm6_cle.glb'
glb = glb_pose.Glb(path)
model = glb_pose.Model(glb)
doc = glb.json
names = [n.get('name') for n in doc['nodes']]
xb = names.index('Staff')
assert names.index('Socket_Staff_Head') in doc['nodes'][xb]['children'] and xb in model.joints
node, = [n for n in doc['nodes'] if 'mesh' in n]
assert node['name'] == 'Cleric' and node['skin'] == 0 and len(doc['skins']) == 1
assert set(model.clips) == set(roles) and len(model.joints) == 109
assert doc['animations'][model.clips['Attack']]['extras']['impact_s'] == .5333
ext = 'KHR_materials_variants'
tiers = [v['name'] for v in doc['extensions'][ext]['variants']]
assert tiers == ['cle_a', 'cle_b', 'cle_c']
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
assert counts[0] == 12000 and counts[-1] >= .12 * counts[0]
assert all(a>b for seq in (counts, shadows) for a,b in zip(seq,seq[1:]))
assert max(weights) < .0001

def png(tex):
    image = doc['images'][doc['textures'][tex['index']]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    return bytes(glb.bin[start:start+view['byteLength']])

sets=json.loads((P/'textures/cle_ramps.json').read_text())['materials'][0]
for level,j in enumerate(lod):
    for i,pr in enumerate(doc['meshes'][j]['primitives']):
        vmap=pr['extensions'][ext]['mappings']
        materials=[doc['materials'][next(v['material'] for v in vmap if k in v['variants'])] for k in range(3)]
        mat=materials[0]
        pbr=mat['pbrMetallicRoughness']
        refs=dict(basecolor=pbr['baseColorTexture'],orm=pbr['metallicRoughnessTexture'],normal=mat['normalTexture'])
        if i==0:refs['region_mask']=mat['extras']['openyamm_region_mask']
        for variant,tier in zip(materials,tiers):
            assert variant['pbrMetallicRoughness']==pbr and variant['normalTexture']==mat['normalTexture']
            if i==0:
                assert variant['extras']['openyamm_region_ramps']==sets['ramps'][tier]
                assert variant['extras']['openyamm_region_mask']==refs['region_mask']
        if level<2:
            for kind,ref in refs.items():
                stem='cle_head' if i else 'cle'
                assert png(ref)==(P/f'textures/{stem}_{kind}.png').read_bytes()
        else:
            assert all(Image.open(io.BytesIO(png(ref))).width==((512,128),(256,64))[level-2][i] for ref in refs.values())
def yup(v):
    return v[..., [0,2,1]] * [1,1,-1]
bind = np.load(work/'bound4.npz')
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
weapon = glb_pose.Model(glb_pose.Glb(P/'export/mm6_cle_staff_astra.glb'))
pole, = [v for v,tri in weapon.skinned_positions(weapon.world({}))]
pole_ids=cKDTree(yup(prop['v'])).query(pole*1000)
assert max(pole_ids[0])<.001
for name, frames in roles.items():
    attachment = np.load(samples/(name+'_combined.npy'), mmap_mode='r')[:,len(bind['v']):][:,pole_ids[1]]
    prop_errors = []
    expected = np.load((samples/(name+'_skin.npy') if s5 else work/('s4_'+name+'.npy')), mmap_mode='r')
    times = model.clip_times(name)
    assert np.allclose(times, np.arange(frames+1)/60, rtol=0, atol=1e-6)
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
                       floor_mm=[min(floor),max(floor)], max_error_mm=max(errors), staff_error_mm=max(prop_errors))
    print(name,clips[name],flush=True)
    assert max(errors + prop_errors) < .04, name

for name in ('Walking','Jog'):
    measured, contact = stride_audit.measure(model, name)
    feet = stride_audit.measure_feet(model, name)
    clips[name].update(stride_m=measured, foot_stride_m=feet, contact=contact)
height = model.highest('Standing',0)
binding = P.parents[2]/'assets_dev/worlds/mm6/models/actors.yml' if s5 else review/'actors.yml'
rows = yaml.safe_load(binding.read_text())['actors']
bindings = [r for r in rows if r['descriptor'] in ('Cleric A', 'Cleric B', 'Cleric C')]
assert [r['skin'] for r in bindings] == tiers
scale = bindings[0]['scale']
for row in bindings:
    assert row['scale'] == scale and row['model'].endswith('/mm6_cle.glb')
    row['model'] = str(path)
    prop, = row['attachments']
    assert prop['node'] == 'Staff' and prop['model'].endswith('/mm6_cle_staff_astra.glb')
    prop['model'] = str(P/'export/mm6_cle_staff_astra.glb')
    a = row['animation']
    assert set(a['look']['nodes'] + [a['upper_body_root']]) <= set(names)
    assert a['events']['attack_melee']['impact'] == a['events']['attack_ranged']['impact'] == .5333
(samples/'scratch_bindings.json').write_text(json.dumps(dict(actors=bindings),indent=2)+'\n')
results = audit('mm6',None,2.5,.01,actors=bindings)
(review/'floor.json').write_text(json.dumps(results,indent=2)+'\n')
assert not any(r['problems'] for r in results), results
staff=weapon.glb
assert staff.json['extensions'][ext]==doc['extensions'][ext]
assert [n['name'] for n in staff.json['nodes']]==['Staff']
staff_tris=[sum(staff.json['accessors'][p['indices']]['count']//3 for p in mesh['primitives']) for mesh in staff.json['meshes']]
assert len(staff_tris)==4 and staff_tris[0]==894
for mesh in staff.json['meshes']:
    assert mesh['primitives'][0]['extensions'][ext]['mappings'][0]['variants']==[0,1,2]
def inventory(g):
    d=g.json
    n=[entry['name'] for entry in d['nodes']]
    parent={n[k]:n[i] for i,a in enumerate(d['nodes']) for k in a.get('children',[])}
    return dict(nodes=n,joints=[n[j] for s in d.get('skins',[]) for j in s['joints']],
                parents=parent,clips=[c['name'] for c in d.get('animations',[])],
                variants=[t['name'] for t in d['extensions'][ext]['variants']],
                meshes=[m['name'] for m in d['meshes']])
diff={}
for obj,g in [('mm6_cle',glb),('mm6_cle_staff',staff)]:
    old=inventory(glb_pose.Glb(work/f'before_install/{obj}.glb'))
    new=inventory(g)
    diff[obj]={k:dict(removed=sorted(set(old[k])-set(new[k])),added=sorted(set(new[k])-set(old[k]))) for k in new if k!='parents'}
    diff[obj]['reparented']={k:[old['parents'].get(k),new['parents'].get(k)] for k in new['nodes'] if k in old['nodes'] and old['parents'].get(k)!=new['parents'].get(k)}
    diff[obj].update(installed=old,proposed=new)
(review/'names.json').write_text(json.dumps(diff,indent=2))
report=dict(triangles=counts,shadows=shadows,staff=staff_tris,mappings=mappings,variants=tiers,
           joints=len(model.joints),rest_error_mm=rest_error,max_weight_error=float(max(weights)),
           standing_height=height,clips=clips)
(review/'runtime.json').write_text(json.dumps(report,indent=2,default=float))
