"""Tier C LOD0 into a copy of the rigged base (rig_c.py output): the base's nodes, skin and clips stay; the LOD0 mesh
becomes three primitives (Body: body, new forearm, bridge, shirt shell and lip on the body's 2K set; Head: the head,
eyes and teeth on the 1K head set; Parts: helmet, goggles, strap and boot on the parts' 2K set), every vertex with its
four strongest joints; the base's lower LODs and shadow meshes are dropped (the LOD pass makes new ones). Materials
Zombie_C_Body / _Head / _Parts (specular from the metal-roughness R channel), one KHR_materials_variants skin
rob_zombie_c. Every map gets the nearest-texel gutter fill last (claude_shared/gutter_fill.py, own primitive's UVs)
into textures/final/.
Usage: splice_c.py <rig glb> <body npz> <parts npz> <parts uv npz> <out glb>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
C = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(C.parents[1] / 'claude_shared'))
from glb import Glb, png  # noqa: E402
from gutter_fill import coverage, pad  # noqa: E402

RIG, BODY, PARTS, PUV, OUT = sys.argv[1:6]
T = C / 'textures'
FINAL = T / 'final'
FINAL.mkdir(exist_ok=True)
MAPS = {'Body': (T / 'body_c_raw_graded.png', T / 'body_c_metal_rough_1k.png', T / 'body_c_normal_1k.png'),
        'Head': (T / 'head_c_basecolor.png', T / 'head_c_metal_rough.png', T / 'head_c_normal.png'),
        'Parts': (T / 'parts_c_raw_graded.png', T / 'parts_c_metal_rough.png', T / 'parts_c_normal.png')}
G = Glb(RIG)
gd = G.doc
names = [n.get('name') for n in gd['nodes']]
skin = gd['skins'][0]
jnames = [names[j] for j in skin['joints']]
b = np.load(BODY)
p = np.load(PARTS)
puv = np.load(PUV)['uv']
assert [str(x) for x in b['joint_names']] == jnames[:len(b['joint_names'])]
assert [str(x) for x in p['joint_names']] == jnames[:len(p['joint_names'])]


def vertex_normals(vpos, tri):
    fn = np.cross(vpos[tri[:, 1]] - vpos[tri[:, 0]], vpos[tri[:, 2]] - vpos[tri[:, 0]])
    vn = np.zeros_like(vpos)
    for k in range(3):
        np.add.at(vn, tri[:, k], fn)
    return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)


def top4(w):
    nj = len(jnames)
    w = np.concatenate([w, np.zeros((len(w), nj - w.shape[1]))], 1)
    idx = np.argsort(-w, 1)[:, :4]
    ww = np.take_along_axis(w, idx, 1)
    ww[ww < 1e-4] = 0
    ww /= ww.sum(1, keepdims=True)
    idx[ww == 0] = 0
    return idx.astype(np.uint16), ww.astype(np.float32)


def build(vpos, w, tri, cuv, vn=None):
    """corner mesh -> glTF vertex arrays (a vertex per (position index, uv))."""
    vn = vertex_normals(vpos, tri) if vn is None else vn
    key = np.concatenate([tri.reshape(-1, 1).astype(np.float64), np.round(cuv.reshape(-1, 2) * 1e6)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    vid = tri.reshape(-1)[first]
    j, ww = top4(w[vid])
    return dict(pos=vpos[vid].astype(np.float32), nrm=vn[vid].astype(np.float32),
                uv=cuv.reshape(-1, 2)[first].astype(np.float32), j=j, w=ww, idx=inv.ravel().astype(np.uint32),
                cuv=cuv)


bvpos, btri, bpart, buv, bw = b['vpos'], b['tri'], b['part'], b['uv'], b['w']
bvn = vertex_normals(bvpos, btri)
head = bpart == 1
huv = buv[head].copy()
huv[..., 0] = (huv[..., 0] * 2080 - 1056) / 1024
prims = {'Body': build(bvpos, bw, btri[~head], buv[~head], bvn),
         'Head': build(bvpos, bw, btri[head], huv, bvn),
         'Parts': build(p['vpos'], p['w'], p['tri'], puv)}
assert 0 <= huv[..., 0].min() and huv[..., 0].max() <= 1, (huv[..., 0].min(), huv[..., 0].max())


def new_accessor(arr, comp, typ, target):
    gd['bufferViews'].append({'buffer': 0, 'byteLength': 0, 'target': target})
    gd['accessors'].append({'bufferView': len(gd['bufferViews']) - 1, 'componentType': comp, 'type': typ,
                            'count': 0})
    if comp == 5126 and typ == 'VEC3':
        gd['accessors'][-1]['min'] = [0, 0, 0]
        gd['accessors'][-1]['max'] = [0, 0, 0]
    G.set_accessor(len(gd['accessors']) - 1, arr)
    return len(gd['accessors']) - 1


gnode = next(n for n in gd['nodes'] if 'mesh' in n and 'skin' in n)
mesh = {'name': gd['meshes'][gnode['mesh']]['name'], 'primitives': []}
gd['images'], gd['textures'], gd['materials'] = [], [], []
gd['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
rep = {'primitives': {}}
for mi, (name, d) in enumerate(prims.items()):
    t0 = len(gd['textures'])
    for k, path in enumerate(MAPS[name]):
        img = np.asarray(Image.open(path).convert('RGB'))
        cov = coverage(d['cuv'], img.shape[0], img.shape[1])
        filled = pad(img, cov)
        out = FINAL / f'{name.lower()}_{["basecolor", "metal_rough", "normal"][k]}.png'
        Image.fromarray(filled).save(out)
        gd['images'].append({'name': f'zombie_c_{name.lower()}_{["basecolor", "metal_rough", "normal"][k]}'})
        G.set_image(len(gd['images']) - 1, png(filled))
        gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    gd['materials'].append({'name': f'Zombie_C_{name}', 'doubleSided': True, 'pbrMetallicRoughness': {
        'baseColorTexture': {'index': t0}, 'metallicRoughnessTexture': {'index': t0 + 1}, 'metallicFactor': 0},
        'normalTexture': {'index': t0 + 2}, 'extras': {'openyamm_specular': 1, 'openyamm_specular_mask': True}})
    attrs = {'POSITION': new_accessor(d['pos'], 5126, 'VEC3', 34962),
             'NORMAL': new_accessor(d['nrm'], 5126, 'VEC3', 34962),
             'TEXCOORD_0': new_accessor(d['uv'], 5126, 'VEC2', 34962),
             'JOINTS_0': new_accessor(d['j'], 5123, 'VEC4', 34962),
             'WEIGHTS_0': new_accessor(d['w'], 5126, 'VEC4', 34962)}
    idx = d['idx'].reshape(-1, 1)
    comp = 5123 if idx.max() < 65535 else 5125
    prim = {'attributes': attrs, 'indices': new_accessor(idx.astype(np.uint16 if comp == 5123 else np.uint32), comp,
                                                         'SCALAR', 34963), 'material': mi,
            'extensions': {'KHR_materials_variants': {'mappings': [{'material': mi, 'variants': [0]}]}}}
    mesh['primitives'].append(prim)
    rep['primitives'][name] = {'tris': int(len(d['idx']) // 3), 'verts': int(len(d['pos']))}
gd['meshes'] = [mesh]
gnode['mesh'] = 0
gd['extensions'] = {'KHR_materials_variants': {'variants': [{'name': 'rob_zombie_c'}]}}
gd['extensionsUsed'] = sorted(set(gd.get('extensionsUsed', [])) | {'KHR_materials_variants'})
# drop accessors nothing uses
used = set()
for m in gd['meshes']:
    for pr in m['primitives']:
        used |= set(pr['attributes'].values()) | {pr['indices']}
for s in gd['skins']:
    used.add(s['inverseBindMatrices'])
for a in gd.get('animations', []):
    for s in a['samplers']:
        used |= {s['input'], s['output']}
order = sorted(used)
amap = {old: new for new, old in enumerate(order)}
gd['accessors'] = [gd['accessors'][i] for i in order]
for m in gd['meshes']:
    for pr in m['primitives']:
        pr['attributes'] = {k: amap[v] for k, v in pr['attributes'].items()}
        pr['indices'] = amap[pr['indices']]
for s in gd['skins']:
    s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
for a in gd.get('animations', []):
    for s in a['samplers']:
        s['input'], s['output'] = amap[s['input']], amap[s['output']]
G.save(OUT)
rep['tris_total'] = sum(v['tris'] for v in rep['primitives'].values())
json.dump(rep, open(OUT + '.json', 'w'), indent=1)
print('SPLICED', json.dumps(rep))
