"""Identify the inputs to the geometry and motion checks across a texture-only pass."""
import hashlib
from export import P,Glb
g=Glb(P/'ready/mm6_natf.glb')
h=hashlib.sha256()
for i in range(len(g.d['accessors'])):
    h.update(g.acc(i).tobytes())
for tag in ['meshes','skins','nodes','animations','materials','accessors']:
    h.update(repr(g.d[tag]).encode())
print('Geometry, rig, UV, animation and material bindings',h.hexdigest())
for img in g.d['images']:
    v=g.d['bufferViews'][img['bufferView']]
    a=v.get('byteOffset',0)
    print(img['name'],hashlib.sha256(g.B[a:a+v['byteLength']]).hexdigest())
