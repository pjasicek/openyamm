"""Audit production bytes, skin seams and the correspondence used to retest the 6b samples."""
from hashlib import sha256
from PIL import Image
import io,json
from reduce7 import *
from verify_far_only import mesh_key
from inputs import root

def digest(raw):return sha256(raw).hexdigest()
report={}
for key,node in [('A','Mage'),('B','Mage'),('Staff','Staff')]:
    src=P/'export'/names[node]
    dest=(out/key if key!='Staff' else out)/names[node]
    assert src.read_bytes()==(root/'assets_source/worlds/mm6/models'/src.name.replace('_astra','')).read_bytes()
    old,x=lod.read_glb(src)
    doc,y=lod.read_glb(dest)
    row=report[key]=dict(source=digest(src.read_bytes()),candidate=digest(dest.read_bytes()),levels=[])
    for field in ('nodes','scenes','skins','materials','animations','textures','extensions','extensionsUsed'):
        assert old.get(field)==doc.get(field),field
    def static_bytes(d,raw):
        ids=[s['inverseBindMatrices'] for s in d.get('skins',[])]
        for clip in d.get('animations',[]):
            for sm in clip['samplers']:ids.extend([sm['input'],sm['output']])
        return b''.join(lod.accessor_bytes(d,raw,i) for i in ids)
    assert static_bytes(old,x)==static_bytes(doc,y)
    row['bind_animation_digest']=digest(static_bytes(doc,y))
    def picture(d,raw,i):
        view=d['bufferViews'][d['images'][i]['bufferView']]
        k=view.get('byteOffset',0)
        return raw[k:k+view['byteLength']]
    assert [m['name'] for m in old['meshes']]==[m['name'] for m in doc['meshes']]
    assert [m['name'] for m in old['images']]==[m['name'] for m in doc['images']]
    row['lod0_images']={}
    for i,img in enumerate(doc['images']):
        raw=picture(doc,y,i)
        if '_lod' not in img['name']:
            assert picture(old,x,i)==raw
            row['lod0_images'][img['name']]=digest(raw)
        else:
            assert picture(old,x,i)!=raw
            im=Image.open(io.BytesIO(raw))
            assert im.size==Image.open(io.BytesIO(picture(old,x,i))).size
            if img['name'].endswith('_mask'):
                def palette(im):
                    assert im.mode=='RGBA'
                    return set(np.array(im).view('u4').ravel())
                base=next(j for j,m in enumerate(doc['images']) if m['name']=='pmn2_region_mask')
                assert palette(im)<=palette(Image.open(io.BytesIO(picture(doc,y,base))))
    if key!='B':
        for i in ([0,4] if key=='A' else [0]):
            assert mesh_key(old,x,old['meshes'][i])==mesh_key(doc,y,doc['meshes'][i])
    ref=old['meshes'][0]['primitives']
    labels=['Mage_A','MageHead'] if key!='Staff' else ['Ash']
    index=[np.load(P/'work/s4'/(k+'_ids.npy')) for k in labels]
    for i,mesh in enumerate(doc['meshes']):
        if i>=4:
            assert lod.triangles(doc,i)==lod.triangles(doc,i-4)
            assert mesh['primitives'][0]['extensions']==old['meshes'][i]['primitives'][0]['extensions']
        groups=[]
        for j,pr in enumerate(mesh['primitives']):
            attr=pr['attributes']
            points=lod.floats(doc,y,attr['POSITION'])
            assert np.isfinite(points).all()
            f=lod.source_faces(doc,y,pr)
            assert f.min()>=0 and f.max()<len(points)
            channels=['POSITION']
            if 'WEIGHTS_0' in attr:channels+=['JOINTS_0','WEIGHTS_0']
            def rows(d,raw,att):
                return np.hstack([lod.rows(d,raw,att[k]) for k in channels])
            if i>=4:
                groups.append(rows(doc,y,attr)[f])
                continue
            assert pr.get('extensions')==old['meshes'][i]['primitives'][j].get('extensions')
            if i<2:channels+=['TEXCOORD_0','NORMAL']
            source=rows(old,x,ref[j]['attributes'])
            lookup={r.tobytes():n for r,n in zip(source,index[j])}
            used=np.array([lookup[r.tobytes()] for r in rows(doc,y,attr)])
            groups.append(used[f])
            if i<2:
                tex=lod.floats(doc,y,attr['TEXCOORD_0'])[f]
                assert (np.linalg.det(tex[:,1:]-tex[:,:1])<0).all()
        if i>=4:
            _,inv=np.unique(groups[0].reshape(-1,groups[0].shape[-1]),axis=0,return_inverse=True)
            t=inv.reshape(-1,3)
        else:
            t=np.vstack(groups)
            counts=dict(total=len(t))
            if node=='Mage':
                if i==0 and key=='A':
                    tag=parts[np.argsort(data['head'],kind='stable')]
                    assert np.array_equal(t,tri[np.argsort(data['head'],kind='stable')])
                else:
                    trial_data=np.load(w/f'trial{i or 9000}.npz')
                    assert np.array_equal(t,trial_data['tri'])
                    tag=trial_data['tags']
                counts.update(head=len(groups[1]),hands=int(np.isin(tag,['Hand','Nail']).sum()),
                              belt_pouches=int(np.isin(tag,['Rope','Pouch']).sum()),
                              neck_ring=len(np.intersect1d(*groups)))
                counts['rest']=len(t)-counts['head']-counts['hands']
                for label in ('Rope','Pouch','Cuff','Beard'):assert np.any(tag==label)
                if i==0:
                    assert counts['hands']==1716
                    assert np.array_equal(t[np.isin(tag,['Hand','Nail'])],tri[np.isin(parts,['Hand','Nail'])])
            row['levels'].append(counts)
        # Exact closed edges after welding by position AND skin. The neck thus stays closed in any pose.
        edge=np.stack([t,np.roll(t,1,1)],axis=-1).reshape(-1,2)
        assert np.array_equal(np.unique(edge,axis=0),np.unique(edge[:,::-1],axis=0)) and len(np.unique(edge,axis=0))==len(edge)
    print(key,row['levels'],flush=True)
(P/'review/s7/parity.json').write_text(json.dumps(report,indent=2))
