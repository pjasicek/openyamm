"""Preserve all original bytes except the affected skin rows, including all index and animation buffers."""
from shoulder6 import *
from glb_pose import COMPONENTS
from export4b import write_glb

def export():
    weights=np.load(D/'weights.npy')
    changed=np.max(abs(weights-original),axis=1)>1.e-7
    assert np.allclose(weights.sum(1),1) and np.min(weights)>=0
    assert np.max((weights>0).sum(1))<=4
    j=np.argsort(-weights)[:,:4]
    w=np.take_along_axis(weights,j,axis=1)
    j[w==0]=0
    file=Glb(base)
    spans=[]
    counts=[]
    receipt=[]
    for level,scene in enumerate(file.json['meshes']):
        count=0
        changed_ids=[]
        for pr in scene['primitives']:
            attrs=pr['attributes']
            pos=file.accessor(attrs['POSITION'])
            distance,ids=tree.query(pos@C.T*1000)
            use=changed[ids]
            assert not np.any(use&(distance>.002))
            changed_ids.extend(ids[use])
            count+=file.accessor(pr['indices']).size//3
            for key,source in [('JOINTS_0',j),('WEIGHTS_0',w)]:
                acc=file.json['accessors'][attrs[key]]
                view=file.json['bufferViews'][acc['bufferView']]
                values=file.accessor(attrs[key]).astype(COMPONENTS[acc['componentType']])
                assert not acc.get('normalized') and not acc.get('byteOffset') and not view.get('byteStride')
                assert values.nbytes==view['byteLength'],(acc,values.shape,values.dtype,view)
                offset=view.get('byteOffset',0)
                values[use]=source[ids[use]]
                for keyname,func in [('min',np.min),('max',np.max)]:
                    if keyname in acc:acc[keyname]=func(values,axis=0).tolist()
                file.bin[offset:offset+values.nbytes]=values.tobytes()
                if use.any():spans.append((offset,offset+values.nbytes))
        counts.append(count)
        assert np.array_equal(np.unique(changed_ids),np.intersect1d(np.where(changed)[0],levels[level%4]))
        receipt.append(len(np.unique(changed_ids)))
    assert counts==[10560,4998,2020,1202]*2 and receipt[:4]==receipt[4:]
    raw=base.read_bytes()
    assert raw.endswith(g.bin)
    write_glb(candidate,file.json,file.bin)
    read=Glb(candidate)
    assert read.json==file.json
    for level,scene in enumerate(read.json['meshes']):
        for pr in scene['primitives']:
            attrs=pr['attributes']
            distance,ids=tree.query(read.accessor(attrs['POSITION'])@C.T*1000)
            a=read.accessor(attrs['JOINTS_0']).astype(int)
            b=read.accessor(attrs['WEIGHTS_0'])
            dense=np.zeros((len(a),len(names)))
            np.add.at(dense,(np.arange(len(a))[:,None],a),b)
            assert np.allclose(dense[distance<.002],weights[ids[distance<.002]],atol=2.e-6)
            for key in ['JOINTS_0','WEIGHTS_0']:
                k=attrs[key]
                fixed=~changed[ids]
                assert np.array_equal(read.accessor(k)[fixed],g.accessor(k)[fixed])
    for start,stop in spans:read.bin[start:stop]=g.bin[start:stop]
    assert read.bin==g.bin
    for a,b in zip(read.json['accessors'],g.json['accessors']):
        if a!=b:
            assert all(a[k]==b[k] for k in a if k not in ('min','max'))
            a.update(b)
    assert read.json==g.json
    row=dict(base=sha(base),sha256=sha(candidate),triangles=counts,modified_welded_vertices=receipt,
             unchanged_images=len(g.json['images']),unchanged_clips=list(model.clips),restored_base=True)
    (out/'receipt.json').write_text(json.dumps(row,indent=2))
    print(row)
if __name__=='__main__':export()
