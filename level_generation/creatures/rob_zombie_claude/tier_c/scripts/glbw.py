"""Minimal static GLB writer (numpy): meshes of primitives with POSITION, NORMAL, TEXCOORD_0, indices and an optional
PNG base colour per primitive. Used for Meshy uploads and texture_quality gates. Positions in glTF (Y up) metres.
write(path, [dict(name=, pos=(n,3), nrm=(n,3), uv=(n,2) glTF v down, tri=(t,3), image=PIL.Image or None), ...])
corners_to_vertices(cpos, cnrm, cuv): per-corner arrays (T,3,k) -> deduplicated vertices + tri."""
import io
import json
import struct

import numpy as np


def corners_to_vertices(cpos, cnrm, cuv, extra=()):
    T = len(cpos)
    flat = [cpos.reshape(-1, 3), cnrm.reshape(-1, 3), cuv.reshape(-1, 2)] + [e.reshape(T * 3, -1) for e in extra]
    key = np.concatenate([np.round(cpos.reshape(-1, 3) / 1e-6), np.round(cuv.reshape(-1, 2) / 1e-7),
                          np.round(cnrm.reshape(-1, 3) / 1e-4)], 1).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    out = [f[first] for f in flat]
    return out, inv.reshape(T, 3)


def write(path, prims, sampler_nearest=False):
    doc = {'asset': {'version': '2.0', 'generator': 'rob_zombie tier_c glbw.py'}, 'scene': 0,
           'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [],
           'buffers': [{'byteLength': 0}], 'materials': [], 'textures': [], 'images': [],
           'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]}
    blob = bytearray()

    def view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
        if target:
            v['target'] = target
        doc['bufferViews'].append(v)
        return len(doc['bufferViews']) - 1

    def acc(arr, kind, comp=5126, target=34962, minmax=False):
        arr = np.ascontiguousarray(arr)
        a = {'bufferView': view(arr.tobytes(), target), 'componentType': comp, 'count': len(arr), 'type': kind}
        if minmax:
            a['min'] = arr.min(0).tolist()
            a['max'] = arr.max(0).tolist()
        doc['accessors'].append(a)
        return len(doc['accessors']) - 1

    for p in prims:
        attrs = {'POSITION': acc(p['pos'].astype(np.float32), 'VEC3', minmax=True)}
        if p.get('nrm') is not None:
            n = p['nrm'] / np.maximum(np.linalg.norm(p['nrm'], axis=1, keepdims=True), 1e-12)
            attrs['NORMAL'] = acc(n.astype(np.float32), 'VEC3')
        if p.get('uv') is not None:
            attrs['TEXCOORD_0'] = acc(p['uv'].astype(np.float32), 'VEC2')
        idx = p['tri'].astype(np.uint32).ravel()
        prim = {'attributes': attrs, 'indices': acc(idx, 'SCALAR', 5125, 34963)}
        if p.get('image') is not None:
            b = io.BytesIO()
            p['image'].save(b, 'PNG')
            doc['images'].append({'bufferView': view(b.getvalue()), 'mimeType': 'image/png', 'name': p['name']})
            doc['textures'].append({'source': len(doc['images']) - 1, 'sampler': 0})
            doc['materials'].append({'name': p['name'], 'pbrMetallicRoughness': {
                'baseColorTexture': {'index': len(doc['textures']) - 1}, 'metallicFactor': 0, 'roughnessFactor': 1}})
            prim['material'] = len(doc['materials']) - 1
        doc['meshes'].append({'name': p['name'], 'primitives': [prim]})
        doc['nodes'].append({'name': p['name'], 'mesh': len(doc['meshes']) - 1})
        doc['scenes'][0]['nodes'].append(len(doc['nodes']) - 1)
    for k in ('materials', 'textures', 'images'):
        if not doc[k]:
            del doc[k]
    if 'textures' not in doc:
        del doc['samplers']
    while len(blob) % 4:
        blob.append(0)
    doc['buffers'][0]['byteLength'] = len(blob)
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
    open(path, 'wb').write(out)


def write_lods(path, prims, material, extras_lods=(1, 2, 3), mr_image=None, mat_extras=None):
    """Attachment GLB as the installed forearm props: one node with the first mesh (extras.openyamm_lods), the other
    meshes LODs not in the scene, one shared double-sided material (base colour from prims[0]['image'], optional
    metallic-roughness image)."""
    write(path, prims)
    import sys as _s
    _s.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
    from glb_pose import Glb
    g = Glb(path)
    j = g.json
    j['nodes'] = [j['nodes'][0]]
    j['scenes'][0]['nodes'] = [0]
    j['meshes'][0]['extras'] = {'openyamm_lods': list(extras_lods)}
    mat = {'name': material, 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0},
                                                                            'metallicFactor': 0}}
    if mat_extras:
        mat['extras'] = mat_extras
    keep_img = [0]
    if mr_image is not None:
        b = io.BytesIO()
        mr_image.save(b, 'PNG')
        data = bytes(b.getvalue())
        while len(g.bin) % 4:
            g.bin.append(0)
        off = len(g.bin)
        g.bin.extend(data)
        j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data)})
        j['images'].append({'bufferView': len(j['bufferViews']) - 1, 'mimeType': 'image/png', 'name': 'mr'})
        keep_img.append(len(j['images']) - 1)
        mat['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': 1}
    j['images'] = [j['images'][i] for i in keep_img]
    j['textures'] = [{'source': i, 'sampler': 0} for i in range(len(keep_img))]
    j['materials'] = [mat]
    for m in j['meshes']:
        m['primitives'][0]['material'] = 0
    j['buffers'][0]['byteLength'] = len(g.bin)
    g.write(path)
