"""Place the Meshy crown on the Hellwyrm head in model space (glTF, bind pose): scale S, tilt back TILT degrees about
X, yaw YAW degrees about Y, centre at C. Writes work/crown_placed.glb (positions only, static) for crown_uv.py.
Usage: place_crown.py S TILT YAW cx,cy,cz"""
import sys, json, struct
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbanim as g
P = Path(__file__).resolve().parents[1]
S, TILT, YAW = (float(a) for a in sys.argv[1:4]); C = np.array([float(c) for c in sys.argv[4].split(',')])
j, b = g.read(P / 'meshy/crown_st_v1/model_urls_glb.glb')
pr = j['meshes'][0]['primitives'][0]
p = g.acc(j, b, pr['attributes']['POSITION']).astype(np.float64)
ind = g.acc(j, b, pr['indices'])[:, 0].astype(np.uint32)
p -= np.array([(p[:, 0].min() + p[:, 0].max()) / 2, p[:, 1].min(), (p[:, 2].min() + p[:, 2].max()) / 2])
a, y = np.radians(TILT), np.radians(YAW)
Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
q = (p @ Ry.T @ Rx.T) * S + C
nj = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Crown', 'mesh': 0}],
      'meshes': [{'name': 'Crown', 'primitives': [{'attributes': {}, 'indices': None}]}], 'buffers': [{'byteLength': 0}],
      'bufferViews': [], 'accessors': []}
nb = bytearray()
pa = g.add_acc(nj, nb, q.astype(np.float32), 'VEC3', True)
nb += b'\0' * (-len(nb) % 4)
nj['bufferViews'].append({'buffer': 0, 'byteOffset': len(nb), 'byteLength': ind.nbytes}); nb += ind.tobytes()
nj['accessors'].append({'bufferView': len(nj['bufferViews']) - 1, 'componentType': 5125, 'count': len(ind), 'type': 'SCALAR'})
nj['meshes'][0]['primitives'][0] = {'attributes': {'POSITION': pa}, 'indices': len(nj['accessors']) - 1}
g.write(P / 'work/crown_placed.glb', nj, nb)
(P / 'work/crown_place.json').write_text(json.dumps({'S': S, 'TILT': TILT, 'YAW': YAW, 'C': C.tolist()}))
print('crown', len(ind) // 3, 'tris; bbox', q.min(0).round(2), q.max(0).round(2))
