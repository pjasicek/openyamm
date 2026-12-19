"""Audit exports, propose bindings locally and sample expected positions for a clean import."""
from actions import *
from between import half
from floor_audit import audit
import json,yaml,hashlib,subprocess,os
out=R/'s4'
path=P/'export/mm6_nobl_astra.glb'
prop=P/'export/mm6_nobl_sword_astra.glb'
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def closed_cape(g,pr):
    # Weld the UV and normal splits before counting the two uses of every hem edge.
    a=pr['attributes']
    v=g.accessor(a['POSITION'])
    points,weld=np.unique(v,axis=0,return_inverse=True)
    t=weld.ravel()[g.accessor(pr['indices']).ravel().astype(int)].reshape(-1,3)
    graph=coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,1,1).ravel())),shape=(len(points),)*2)
    _,component=connected_components(graph,directed=False)
    cape=component[points[:,2].argmin()]
    faces=t[component[t[:,0]]==cape]
    edges=np.stack((faces,np.roll(faces,1,1)),axis=2).reshape(-1,2)
    ordered,counts=np.unique(np.sort(edges,1),axis=0,return_counts=True)
    assert (counts==2).all() and len(faces)>150
    assert len(ordered)==len(faces)+len(np.unique(faces))-2
    return len(ordered)
summary={}
for file,actor in [(path,True),(prop,False)]:
    g=Glb(file)
    doc=g.json
    extension='KHR_materials_variants'
    tiers=[q['name'] for q in doc['extensions'][extension]['variants']]
    assert tiers==['nobl_a','nobl_b','nobl_c']
    base=doc['meshes'][0]
    assert base['extras']['openyamm_lods']==[1,2,3]
    counts=[]
    cape=[]
    if actor:
        assert base['extras']['openyamm_shadow_lods']==[4,5,6,7]
        assert len(doc['skins'][0]['joints'])==110
        assert [node['name'] for node in doc['nodes'] if 'mesh' in node]==['Swordsman']
        old=Glb(W/'candidate.glb')
        for field in ('nodes','skins'):
            assert doc[field]==old.json[field]
        for a,b in zip(doc['animations'],old.json['animations'],strict=True):
            assert a['channels']==b['channels'] and a['name']==b['name']
            for i,j in zip(a['samplers'],b['samplers'],strict=True):
                for field in ('input','output'):assert np.array_equal(g.accessor(i[field]),old.accessor(j[field]))
    for level,mesh in enumerate(doc['meshes']):
        if actor and level<4:cape.append(closed_cape(g,mesh['primitives'][0]))
        count=0
        for pr in mesh['primitives']:
            mappings=pr['extensions'][extension]['mappings']
            assert sorted(k for m in mappings for k in m['variants'])==[0,1,2]
            att=pr['attributes']
            idx=g.accessor(pr['indices']).ravel().astype(int)
            assert idx.max()<len(g.accessor(att['POSITION']))
            if actor:
                w=g.accessor(att['WEIGHTS_0'])
                assert w.min()>=0 and np.abs(w.sum(1)-1).max()<.0001
                assert int(g.accessor(att['JOINTS_0']).max())<110
            count+=len(idx)//3
        counts.append(count)
    assert all(a>b for a,b in zip(counts[:3],counts[1:4]))
    if actor:assert counts[4:]==counts[:4]
    summary[file.name]=dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest(),triangles=counts,bytes=file.stat().st_size)
    if actor:summary[file.name]['closed_cape_edges']=cape
    print(file.name,counts,cape)
models_dir=P.parents[2]/'assets_dev/worlds/mm6/models'
bindings=[r for r in yaml.safe_load((models_dir/'actors.yml').read_text())['actors']
          if r['descriptor'] in ['Nobleman '+k for k in 'ABC']]
assert [row['skin'] for row in bindings]==tiers
for row in bindings:
    assert row['scale']==109.874099 and row['attachments'][0]['node']=='Sword'
    a=row['animation']
    a['look']['nodes']=['Bip01 Neck','Bip01 Head']
    a['upper_body_root']='Bip01 Spine'
    a['events']['attack_melee']['impact']=.60
    assert set(a['look']['nodes']+[a['upper_body_root']])<=set(keys)
    assert set(row['clips'].values())|{a[k] for k in ('cast','run','sprint')}<=set(durations)
(out/'bindings.yml').write_text(yaml.safe_dump(dict(actors=bindings),sort_keys=False))
for row in bindings:
    row['model']=str(path)
    row['attachments'][0]['model']=str(prop)
floor=audit('mm6',None,2.5,.01,actors=bindings)
(out/'floor.json').write_text(json.dumps(floor,indent=2))
assert len(floor)==3 and all(not row['problems'] and row['kind']=='ground' for row in floor)
checks=P.parent/'audit_mm678_20261111/lod_audit'
for file,args in [('shadow_check.py',['109.874099',path]),('lod_static.py',[path])]:
    data=json.loads(subprocess.check_output([sys.executable,checks/file,*args],text=True,
               env=dict(os.environ,LOD_STATIC_NO_SHADOW='1')))
    (out/(file[:-3]+'.json')).write_text(json.dumps(data,indent=2))
assert data['tris']==data['shadow_tris']==summary[path.name]['triangles'][:4]
(out/'export.json').write_text(json.dumps(summary,indent=2))
np.save(W/'bind4.npy',V*.001)
for name in durations:
    a=np.load(W/f'{name}.npz')
    t,x,r=half(a['t'],a['x'],a['r'])
    v=np.array([skin(h,m)[:len(V)] for h,m in zip(x,r)],dtype='f')
    np.savez(W/f'parity_{name}.npz',v=v,t=t,anchor=x[:,ids['Sword']])
