"""Blender's prop export (Sword plus Sword_LOD1-3 as separate nodes) to the attachment layout the installed props use:
one node Sword with mesh Sword, whose extras.openyamm_lods name the LOD meshes; the LOD nodes are dropped.
Usage: prop_lods.py <raw glb> <out glb> [node name Sword]"""
import sys

from glb import Glb

g = Glb(sys.argv[1])
name = sys.argv[3] if len(sys.argv) > 3 else 'Sword'
doc = g.doc
mesh_of = {n['name']: n['mesh'] for n in doc['nodes'] if 'mesh' in n}
lod0 = mesh_of[name]
lods = [mesh_of[f'{name}_LOD{k}'] for k in (1, 2, 3)]
doc['meshes'][lod0]['name'] = name
doc['meshes'][lod0].setdefault('extras', {})['openyamm_lods'] = lods
for k, m in enumerate(lods, start=1):
    doc['meshes'][m]['name'] = f'{name}_LOD{k}'
node = next(n for n in doc['nodes'] if n.get('name') == name)
node.pop('translation', None)
doc['nodes'] = [node]
doc['scenes'] = [{'name': 'Scene', 'nodes': [0]}]
doc['scene'] = 0
for m in doc['materials']:
    m.setdefault('extras', {})['openyamm_specular'] = 0.5
tris = [sum(g.accessor(p['indices']).size // 3 for p in doc['meshes'][i]['primitives']) for i in [lod0] + lods]
g.save(sys.argv[2])
print('PROP', sys.argv[2], 'triangles', tris)
