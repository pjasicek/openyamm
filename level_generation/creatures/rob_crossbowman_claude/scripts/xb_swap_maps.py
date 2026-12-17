"""Transfer the tunic maps through the original unsplit LOD repair, keeping the final clips and hidden quiver."""
import re
import sys
import numpy as np
from glb import Glb

mode, src, dst, out = sys.argv[1:]
assert mode in ('near', 'far')
a, b = Glb(src), Glb(dst)


def maps(doc):
    for m in doc['materials']:
        if not re.fullmatch(r'M154_[ABC](_LOD[23])?', m['name']):
            continue
        if ('_LOD' in m['name']) != (mode == 'far'):
            continue
        p = m['pbrMetallicRoughness']
        yield m['name'], [doc['textures'][x['index']]['source'] for x in
                          (p['baseColorTexture'], p['metallicRoughnessTexture'], m['normalTexture'],
                           m['extras']['openyamm_region_mask'])]


def uv(g, index):
    pr = g.doc['meshes'][index]['primitives'][0]
    return g.accessor(pr['attributes']['TEXCOORD_0'])


for i in ([0] if mode == 'near' else [2, 3]):
    assert np.array_equal(uv(a, i), uv(b, i)), i
source, target = dict(maps(a.doc)), dict(maps(b.doc))
assert source.keys() == target.keys() and len(source) == (3 if mode == 'near' else 6)
for name in source:
    for old, new in zip(source[name], target[name], strict=True):
        assert a.image(old).size == b.image(new).size
        b.set_image(new, a.view_bytes(a.doc['images'][old]['bufferView']))
b.save(out)
