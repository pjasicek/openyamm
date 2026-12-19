"""Replace only the six requested performances in the approved Stage 6 binary."""
import numpy as np
from capture import clips,work as w,Glb
src=Glb(w/'paint.glb')
def apply(path,dest):
    g=Glb(path)
    assert [n.get('name') for n in src.json['nodes']]==[n.get('name') for n in g.json['nodes']]
    changed=set()
    roles=set()
    for a,b in zip(src.json['animations'],g.json['animations'],strict=True):
        assert a['channels']==b['channels'] and a['name']==b['name']
        for left,right in zip(a['samplers'],b['samplers'],strict=True):
            assert np.array_equal(src.accessor(left['input']),g.accessor(right['input']))
            i=right['output']
            values=src.accessor(left['output'])
            if np.array_equal(values,g.accessor(i)):continue
            assert a['name'] in clips,a['name']
            roles.add(a['name'])
            acc=g.json['accessors'][i]
            view=g.json['bufferViews'][acc['bufferView']]
            assert acc['componentType']==5126 and not acc.get('byteOffset') and view['byteLength']==values.nbytes
            start=view.get('byteOffset',0)
            g.bin[start:start+values.nbytes]=values.tobytes()
            for key,fn in [('min',np.min),('max',np.max)]:
                if key in acc:acc[key]=fn(values,axis=0).tolist()
            changed.add(i)
    assert roles==set(clips),roles
    g.write(dest)
    g=Glb(dest)
    old=Glb(path)
    for i,accessor in enumerate(g.json['accessors']):
        if i not in changed: assert g.accessor(i).tobytes()==old.accessor(i).tobytes()
    for k in ('meshes','skins','materials','nodes','textures','images','animations','bufferViews'):
        assert old.json[k]==g.json[k]
    for img in old.json['images']:
        v=g.json['bufferViews'][img['bufferView']]
        n=v.get('byteOffset',0)
        assert old.bin[n:n+v['byteLength']]==g.bin[n:n+v['byteLength']]
    print(path, len(changed),'updated animation channels')
apply(w/'s6/variants.glb',w/'s7/variants.glb')
apply(w/'s6/export/mm6_figc_astra.glb',w/'s7/final.glb')
