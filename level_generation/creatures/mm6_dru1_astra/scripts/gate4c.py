"""Audit v2 parity at face corners, both representations of the cloth and every keyed floor sample."""
from fix4c import *
sys.path.insert(0,str(P.parent/'claude_shared/postprocess'))
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from floor_audit import audit
import gait_gate
import subprocess

def edges(g,l):
    a,t,v=geometry(g,g.json['meshes'][l]['primitives'][2])
    assert (classify(v[t])>0).all()
    ids,first,inv=np.unique(v,return_index=True,return_inverse=True)
    inv=inv.ravel()
    for k in ('POSITION','WEIGHTS_0','JOINTS_0'):
        assert a[k].tobytes()==a[k][first[inv]].tobytes(),(l,k)
    tri=inv[t]
    directed=np.stack((tri,np.roll(tri,1,1)),2).reshape(-1,2)
    unique,n=np.unique(np.sort(directed,1),axis=0,return_counts=True)
    assert (n==2).all() and len(np.unique(directed,axis=0))==len(directed)
    # Test every other cloth vertex against the open segment in physical coordinates.
    p=a['POSITION'][first].astype(float)
    start,end=p[unique.T]
    line=end-start
    length=norm(line,axis=1)
    assert length.min()>0
    nearby=cKDTree(p).query_ball_point((start+end)/2,length/2+1e-7)
    for j,candidates in enumerate(nearby):
        ids=[i for i in candidates if i not in unique[j]]
        if not ids:continue
        rel=p[ids]-start[j]
        distance=norm(np.cross(rel,line[j]),axis=1)/length[j]
        along=rel@line[j]/length[j]
        assert not ((distance<1e-7)&(along>0)&(along<length[j])).any(),(l,j)
    return dict(edges=len(unique),vertices=len(p),duplicates=len(v)-len(p),open=0,t_junctions=0,
                unequal_positions_joints_weights=0)

def view(g,k):
    desc=g.json['bufferViews'][k]
    i=desc.get('byteOffset',0)
    return g.bin[i:i+desc['byteLength']]

