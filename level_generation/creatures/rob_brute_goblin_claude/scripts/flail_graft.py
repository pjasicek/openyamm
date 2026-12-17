"""Graft the flail's chain and ball (build_flail.py's chain GLB) into the goblin body GLB as skinned geometry on four
new joints under Sword, so the chain can swing: Flail_1 (the link on the handle's cap), Flail_2, Flail_3 (the next
links) and Flail_Ball (the ball). Rest: the chain straight along Sword +Y above the cap, as the masters draw it; the
keys come from flail_keys.py. The handle stays the rigid attachment on Sword (rob_brute_goblin_flail.glb).

Geometry per mesh of the body: LOD0 and LOD1 the three links and the full ball; LOD2 and LOD3 a 20-triangle ball
(the far LODs' triangle ratio stays under the gate's 0.25 / 0.1 of LOD0, as the base's); shadow meshes 0 and 1 the
low ball, 2 and 3 the 20-triangle ball. One new material Flail_Chain (work/prop/flail_chain_tex.png, not
metallic, roughness 0.5) shared by every tier (no variant mapping). Run after the body's paint, LOD repair and
fix_variant_maps (the last step before flail_keys.py and the viewer).

Usage: flail_graft.py <body glb> <chain glb> <chain png> <out glb>"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

BODY, CHAIN, TEX, OUT = sys.argv[1:5]
GRIP = 0.15
# the whole chain (pivots and link geometry) raised along Sword +Y off the cap (m): the first link's ring sat 3 mm
# into the handle's cap, which the shared gates count as the flail in the body (prop_body_penetration_mm)
LIFT = float(os.environ.get('CHAIN_LIFT', '0.015'))   # 1.5 cm: Link1 clears the cap to 90 deg (work/grip/link_cone.py)
# pivots along Sword +Y (m): the cap's top, then where each link hooks the next, then the ball's ring
PIVOTS = {k: v + LIFT for k, v in
          {'Flail_1': 0.472 - GRIP, 'Flail_2': 0.508 - GRIP, 'Flail_3': 0.543 - GRIP, 'Flail_Ball': 0.578 - GRIP}.items()}
OWNER = {'Link1': 'Flail_1', 'Link2': 'Flail_2', 'Link3': 'Flail_3', 'Ball': 'Flail_Ball', 'Ball_LOD': 'Flail_Ball',
         'Ball_ICO': 'Flail_Ball'}
PARTS = {0: ['Link1', 'Link2', 'Link3', 'Ball'], 1: ['Link1', 'Link2', 'Link3', 'Ball'], 2: ['Ball_ICO'], 3: ['Ball_ICO']}
SHADOW_PARTS = {0: ['Ball_LOD'], 1: ['Ball_LOD'], 2: ['Ball_ICO'], 3: ['Ball_ICO']}


def new_accessor(g, array, kind, component, target=None):
    view = {'buffer': 0, 'byteLength': 0}
    if target:
        view['target'] = target
    g.doc['bufferViews'].append(view)
    acc = {'bufferView': len(g.doc['bufferViews']) - 1, 'componentType': component, 'count': 0, 'type': kind}
    if kind != 'MAT4':
        acc['min'], acc['max'] = [0], [0]
    g.doc['accessors'].append(acc)
    index = len(g.doc['accessors']) - 1
    g.set_accessor(index, array)
    return index


# ---- chain parts (Blender export, Y up, in the hand's frame) ----------------------------------------------------
c = Glb(CHAIN)
parts = {}
for node in c.doc['nodes']:
    if 'mesh' not in node:
        continue
    assert not any(k in node for k in ('rotation', 'scale')), node
    t = np.array(node.get('translation', [0, 0, 0]))
    pr = c.doc['meshes'][node['mesh']]['primitives'][0]
    parts[node['name']] = {'pos': c.accessor(pr['attributes']['POSITION']) + t,
                           'nor': c.accessor(pr['attributes']['NORMAL']),
                           'uv': c.accessor(pr['attributes']['TEXCOORD_0']),
                           'idx': c.accessor(pr['indices']).reshape(-1)}
# a 20-triangle ball for the far LODs: an icosahedron round the low ball's centre at its mean radius, each corner
# with the UV of the low ball's vertex nearest in direction
bl = parts['Ball_LOD']
bc = bl['pos'].mean(0)
br = float(np.linalg.norm(bl['pos'] - bc, axis=1).mean())
ph = (1 + 5 ** 0.5) / 2
ico = np.array([[-1, ph, 0], [1, ph, 0], [-1, -ph, 0], [1, -ph, 0], [0, -1, ph], [0, 1, ph], [0, -1, -ph], [0, 1, -ph],
                [ph, 0, -1], [ph, 0, 1], [-ph, 0, -1], [-ph, 0, 1]], float)
ico /= np.linalg.norm(ico, axis=1, keepdims=True)
faces = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2],
                  [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11],
                  [6, 2, 10], [8, 6, 7], [9, 8, 1]])
dirs = (bl['pos'] - bc) / np.maximum(np.linalg.norm(bl['pos'] - bc, axis=1, keepdims=True), 1e-9)
parts['Ball_ICO'] = {'pos': bc + ico * br, 'nor': ico, 'uv': bl['uv'][np.argmax(ico @ dirs.T, axis=1)],
                     'idx': faces.reshape(-1)}
print('CHAIN parts', {k: len(v['idx']) // 3 for k, v in parts.items()})

# ---- body: joints ---------------------------------------------------------------------------------------------
g = Glb(BODY)
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
assert 'Flail_1' not in names, 'already grafted'
sword = names.index('Sword')
skin = doc['skins'][0]
joints = skin['joints']
ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind_sword = np.linalg.inv(ibm[joints.index(sword)])
new_ibm, jidx, parent, prev_pivot = [], {}, sword, 0.0
for name, pivot in PIVOTS.items():
    doc['nodes'].append({'name': name, 'translation': [0.0, pivot - prev_pivot, 0.0]})
    ni = len(doc['nodes']) - 1
    doc['nodes'][parent].setdefault('children', []).append(ni)
    bind = bind_sword @ np.array([[1, 0, 0, 0], [0, 1, 0, pivot], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    joints.append(ni)
    jidx[name] = len(joints) - 1
    new_ibm.append(np.linalg.inv(bind))
    parent, prev_pivot = ni, pivot
all_ibm = np.concatenate([ibm, np.array(new_ibm)]).transpose(0, 2, 1).reshape(-1, 16)
skin['inverseBindMatrices'] = new_accessor(g, all_ibm.astype(np.float32), 'MAT4', 5126)
assert len(joints) < 65536

# ---- material ---------------------------------------------------------------------------------------------------
doc.setdefault('images', []).append({'name': 'flail_chain', 'mimeType': 'image/png', 'bufferView': 0})
g.set_image(len(doc['images']) - 1, Path(TEX).read_bytes(), 'flail_chain')
sampler = doc.get('samplers', [{}])[0] if doc.get('samplers') else None
doc.setdefault('textures', []).append({'source': len(doc['images']) - 1, **({'sampler': 0} if sampler is not None else {})})
doc['materials'].append({'name': 'Flail_Chain', 'pbrMetallicRoughness': {
    'baseColorTexture': {'index': len(doc['textures']) - 1}, 'metallicFactor': 0.0, 'roughnessFactor': 0.5}})
mat = len(doc['materials']) - 1

# ---- primitives -------------------------------------------------------------------------------------------------
R = bind_sword[:3, :3]
T = bind_sword[:3, 3]


def primitive(part_names):
    pos, nor, uv, idx, jnt = [], [], [], [], []
    base = 0
    for pn in part_names:
        p = parts[pn]
        pos.append((p["pos"] + np.array([0.0, LIFT, 0.0])) @ R.T + T)
        n = p['nor'] @ R.T
        nor.append(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        uv.append(p['uv'])
        idx.append(p['idx'] + base)
        jnt.append(np.full(len(p['pos']), jidx[OWNER[pn]]))
        base += len(p['pos'])
    pos, nor, uv = (np.concatenate(x).astype(np.float32) for x in (pos, nor, uv))
    idx = np.concatenate(idx).astype(np.uint32 if base > 65535 else np.uint16)
    j = np.zeros((base, 4), np.uint16)
    j[:, 0] = np.concatenate(jnt)
    w = np.zeros((base, 4), np.float32)
    w[:, 0] = 1.0
    return {'attributes': {'POSITION': new_accessor(g, pos, 'VEC3', 5126, 34962),
                           'NORMAL': new_accessor(g, nor, 'VEC3', 5126, 34962),
                           'TEXCOORD_0': new_accessor(g, uv, 'VEC2', 5126, 34962),
                           'JOINTS_0': new_accessor(g, j, 'VEC4', 5123, 34962),
                           'WEIGHTS_0': new_accessor(g, w, 'VEC4', 5126, 34962)},
            'indices': new_accessor(g, idx, 'SCALAR', 5125 if idx.dtype == np.uint32 else 5123, 34963),
            'material': mat}


body_mesh = doc['meshes'][next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)]
lods = [doc['meshes'].index(body_mesh)] + body_mesh['extras']['openyamm_lods']
shadows = body_mesh['extras'].get('openyamm_shadow_lods', [])
report = {}
for level, mi in enumerate(lods):
    doc['meshes'][mi]['primitives'].append(primitive(PARTS[level]))
    report[doc['meshes'][mi]['name']] = sum(len(parts[p]['idx']) // 3 for p in PARTS[level])
for level, mi in enumerate(shadows):
    doc['meshes'][mi]['primitives'].append(primitive(SHADOW_PARTS[level]))
    report[doc['meshes'][mi]['name']] = sum(len(parts[p]['idx']) // 3 for p in SHADOW_PARTS[level])
g.save(OUT)
print('GRAFT', OUT, 'joints', {k: v for k, v in jidx.items()}, 'triangles added', report)
