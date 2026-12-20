"""Repack only the embedded PNGs. The installed GLB includes the hand corrections at each LOD."""
from study import Glb,P,sys,json,Image
from hashlib import sha256
from io import BytesIO

w=P/'work'
backup=w/'original_s4'
audit=P/'review/s5'
def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def payload(g,i):
    v=g.json['bufferViews'][i]
    start=v.get('byteOffset',0)
    return g.bin[start:start+v['byteLength']]

def path(name):
    if '_lod' in name:
        stem,_,level,kind=name.split('_')
        return w/'balanced'/f'{level}_p{int(stem=="ElfHead")}_{kind}.png'
    return P/'textures'/(name+'.png')

def repack(src,dest):
    old=Glb(src)
    g=Glb(src)
    g.bin=bytearray()
    textures={im['bufferView']:path(im['name']) for im in g.json['images']}
    views=g.json['bufferViews']
    assert not textures.keys() & {a['bufferView'] for a in g.json['accessors']}
    changed=[]
    for i,view in enumerate(views):
        data=payload(old,i)
        if i in textures:
            png=textures[i].read_bytes()
            a,b=Image.open(BytesIO(data)),Image.open(BytesIO(png))
            assert (a.size,a.mode)==(b.size,b.mode)
            b.verify()
            if data!=png:changed.append(textures[i].name)
            data=png
        g.bin.extend(bytes(-len(g.bin)%4))
        view.update(byteOffset=len(g.bin),byteLength=len(data))
        g.bin.extend(data)
    g.json['buffers'][0]['byteLength']=len(g.bin)
    tmp=dest.with_suffix('.tmp')
    g.write(tmp)
    # Read back from disk. Only offsets, PNG sizes and total container size may differ.
    new=Glb(tmp)
    for i,v in enumerate(old.json['bufferViews']):
        assert payload(new,i)==(textures[i].read_bytes() if i in textures else payload(old,i)),i
        nv=new.json['bufferViews'][i]
        nv.pop('byteOffset',None)
        v.pop('byteOffset',None)
        if i in textures:nv['byteLength']=v['byteLength']
    new.json['buffers']=old.json['buffers']
    assert new.json==old.json
    info=dict(source_sha256=digest(src),sha256=digest(tmp),identical_accessors=len(views)-len(textures),
              images=len(textures),changed=changed)
    assert info['identical_accessors']==len(new.json['accessors'])
    tmp.replace(dest)
    print(dest.name,info['identical_accessors'],'unchanged accessors',len(changed),'updated images')
    return info

if __name__=='__main__':
    assert digest(P/'textures/ramps.json')==digest(backup/'textures/ramps.json')
    assert digest(w/'reduced.glb')==digest(backup/'work/reduced.glb')
    for level in (2,3):
        data=f'work/bake/lod{level}.npz'
        assert digest(P/data)==digest(backup/data)
    if sys.argv[1]=='near':
        repack(backup/'work/lod0.glb',w/'lod0.glb')
        repack(w/'reduced.glb',w/'transfer5.glb')
    else:
        assert sys.argv[1]=='publish'
        old=backup/'mm7_m322.glb'
        gate=json.loads((backup/'review/s4/gate.json').read_text())
        assert digest(old)==gate['sha256']
        result=repack(old,P/'export/mm7_m322_astra.glb')
        assert result['identical_accessors']==361 and result['images']==24
        result.update(clips=gate['clips'],triangles=[sum(q['triangles']) for q in gate['levels']])
        (audit/'gate.json').write_text(json.dumps(result,indent=2))
