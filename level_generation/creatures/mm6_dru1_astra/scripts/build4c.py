"""Repack the two repaired regions from the archived v2, retaining the original accessors elsewhere."""
from cloth4c import *

def build():
    assert hashlib.sha256(backup.read_bytes()).hexdigest()==v2sha
    proof.mkdir(exist_ok=True)
    src=Glb(backup)
    g=Glb(backup)
    doc=g.json
    views=doc['bufferViews']
    buffers=[g.bin[i.get('byteOffset',0):i.get('byteOffset',0)+i['byteLength']] for i in views]

    def add_view():
        views.append({'buffer':0})
        buffers.append(None)
        return len(views)-1

    def accessor(index,values,append=False):
        desc=doc['accessors'][index]
        if append:
            doc['accessors'].append(dict(desc,bufferView=add_view()))
            index=len(doc['accessors'])-1
            desc=doc['accessors'][index]
        assert not desc.get('normalized') and not desc.get('byteOffset')
        data=values.astype({5123:'<u2',5126:'<f4'}[desc['componentType']])
        assert np.array_equal(data,values)
        buffers[desc['bufferView']]=data.tobytes()
        desc['count']=len(data)
        if 'min' in desc:
            desc.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        return index

    def texture(im,ref=None,name=None):
        if ref is None:
            ref=len(doc['textures'])
            doc['textures'].append(dict(source=len(doc['images'])))
            doc['images'].append(dict(name=name,mimeType='image/png',bufferView=add_view()))
        stream=io.BytesIO()
        Image.fromarray(im).save(stream,format='PNG')
        buffers[doc['images'][doc['textures'][ref]['source']]['bufferView']]=stream.getvalue()
        return dict(index=ref)

    offset=np.load(job/'offset.npy')
    record={}
    for l in range(4):
        prims=doc['meshes'][l]['primitives']
        body,head=prims
        cloth=copy.deepcopy(body)
        prims.append(cloth)
        coords,layers=atlas(src,l,record.setdefault(str(l),{}))
        maps=[texture(im,name=f'dru1_cloth_lod{l}_{key}') for im,key in
              zip(layers,['basecolor','mr','normal','mask'])]
        cloth['material']=len(doc['materials'])
        for variant in cloth['extensions']['KHR_materials_variants']['mappings']:
            mat=copy.deepcopy(doc['materials'][variant['material']])
            variant['material']=len(doc['materials'])
            mat['name']=mat['name'].replace('dru1_','dru1_cloth_')
            mat['pbrMetallicRoughness'].update(baseColorTexture=maps[0],metallicRoughnessTexture=maps[1])
            mat['normalTexture']=maps[2]
            mat['extras']['openyamm_region_mask']=maps[3]
            doc['materials'].append(mat)

        a,t,v=geometry(src,body)
        labels=classify(v[t])
        for pr,keep in [(body,labels==0),(cloth,labels>0)]:
            keys=np.dstack([t[keep],coords[keep]]).reshape(-1,3)
            unique,inv=np.unique(keys,axis=0,return_inverse=True)
            indices=unique[:,0].astype(int)
            data={k:val[indices].copy() for k,val in a.items()}
            if pr is cloth:
                delta=offset[v[indices]][:,[0,2,1]]*[1,1,-1]
                changed=(delta!=0).any(1)
                data['POSITION'][changed]+=delta[changed]
                uv=data['TEXCOORD_0']
                uv[inv.reshape(-1,3)]=coords[keep]
                assert np.array_equal(uv[inv.reshape(-1,3)],coords[keep])
                # Continue the front-facing roll over the exposed thin return.
                rim=np.isin(indices,t[labels==3])
                front=np.isin(v[indices],np.array(section['Cloak'])[:,:,[0,-1]])
                data['NORMAL'][rim&front]=[0,0,1]
            for k,val in data.items():
                pr['attributes'][k]=accessor(pr['attributes'][k],val,pr is cloth)
            pr['indices']=accessor(pr['indices'],inv.reshape(-1,1),pr is cloth)
        if l>=2:
            index,rgb=hairline(src,l)
            texture(rgb,index)
        if l==3:
            a,t,v=geometry(src,head)
            accessor(head['attributes']['NORMAL'],brow_normals(a,t,v))

    g.bin=bytearray()
    for view,buf in zip(views,buffers):
        g.bin+=b'\0'*(-len(g.bin)%4)
        view.update(byteOffset=len(g.bin),byteLength=len(buf))
        g.bin+=buf
    doc['buffers'][0]['byteLength']=len(g.bin)
    g.write(job/'candidate.glb')
    (proof/'padding.json').write_text(json.dumps(record,indent=2)+'\n')
    assert all(not bad for level in record.values() for part in level.values() for _,bad,_ in part['mips'])

if __name__=='__main__':build()
