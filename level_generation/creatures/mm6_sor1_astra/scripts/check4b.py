"""Verify the frozen rig, all eight collar copies and tier-mask data in the delivered GLBs."""
from review4 import *
from pose_gate import validate
from paint3 import mask
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from transfer_textures import rasterize

out=P/'review/s4b'
tips=np.array(s['collar'])[[0,7]][:,[0,-1]].flatten()
necklace=np.arange(s['roses'][-1][-1]+1,len(V))
edge=np.abs(V[necklace,0]).max()
assert np.abs(V[tips,0]).max()<edge
assert np.all(joints[tips,0]==index['Collar']) and np.all(weight[tips,0]==1)
assert np.all(joints[necklace,0]==index['Spine3']) and np.all(weight[necklace,0]==1)
prior=np.load(work/'pre4b/s2/rig.npz')['v']
expected=np.unique(np.round(V[tips]-prior[tips],2),axis=0)
copies=[]
for g,name in ((body,'mm6_sor1_astra.glb'),(staff4,'mm6_sor1_staff_astra.glb')):
    old=Glb(work/'pre4b/export'/name)
    assert len(g.bin)-g.json['buffers'][0]['byteLength'] in range(4)
    for k in ('nodes','animations','meshes','skins','extensions','materials','accessors'):
        if k in ('materials','accessors'):
            assert len(g.json[k])==len(old.json[k])
        else:assert g.json.get(k)==old.json.get(k),k
    positions={mesh['primitives'][0]['attributes']['POSITION']:i for i,mesh in enumerate(g.json['meshes'])}
    for i,desc in enumerate(g.json['accessors']):
        assert dict(desc,bufferView=0)==dict(old.json["accessors"][i],bufferView=0)
        x,y=g.accessor(i),old.accessor(i)
        if np.array_equal(x,y):continue
        assert g is body and i in positions
        changed=np.any(x!=y,axis=1)
        delta=(x[changed]-y[changed])@C.T*1000
        assert len(np.unique(delta.round(2),axis=0))==4
        assert cKDTree(expected).query(delta)[0].max()<.01
        if positions[i]<4:
            assert cKDTree(V[tips]).query(x[changed]@C.T*1000)[0].max()<.001
        copies.append(positions[i])
    for mat,before in zip(g.json['materials'],old.json['materials']):
        pbr=mat['pbrMetallicRoughness']
        assert pbr['metallicFactor']==0
        if not mat['name'].startswith('sor1_c') or g is staff4:assert mat==before
    for level in range(4):
        for part,(attr,faces,materials) in enumerate(meshes(g,level)):
            data,orig=texture(g,materials[0]),texture(old,materials[0])
            assert np.array_equal(data[1],orig[1])
            if g is body:assert np.array_equal(data[3],orig[3])
            if level==0 and g is body:
                _,inside,_,dyed=mask(('body','head')[part],len(data[0]))
                check=inside & dyed
            else:check=data[1][:,:,0]>128
            assert np.array_equal(data[0][check],orig[0][check]),(name,part,level)
            spec=g.json['materials'][materials[0]]['pbrMetallicRoughness']['metallicRoughnessTexture']
            orm=read(g,spec)
            previous=read(old,spec)
            assert not orm[:,:,2].any()
            if g is body and part==0:
                # The LOD atlases re-pad empty texels. Only triangle interiors have material assignments.
                if level:
                    _,x,y,_=rasterize(attr['TEXCOORD_0'][faces],len(orm))
                    orm,previous=orm[y,x],previous[y,x]
                print('Covered spec/roughness changes',level,np.sum((orm!=previous).reshape(-1,3),0),flush=True)
                assert np.array_equal(orm[...,1:],previous[...,1:])
                assert (orm[...,0]<=previous[...,0]).all()
            else:assert np.array_equal(orm,previous)
    texture.cache_clear()
    print(name,'passed',flush=True)
assert sorted(copies)==list(range(8))
report=dict(clips=validate(),tip_x_mm=V[tips,0].tolist(),necklace_edge_mm=edge,meshes=sorted(copies))
(out/'gate.json').write_text(json.dumps(report,indent=2)+'\n')
