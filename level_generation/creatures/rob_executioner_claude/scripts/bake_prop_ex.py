#!/usr/bin/env python3
"""Review-only body GLB with the held prop baked in (gltf venv): the prop GLB's first mesh (its LOD0) added to the
body's LOD0 mesh as one more primitive, skinned 100 % to the socket node itself (made a joint of the skin here, its
inverse bind the socket's bind frame), so the socket's own keys (the scythe's fall in Death) move it as the engine
does; vertices in the skin space (the parent joint's bind frame, then the socket's local transform), with the prop's
material and images. Three.js (the review viewer, the shot tools) has no attachments; the engine attaches the
prop GLB to the socket node at run time instead (actors.yml attachments), which this file does not change.
Usage: bake_prop_ex.py <body glb> <prop glb> <socket node> <out glb>"""
import copy, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402

body, prop, sock, out = sys.argv[1:5]
doc, b = read_glb(Path(body)); b = bytearray(b)
pdoc, pb = read_glb(Path(prop))
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read(d, binary, i):
    a = d['accessors'][i]; bv = d['bufferViews'][a['bufferView']]
    n = NC[a['type']]; off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    arr = np.frombuffer(bytes(binary), CT[a['componentType']], a['count'] * n, off)
    return arr.reshape(a['count'], n) if n > 1 else arr


def add(arr, typ, ctype, target=None, minmax=False):
    arr = np.ascontiguousarray(arr)
    b.extend(b'\0' * (-len(b) % 4)); off = len(b); data = arr.tobytes(); b.extend(data)
    bv = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: bv['target'] = target
    doc['bufferViews'].append(bv)
    a = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': ctype, 'count': int(len(arr)), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    doc['accessors'].append(a); return len(doc['accessors']) - 1


def trs(nd):
    M = np.eye(4)
    if 'matrix' in nd: return np.array(nd['matrix'], float).reshape(4, 4).T
    x, y, z, w = nd.get('rotation', [0, 0, 0, 1])
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M[:3, :3] = R * np.array(nd.get('scale', [1, 1, 1]))[None, :]; M[:3, 3] = nd.get('translation', [0, 0, 0])
    return M


names = [n.get('name') for n in doc['nodes']]
si = names.index(sock)
parent = next(i for i, n in enumerate(doc['nodes']) if si in n.get('children', []))
skin = doc['skins'][0]; slot = skin['joints'].index(parent)
ibm = read(doc, b, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[slot].astype(float)
M = np.linalg.inv(ibm) @ trs(doc['nodes'][si])
# the socket as a joint: one more inverse bind matrix (column-major), the slot the prop's vertices use
all_ibm = read(doc, b, skin['inverseBindMatrices']).astype(np.float32).reshape(-1, 16)
skin['joints'].append(si); slot = len(skin['joints']) - 1
skin['inverseBindMatrices'] = add(np.r_[all_ibm, np.linalg.inv(M).T.reshape(1, 16).astype(np.float32)], 'MAT4', 5126)
pm = pdoc['meshes'][pdoc['nodes'][0]['mesh']]['primitives'][0]
P = read(pdoc, pb, pm['attributes']['POSITION']).astype(float); N = read(pdoc, pb, pm['attributes']['NORMAL']).astype(float)
UV = read(pdoc, pb, pm['attributes']['TEXCOORD_0']).astype(np.float32); I = read(pdoc, pb, pm['indices']).astype(np.uint32)
P2 = (P @ M[:3, :3].T + M[:3, 3]).astype(np.float32)
Nm = np.linalg.inv(M[:3, :3]).T; N2 = N @ Nm.T; N2 = (N2 / np.linalg.norm(N2, axis=1, keepdims=True)).astype(np.float32)
# material and images of the prop
img_base = len(doc.get('images', [])); tex_base = len(doc.get('textures', []))
for im in pdoc['images']:
    bv = pdoc['bufferViews'][im['bufferView']]; data = bytes(pb[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']])
    b.extend(b'\0' * (-len(b) % 4)); off = len(b); b.extend(data)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data)})
    doc.setdefault('images', []).append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': im.get('mimeType', 'image/png')})
samp = len(doc.setdefault('samplers', [])); doc['samplers'].append(pdoc['samplers'][0])
for t in pdoc['textures']:
    doc.setdefault('textures', []).append({'source': t['source'] + img_base, 'sampler': samp})
mat = copy.deepcopy(pdoc['materials'][pm.get('material', 0)])
pbr = mat['pbrMetallicRoughness']
for k in ('baseColorTexture', 'metallicRoughnessTexture'):
    if k in pbr: pbr[k]['index'] += tex_base
doc['materials'].append(mat)
prim = {'attributes': {'POSITION': add(P2, 'VEC3', 5126, 34962, True), 'NORMAL': add(N2, 'VEC3', 5126, 34962),
                       'TEXCOORD_0': add(UV, 'VEC2', 5126, 34962),
                       'JOINTS_0': add(np.tile(np.array([slot, 0, 0, 0], np.uint16), (len(P2), 1)), 'VEC4', 5123, 34962),
                       'WEIGHTS_0': add(np.tile(np.array([1, 0, 0, 0], np.float32), (len(P2), 1)), 'VEC4', 5126, 34962)},
        'indices': add(I, 'SCALAR', 5125, 34963), 'material': len(doc['materials']) - 1}
mesh_node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n and 'openyamm_lods' in doc['meshes'][n['mesh']].get('extras', {}))
doc['meshes'][mesh_node['mesh']]['primitives'].append(prim)
write_glb(Path(out), doc, bytes(b))
print('BAKED', sock, 'on', names[parent], 'vertices', len(P2), '->', out)