def validate():
    path=job/'candidate.glb'
    assert hashlib.sha256(backup.read_bytes()).hexdigest()==v2sha
    g,old=Glb(path),Glb(backup)
    m=Model(g)
    doc=g.json
    shift=np.load(job/'offset.npy')
    for key in ['nodes','skins','animations','extensions']:
        assert doc[key]==old.json[key]
    assert len(m.clips)==9 and set(m.clips)==set(roles) and len(m.joints)==110
    assert doc['meshes'][4:]==old.json['meshes'][4:]
    assert doc['materials'][:len(old.json['materials'])]==old.json['materials']
    assert doc['textures'][:len(old.json['textures'])]==old.json['textures']
    assert doc['images'][:len(old.json['images'])]==old.json['images']
    changed_views=set()
    for l in range(4):
        before=old.json['meshes'][l]['primitives']
        after=doc['meshes'][l]['primitives']
        body=before[0]
        changed_views.update(doc['accessors'][i]['bufferView'] for i in
                             [body['indices'],*body['attributes'].values()])
        if l>=2:
            index,rgb=hairline(old,l)
            assert np.array_equal(np.array(img(g,index)),rgb)
            changed_views.add(doc['images'][index]['bufferView'])
        if l==3:
            changed_views.add(doc['accessors'][before[1]['attributes']['NORMAL']]['bufferView'])
        for i,pr in enumerate(after):
            a,t,v=geometry(g,pr)
            ref=before[i%2]
            b,u,r=geometry(old,ref)
            q=classify(r[u])
            sel=q>0 if i==2 else q==0
            assert np.array_equal(v[t],r[u[sel]])
            assert set(a)==set(b)
            for k,values in a.items():
                expected=b[k][u[sel]]
                if i==2 and k=='POSITION':
                    delta=shift[v[t]][:,:,[0,2,1]]*[1,1,-1]
                    touched=(delta!=0).any(2)
                    expected[touched]+=delta[touched]
                if i==2 and k=='TEXCOORD_0':
                    assert values.min()>0 and values.max()<1
                    continue
                if i==2 and k=='NORMAL':
                    rim=(q[sel]==3)[:,None]&np.isin(v[t],np.array(section['Cloak'])[:,:,[0,-1]])
                    expected[rim]=[0,0,1]
                if l==3 and i==1 and k=='NORMAL':
                    expected=brow_normals(b,u,r)[u]
                assert values[t].tobytes()==expected.tobytes(),(l,i,k)
        for j in range(3):
            material=doc['materials'][after[2]['material']+j]
            ref=doc['materials'][body['material']+j]
            assert material['extras']['openyamm_region_ramps']==ref['extras']['openyamm_region_ramps']
            assert np.all(np.asarray(img(g,material['extras']['openyamm_region_mask']['index']))==[255,0,0,0])
    for i in range(len(old.json['bufferViews'])):
        if i not in changed_views:assert view(g,i)==view(old,i),i
    for i,a in enumerate(old.json['accessors']):
        if a['bufferView'] not in changed_views:assert doc['accessors'][i]==a
    errors=[]
    for mesh in doc['meshes']:
        for pr in mesh['primitives']:
            a=pr['attributes']
            weights=g.accessor(a['WEIGHTS_0'])
            assert weights.shape[1]==4 and weights.min()>=0 and g.accessor(a['JOINTS_0']).max()<110
            errors.append(abs(weights.sum(1)-1).max())
            maps=pr['extensions']['KHR_materials_variants']['mappings']
            assert sorted(i for v in maps for i in v['variants'])==[0,1,2]
    assert max(errors)<1e-5
    checks={}
    for name,obj in [('source',g),('desktop',Glb(cooked('new')))]:
        checks[name]=[edges(obj,l) for l in range(4)]
        print(name,checks[name],flush=True)

    # Compare every skinned colour vertex with the v2 bake plus the same keyed local displacement.
    refs=np.concatenate([geometry(g,pr)[2] for pr in doc['meshes'][0]['primitives']])
    clips={}
    for key in roles:
        samples=np.load(w/f's4b/{key}_skin.npy',mmap_mode='r')
        assert len(samples)==len(m.clip_times(key))
        floor=[]
        maximum=0
        for i,frame in enumerate(samples):
            world=m.world(m.sample(key,i/60))
            verts=blender(np.vstack([v for v,t in m.skinned_positions(world)]))
            rot=(W@d[key+'R'][i].reshape(len(H),9)).reshape(-1,3,3)
            ref=frame+np.einsum('vij,vj->vi',rot,shift)
            maximum=max(maximum,1000*norm(verts-ref[refs],axis=1).max())
            floor.append(verts[:,2].min()*1000)
        assert maximum<.04,(key,maximum)
        clips[key]=dict(samples=len(samples),max_error_mm=maximum,floor_mm=[min(floor),max(floor)])
        print(key,clips[key],flush=True)
    _,bindings=gait_gate.bindings('mm6','mm6_dru1.glb')
    for row in bindings:
        row['model']=str(path)
        row['scale']=110.4
    results=audit('mm6',None,2.5,.01,actors=bindings)
    assert len(results)==3 and not any(r['problems'] for r in results),results
    (proof/'floor.json').write_text(json.dumps(results,indent=2)+'\n')
    static_script=P.parent/'audit_mm678_20261111/lod_audit/lod_static.py'
    import os
    report=json.loads(subprocess.check_output([sys.executable,static_script,path],
                                             env=dict(os.environ,LOD_STATIC_NO_SHADOW='1')))
    assert report['tris']==report['shadow_tris']==[12276,5188,2322,1340]
    for level in report['levels'].values():
        assert len(level['prims'])==3
        for pr in level['prims']:
            assert pr['own_maps'] and pr['ramps_match'] and not pr.get('variant_issues')
    (proof/'static.json').write_text(json.dumps(report,indent=2)+'\n')
    record=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),v2=v2sha,bytes=path.stat().st_size,
                joints=len(m.joints),max_weight_error=float(max(errors)),clips=clips,cloth=checks,
                moved=int((norm(shift,axis=1)>0).sum()),max_mm=1000*norm(shift,axis=1).max(),
                unchanged_buffers=len(old.json['bufferViews'])-len(changed_views))
    (proof/'parity.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Parity and floor passed',record['sha256'])
if __name__=='__main__':validate()
