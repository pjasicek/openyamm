"""Give an untextured upload GLB a material with a square grey base-colour image so texture_quality.py can gate its
UV layout before the paint. Usage: python gate_glb.py <upload.glb> <out.glb>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import Glb, png

g = Glb(sys.argv[1])
d = g.doc
d.setdefault('images', []).append({'name': 'gate', 'mimeType': 'image/png', 'bufferView': 0})
g.set_image(len(d['images']) - 1, png(np.full((64, 64, 3), 128, np.uint8)), 'gate')
d.setdefault('samplers', []).append({})
d.setdefault('textures', []).append({'source': len(d['images']) - 1, 'sampler': len(d['samplers']) - 1})
d.setdefault('materials', []).append({'name': 'gate', 'pbrMetallicRoughness': {
    'baseColorTexture': {'index': len(d['textures']) - 1}}})
for m in d['meshes']:
    for p in m['primitives']:
        p['material'] = len(d['materials']) - 1
g.save(sys.argv[2])
print('wrote', sys.argv[2])
