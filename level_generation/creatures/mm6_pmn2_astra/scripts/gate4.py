"""Audit runtime names, clips, skinning, staff sockets, floor and static Free Haven expectations."""
from inputs import *
import hashlib,io,re,subprocess
from motion import roles,C
from colour_gate import skin_test
stage6='--s6b' in sys.argv
out=P/'review'/('s6b' if stage6 else 's4')
reference=P/'work/s6b' if stage6 else work
base=P/'work/s4'
body=P/'export/mm6_pmn2_astra.glb'
staff=P/'export/mm6_pmn2_staff_astra.glb'
g=Glb(body)
doc=g.json
m=Model(g)
prop=Glb(staff)
q=Model(prop)
tiers=['pmn2_'+k for k in 'abcd']
names=[n['name'] for n in doc['nodes']]
def node(k):return names.index(k)
assert len(names)==len(set(names))
for k in ['mixamorig:Spine','mixamorig:Neck','mixamorig:Head','Socket_Palm_Left','Socket_Palm_Right',
          'Staff','Socket_Staff_Head','StaffTip']:node(k)
assert m.parent[node('Staff')]==node('mixamorig:RightHand')
assert m.parent[node('Socket_Staff_Head')]==m.parent[node('StaffTip')]==node('Staff')
assert len(m.joints)==101 and doc['nodes'][node('Mage')]['mesh']==0
assert prop.json['nodes']==[{'name':'Staff','mesh':0}] and not q.clips
ext='KHR_materials_variants'
assert [t['name'] for t in doc['extensions'][ext]['variants']]==tiers
materials=doc['materials']
dyed=[mat['name'] for mat in materials if 'openyamm_region_ramps' in mat.get('extras',{})
      and not re.search(r'_LOD[0-9]+$',mat['name'])]
assert dyed==['Mage_'+letter for letter in 'ABCD']
def check_geometry(asset,actor):
    d=asset.json
    ex=d['meshes'][0]['extras']
    assert ex['openyamm_lods']==[1,2,3]
    assert ex.get('openyamm_shadow_lods',[])==([4,5,6,7] if actor else [])
    counts=[]
    errors=[]
    for i,mesh in enumerate(d['meshes']):
        counts.append(sum(d['accessors'][p['indices']]['count']//3 for p in mesh['primitives']))
        for j,p in enumerate(mesh['primitives']):
            attr=p['attributes']
            pos=asset.accessor(attr['POSITION'])
            assert np.isfinite(pos).all()
            bounds=d['accessors'][attr['POSITION']]
            assert np.allclose(pos.min(0),bounds['min']) and np.allclose(pos.max(0),bounds['max'])
            assert asset.accessor(p['indices']).max()<len(pos)
            if not actor:
                assert 'openyamm_region_ramps' not in d['materials'][p['material']]['extras']
                continue
            assert 'JOINTS_1' not in attr and 'WEIGHTS_1' not in attr
            assert asset.accessor(attr['JOINTS_0']).max()<len(m.joints)
            weights=asset.accessor(attr['WEIGHTS_0'])
            assert weights.min()>=0 and weights.shape==(len(pos),4)
            errors.append(float(abs(weights.sum(1)-1).max()))
            mapping=p['extensions'][ext]['mappings']
            assert sorted(t for e in mapping for t in e['variants'])==[0,1,2,3]
            mats=[materials[next(e['material'] for e in mapping if t in e['variants'])] for t in range(4)]
            assert p['material']==next(e['material'] for e in mapping if 0 in e['variants'])
            if j:
                assert all(x==mats[0] and x['name'].startswith('MageHead') and
                           'openyamm_region_ramps' not in x['extras'] for x in mats)
            else:
                assert len({str(x['extras']['openyamm_region_ramps']) for x in mats})==4
                assert len({x['extras']['openyamm_region_mask']['index'] for x in mats})==1
                assert all(x['pbrMetallicRoughness']==mats[0]['pbrMetallicRoughness'] for x in mats)
                assert all(x['normalTexture']==mats[0]['normalTexture'] for x in mats)
    assert all(a>b for a,b in zip(counts[:3],counts[1:4]))
    if actor:assert counts[4:]==counts[:4] and max(errors)<1e-6
    shapes={}
    for im in d['images']:
        v=d['bufferViews'][im['bufferView']]
        k=v.get('byteOffset',0)
        shapes[im['name']]=Image.open(io.BytesIO(asset.bin[k:k+v['byteLength']])).size
    if actor:
        assert shapes['pmn2_basecolor']==(2048,2048)
        assert all(shapes[k]==(1024,1024) for k in shapes if k.startswith('pmn2_') and k!='pmn2_basecolor')
    else:assert all(shapes[k]==(256,1024) for k in shapes if k.startswith('pmn2_staff'))
    return dict(triangles=counts,images=shapes,weight_error=max(errors,default=0))

result=dict(body=check_geometry(g,True),staff=check_geometry(prop,False),joint_count=len(m.joints),variants=tiers,
    recoloured=dyed,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (body,staff)})
def embedded(key):
    image=next(im for im in doc['images'] if im['name']=='pmn2'+key)
    view=doc['bufferViews'][image['bufferView']]
    k=view.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(g.bin[k:k+view['byteLength']])))

