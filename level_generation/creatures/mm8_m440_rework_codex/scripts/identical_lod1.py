"""Reuse a completed LOD1 bake only for identical source images and geometry on both sides of the transfer."""
from fit import Glb
import numpy as np
import sys
a,b=map(Glb,sys.argv[1:])
def payload(g,i):
    v=g.json['bufferViews'][i];o=v.get('byteOffset',0)
    return g.bin[o:o+v['byteLength']]
for x,y in zip(a.json['images'],b.json['images'],strict=True):
    assert payload(a,x['bufferView'])==payload(b,y['bufferView'])
for i in (0,1):
    x=a.json['meshes'][i]['primitives'][0];y=b.json['meshes'][i]['primitives'][0]
    for k,j in {**x['attributes'],'indices':x['indices']}.items():
        z=y['indices'] if k=='indices' else y['attributes'][k]
        assert np.array_equal(a.accessor(j),b.accessor(z)),k
print('LOD1 texture transfer inputs and source paint match the completed bake')
