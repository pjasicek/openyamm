"""Cross-check runtime GLBs, bindings, every action key and scratch floor audit."""
from review4 import *
import floor_audit,yaml,hashlib
from collections import Counter
export=P/'export'
rows=yaml.safe_load((P/'review/ACTORS_ROWS.yml').read_text())
installed=yaml.safe_load((root/'assets_dev/worlds/mm6/models/actors.yml').read_text())['actors']
prior=[r for r in installed if r['descriptor'] in {a['descriptor'] for a in rows}]
assert prior==yaml.safe_load((work/'before_install/actors_rows.yml').read_text()) and len(rows)==len(prior)==3
def inventory(glb):
    j=glb.json
    n=j['nodes']
    return dict(nodes=[p['name'] for p in n],parents={n[i]['name']:node['name'] for node in n for i in node.get('children',[])},
        sockets=[node['name'] for node in n if node['name'].startswith('Socket_')],
        materials=[a['name'] for a in j['materials']],variants=[v['name'] for v in j['extensions'][ext]['variants']],
        clips={a['name']:round(float(Model(glb).clip_times(a['name'])[-1]),6) for a in j.get('animations',[])},
        mesh_nodes=[p['name'] for p in n if 'mesh' in p],joints=len(Model(glb).joints),
        triangles=[sum(j['accessors'][p['indices']]['count']//3 for p in mesh['primitives']) for mesh in j['meshes']])
tiers=['sor1_'+k for k in 'abc']
results={}
for glb,stem,label in [(body,'mm6_sor1','Sorcerer'),(staff4,'mm6_sor1_staff','B_Staff')]:
    path=export/(stem+'_astra.glb')
    before=Glb(work/f'before_install/{stem}.glb')
    old=inventory(before)
    new=inventory(glb)
    print(label,old['clips'],old['variants'],old['mesh_nodes'],old['joints'],old['sockets'],new['triangles'],flush=True)
    results[stem]=dict(before=old,after=new,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    assert new['mesh_nodes']==[label] and new['variants']==tiers
    doc=glb.json
    extras=doc['meshes'][0]['extras']
    assert extras['openyamm_lods']==[1,2,3]
    if glb is body:
        assert extras['openyamm_shadow_lods']==[4,5,6,7] and new['joints']==110
        assert new['triangles'][:4]==new['triangles'][4:]
        assert new['parents']['Socket_Staff_Head']=='B_Staff' and new['parents']['B_Staff']=='Bip01 R Hand'
        assert set(new['clips'])==set(clips)
        for t,(a,b) in zip(new['triangles'],[(1,12000),(4500,5200),(1900,2400),(1000,1250)]):assert a<=t<=b
    else:
        assert not new['clips'] and not new['joints'] and len(new['nodes'])==1
        assert np.allclose(Model(glb).world({})[0],np.eye(4))
        for lv in range(4):
            a=meshes(glb,lv)[0][0]
            y=a['POSITION'][:,1]
            assert np.allclose([min(y),max(y)],[-1.05,.71],atol=.001)
    for k,mesh in enumerate(doc['meshes']):
        for p in mesh['primitives']:
            a=p['attributes']
            mappings=p['extensions'][ext]['mappings']
            assert sorted(i for row in mappings for i in row['variants'])==[0,1,2]
            assert all(doc['materials'][row['material']]['name'].startswith(tiers[row['variants'][0]]) for row in mappings)
            if glb is body:
                v=glb.accessor(a['WEIGHTS_0'])
                assert v.shape[1]==4 and np.allclose(v.sum(1),1) and v.min()>=0 and glb.accessor(a['JOINTS_0']).max()<110
            assert np.isfinite(glb.accessor(a['POSITION'])).all()
    for mat in doc['materials']:
        pbr=mat['pbrMetallicRoughness']
        assert pbr['metallicFactor']==0 and not read(glb,pbr['metallicRoughnessTexture'])[:,:,2].any()
        assert 'openyamm_region_ramps' in mat['extras']
    if glb is body:
        node_names=set(new['nodes'])
        for k,r in enumerate(rows):
            assert r['skin']==tiers[k] and r['scale']==106.121 and r['descriptor']==prior[k]['descriptor']
            assert r['model']==f'worlds/mm6/models/{path.name}'
            assert r['attachments']==[dict(model='worlds/mm6/models/mm6_sor1_staff_astra.glb',node='B_Staff')]
            a=r['animation']
            assert set(a['look']['nodes']+list(a['sockets'].values())+[a['upper_body_root']])<=node_names
            assert set(list(r['clips'].values())+[a['cast'],a['run']])==set(clips)
            for role,clip,time,socket in [('attack_melee','Strike',.6,None),('attack_ranged','Attack',.75,'palm_left'),('cast','Cast',.85,'staff_head')]:
                assert r['clips'].get(role,a['cast'])==clip
                e=a['events'][role]
                assert e['impact']==time and 0<time<new['clips'][clip] and e.get('release')==socket
                if socket:assert socket in a['sockets']
(out/'inventory.json').write_text(json.dumps(results,indent=2))
# The look sheets can run during far-map transfer. Require identical base attributes and pose data.
base=Glb(work/'reduced.glb')
for p,q in zip(base.json['meshes'][0]['primitives'],body.json['meshes'][0]['primitives'],strict=True):
    assert np.array_equal(base.accessor(p['indices']),body.accessor(q['indices']))
    for k,i in p['attributes'].items():
        assert np.array_equal(base.accessor(i),body.accessor(q['attributes'][k]))
assert base.json['nodes']==body.json['nodes']
for a,b in zip(base.json['animations'],body.json['animations'],strict=True):
    assert a['channels']==b['channels']
    for x,y in zip(a['samplers'],b['samplers'],strict=True):
        for k in ['input','output']:
            assert np.array_equal(base.accessor(x[k]),body.accessor(y[k]))
from pose_gate import validate
report=validate()
standing=m.world(m.sample('Standing',0))
v=np.vstack([q for q,t in m.skinned_positions(standing)])
heights=[np.ptp(v[:,1])*r['scale'] for r in rows]
print('Body height',heights,flush=True)
assert np.ptp(heights)<1 and 175<min(heights) and max(heights)<200
(out/'gate.json').write_text(json.dumps(dict(clips=report,height=heights),indent=2))
scratch=[dict(r,model=str(export/Path(r['model']).name)) for r in rows]
floor=floor_audit.audit('mm6',None,2.5,.01,actors=scratch)
(out/'floor.json').write_text(json.dumps(floor,indent=2))
assert not any(item['problems'] for item in floor)
