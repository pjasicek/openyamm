"""Print a GLB's materials (texture slots, factors, extras with ramps shortened), variants and the textures' images.
Usage: mat_dump.py <glb>"""
import json
import sys

from glb import Glb

g = Glb(sys.argv[1])
d = g.doc


def short(x):
    s = json.dumps(x)
    return s if len(s) < 400 else s[:400] + '...'


for i, m in enumerate(d['materials']):
    print(i, m.get('name'))
    for k, v in m.items():
        if k != 'name':
            print('   ', k, short(v))
for i, t in enumerate(d.get('textures', [])):
    print('texture', i, t, d['images'][t['source']].get('name'))
print('extensions', short(d.get('extensions')))