skin=result['skin']=skin_test(embedded)
def delta_rgb(a,b):return abs(np.array(skin[a])-skin[b]).max()
assert delta_rgb('Neck','Collar')<=3
assert max(delta_rgb(i,j) for i in skin if i.startswith('Face') for j in skin if j.startswith(('Arm','Hand')))<=8
bind=np.load(work/'bound.npz')
for asset,labels in [(g,['Mage_A','MageHead']),(prop,['Ash'])]:
    for j,key in enumerate(labels):
        primitive=asset.json['meshes'][0]['primitives'][j]
        ids=np.load(base/(key+'_ids.npy'))
        faces=asset.accessor(primitive['indices']).astype(int).reshape(-1,3)
        if key=='Ash':
            expected=np.load(work/'pole.npz')['tri']
            uv=np.load(work/'staff_uv.npz')['uv']
        else:
            expected=bind['tri'][bind['head']==j]
            uv=bind['uv'][bind['head']==j]
        assert np.array_equal(ids[faces],expected)
        assert np.max(abs(asset.accessor(primitive['attributes']['TEXCOORD_0'])[faces]*[1,-1]+[0,1]-uv))<1e-6
ids=np.concatenate([np.load(base/(k+'_ids.npy')) for k in ('Mage_A','MageHead')])
ash=np.load(base/'Ash_ids.npy')
wood=q.skinned_positions(q.world({}))[0][0]
def posed(world):return np.vstack([v for v,_ in m.skinned_positions(world)])@C.T*1000
def err(x,y):return float(np.max(np.linalg.norm(x-y,axis=1)))
result['bind_mm']=err(posed(m.world({})),bind['v'][ids]*1000)
assert result['bind_mm']<.01 and err(wood@C.T*1000,np.load(work/'pole.npz')['v'][ash])<.001
assert set(m.clips)==set(roles) and len(doc['animations'])==10
expected=dict(Standing=2.,Walking=1.0417,Running=.6667,Attack=1.2083,Cast=1.2083,Hit=.75,Death=1.4167,Dead=.0417,
              Jog=.74,Fidget=3.)
clips=result['clips']={}
for k,last in roles.items():
    samples=m.clip_times(k)
    assert np.allclose(samples,np.arange(last+1)/60,atol=1e-7) and abs(samples[-1]-expected[k])<.01
    actual=np.load(reference/(k+'_actual.npy'),mmap_mode='r')
    stick=np.load(reference/(k+('_master_staff.npy' if stage6 else '_stick.npy')),mmap_mode='r')
    delta=[]
    for i,time in enumerate(samples):
        world=m.world(m.sample(k,time))
        v=posed(world)
        a=world[node('Staff')]
        p=(wood@a[:3,:3].T+a[:3,3])@C.T*1000
        socket=world[node('Socket_Staff_Head')][:3,3]
        assert np.linalg.norm(socket-(a[:3,3]+.464*a[:3,1]))<1e-6
        delta.append([err(v,actual[i,ids]),err(p,stick[i,ash]),v[:,2].min(),p[:,2].min(),
                      np.linalg.norm(socket[[0,2]])*99.944016])
    e,t,f,b,r=np.array(delta).T
    assert max(e.max(),t.max())<.04 and min(f.min(),b.min())>-.01
    if k not in ('Death','Dead'):assert f.max()<20
    row=clips[k]=dict(seconds=samples[-1],keys=len(samples),body_mm=e.max(),staff_mm=t.max(),
        lowest_body_mm=[f.min(),f.max()],lowest_staff_mm=b.min(),max_socket_radius=r.max())
    if stage6:
        row['target_s']=expected[k]
        row['duration_error_s']=abs(expected[k]-samples[-1])
        if k in ('Standing','Walking','Jog','Running','Fidget','Dead'):
            start=m.world(m.sample(k,samples[0]))
            row['loop_matrix_max']=float(abs(start-world).max())
            assert row['loop_matrix_max']<1e-5,(k,row)
        if k=='Death':
            assert np.allclose(world,m.world(m.sample('Dead',0)),atol=1e-6)
    assert r.max()<150
    if k in ('Attack','Cast'):
        impact=(46 if k=='Cast' else 48)/60 if stage6 else .98
        for time in (.25,impact):
            socket=m.world(m.sample(k,time))[node('Socket_Staff_Head')][:3,3]
            row[f'socket_{time}_m']=socket.tolist()
    print(k,row,flush=True)
assert abs(m.highest('Standing',0)-1.8)<1e-5
shadow=P.parent/'audit_mm678_20261111/lod_audit/shadow_check.py'
result['shadows']=json.loads(subprocess.check_output([sys.executable,shadow,'99.944016',body]))
(out/'gates.json').write_text(json.dumps(result,indent=2))
