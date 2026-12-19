"""Isolate just the two forward-facing strips on a constant patch of the v3 cloth material."""
from pixels4c import *
import hashlib
v3=target.with_name(P.name+'_v3.glb')
work=w/'s4d'
review=out/'s4d'
candidate=work/'candidate.glb'
desktop=work/'new/cooked/worlds/mm6/models/mm6_dru1.glb'
versions={'v2':cooked('old'),'v3':cooked('new'),'4d':desktop}
grid=np.array(section['Cloak'])
rolls={'left':grid[0,6:,:2],'right':grid[0,6:,[-1,-2]].T}
patch=[(144,144),(156,76)]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def changes(g):
    buffers={}
    for l in (0,1):
        pr=g.json['meshes'][l]['primitives'][2]
        mat=g.json['materials'][pr['material']]
        ref=mat['pbrMetallicRoughness']['baseColorTexture']['index']
        rgb=np.array(img(g,ref))
        x,y=patch[l]
        # Reuse an unoccupied constant area of the atlas. All texture bytes stay intact.
        for slot in [mat['pbrMetallicRoughness']['baseColorTexture'],mat['normalTexture']]:
            im=np.array(img(g,slot['index']))
            k=len(rgb)//len(im)
            tile=im[(y-4)//k:(y+4)//k,(x-8)//k:(x+8)//k]
            assert not np.ptp(tile,axis=(0,1)).any()
        assert np.array_equal(rgb[y,x],[18,115,33])
        a,t,v=geometry(g,pr)
        sel=np.zeros(len(t),bool)
        uv=np.zeros((len(V),2))
        for side,strip in enumerate(rolls.values()):
            rows,cols=np.indices(strip.shape)
            uv[strip,0]=x-7+side*8+cols*6
            uv[strip,1]=y-3+rows*2
            faces=np.isin(v[t],strip).all(1)
            assert faces.sum()==6
            sel|=faces
        # Split only the UV boundary. All other triangles retain their v3 indices.
        split=np.intersect1d(t[sel],t[~sel])
        remap=np.arange(len(v))
        remap[split]=np.arange(len(split))+len(v)
        t[sel]=remap[t[sel]]
        v=np.r_[v,v[split]]
        a={k:np.concatenate([data,data[split]]) for k,data in a.items()}
        a['TEXCOORD_0'][t[sel]]=uv[v[t[sel]]]/rgb.shape[1::-1]
        # Continue the middle of the v2 roll to both ends without flattening its cross section.
        for strip in rolls.values():
            for column in strip.T:
                i=np.intersect1d(t[sel],np.flatnonzero(np.isin(v,column)))
                assert len(i)==len(column)
                middle=i[np.isin(v[i],column[1:-1])]
                a['NORMAL'][i]=unit(a['NORMAL'][middle].mean(0))
        for key,index in [*pr['attributes'].items(),('indices',pr['indices'])]:
            desc=g.json['accessors'][index]
            data=t.reshape(-1,1) if key=='indices' else a[key]
            data=data.astype({5123:'<u2',5126:'<f4'}[desc['componentType']])
            desc['count']=len(data)
            if 'min' in desc:desc.update(min=data.min(0).tolist(),max=data.max(0).tolist())
            buffers[desc['bufferView']]=data.tobytes()
    return buffers

def build():
    assert digest(v3)=='bad9b80495d3c74b7ce3fb20be86305ad9577c65edeb100763ff31b9c4b87655'
    g=Glb(v3)
    updates=changes(g)
    rebuilt=bytearray()
    for i,desc in enumerate(g.json['bufferViews']):
        pos=desc.get('byteOffset',0)
        data=updates[i] if i in updates else g.bin[pos:pos+desc['byteLength']]
        rebuilt+=b'\0'*(-len(rebuilt)%4)
        desc.update(byteOffset=len(rebuilt),byteLength=len(data))
        rebuilt+=data
    g.bin=rebuilt
    g.json['buffers'][0]['byteLength']=len(rebuilt)
    g.write(candidate)

if __name__=='__main__':build()
