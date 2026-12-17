#!/usr/bin/env python3
"""The scythe's runtime GLB from build_lods.py's output, after its levels got their own UVs and textures
(unwrap_lods.py, transfer_textures.py, apply_bake.py: build_lods.py's subsets of the full level kept the Meshy UVs
and 204 of LOD0's 1012 faces reached off their charts, colour error up to 70 in reduction_uv_audit.py) (gltf venv):
the full 4221-triangle Meshy level is dropped (a held prop costs a few hundred triangles: the halberd 412, the
goblin's sword 642), levels 1-4 become LOD0-LOD3, each compacted to the vertices it uses, with its own material
(renamed to the runtime level: ExecutionerScythe, ExecutionerScythe_LOD1..3) and images; the full level's
material and images go. Printed per level: triangles, vertices and
the faces off the charts of the level's own UV layout (28 barycentric samples, one texel tolerance at 1K; 0 expected).
Usage: scythe_promote.py <baked lods glb> <out glb>"""
import json, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

IN, OUT = sys.argv[1:3]
data = open(IN, 'rb').read()
jl = struct.unpack_from('<I', data, 12)[0]; doc = json.loads(data[20:20 + jl]); binary = data[20 + jl + 8:]
CT = {5123: np.uint16, 5125: np.uint32, 5126: np.float32, 5121: np.uint8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(i):
    a = doc['accessors'][i]; bv = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(binary, dt, a['count'] * n, off).reshape(a['count'], n) if n > 1 else \
        np.frombuffer(binary, dt, a['count'], off)


node = doc['nodes'][0]; lod0 = doc['meshes'][node['mesh']]
levels = [node['mesh']] + lod0['extras']['openyamm_lods']
RES = 1024
BARY = np.array([(i / 6, j / 6, 1 - i / 6 - j / 6) for i in range(7) for j in range(7 - i)])
offs = np.array([(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)])


def chart_raster(P, UV, F0):
    """Chart raster of a level's own layout (charts = connected components of its index graph, welded by position and
    UV first: a glTF primitive splits vertices at every seam)."""
    key = np.c_[np.round(P * 1e5), np.round(UV * 1e6)].astype(np.int64)
    _, wid = np.unique(key, axis=0, return_inverse=True); wid = wid.ravel(); V = int(wid.max()) + 1
    W0 = wid[F0]; r = np.r_[W0[:, 0], W0[:, 1]]; c = np.r_[W0[:, 1], W0[:, 2]]
    _, wchart = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(V, V)), directed=False)
    chart = wchart[wid]
    img = Image.new('I', (RES, RES), 0); dr = ImageDraw.Draw(img)
    for f in F0:
        dr.polygon([(float(UV[k, 0] * RES), float(UV[k, 1] * RES)) for k in f], fill=int(chart[f[0]]) + 1,
                   outline=int(chart[f[0]]) + 1)
    return np.array(img, np.int32)


def off_chart(F, uv, lab):
    """Faces whose UV samples do not all touch one chart of the layout (one texel tolerance)."""
    bad = 0
    for f in F:
        p = BARY @ uv[f] * RES
        x = np.clip(np.floor(p[:, 0]).astype(int)[:, None] + offs[None, :, 1], 0, RES - 1)
        y = np.clip(np.floor(p[:, 1]).astype(int)[:, None] + offs[None, :, 0], 0, RES - 1)
        L = lab[y, x]
        cand = set(L[0][L[0] > 0].tolist())
        for row in L[1:]:
            cand &= set(row[row > 0].tolist())
        bad += int(not cand)
    return bad


def pad(b, ch=b'\0'):
    return b + ch * ((4 - len(b) % 4) % 4)


blob = bytearray(); bviews = []; accs = []


def add(arr, typ, target=None, ctype=5126, minmax=False):
    global blob
    arr = np.ascontiguousarray(arr); off = len(blob); d = arr.tobytes(); blob += pad(d)
    bv = {'buffer': 0, 'byteOffset': off, 'byteLength': len(d)}
    if target: bv['target'] = target
    bviews.append(bv)
    a = {'bufferView': len(bviews) - 1, 'componentType': ctype, 'count': int(len(arr)), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accs.append(a); return len(accs) - 1


meshes = []; rep = []; mats = []; texs = []; imgs = []; mat_map = {}; tex_map = {}; img_map = {}


def keep_texture(ti):
    if ti not in tex_map:
        t = dict(doc['textures'][ti]); si = t['source']
        if si not in img_map:
            img_map[si] = len(imgs); imgs.append(si)
        t['source'] = img_map[si]; tex_map[ti] = len(texs); texs.append(t)
    return tex_map[ti]


def keep_material(mi):
    if mi not in mat_map:
        m = json.loads(json.dumps(doc['materials'][mi]))
        pbr = m.get('pbrMetallicRoughness', {})
        for key in ('baseColorTexture', 'metallicRoughnessTexture'):
            if key in pbr: pbr[key]['index'] = keep_texture(pbr[key]['index'])
        for key in ('normalTexture', 'emissiveTexture', 'occlusionTexture'):
            if key in m: m[key]['index'] = keep_texture(m[key]['index'])
        mat_map[mi] = len(mats); mats.append(m)
    return mat_map[mi]


for k, mi in enumerate(levels[1:]):
    pr = doc['meshes'][mi]['primitives'][0]
    F = read(pr['indices']).reshape(-1, 3).astype(np.int64)
    P = read(pr['attributes']['POSITION']).astype(np.float32); N = read(pr['attributes']['NORMAL']).astype(np.float32)
    UVl = read(pr['attributes']['TEXCOORD_0']).astype(np.float32)
    used, inv = np.unique(F.ravel(), return_inverse=True)
    Fn = inv.reshape(-1, 3)
    prim = {'attributes': {'POSITION': add(P[used], 'VEC3', 34962, minmax=True), 'NORMAL': add(N[used], 'VEC3', 34962),
                           'TEXCOORD_0': add(UVl[used], 'VEC2', 34962)},
            'indices': add(Fn.astype(np.uint16 if len(used) < 65535 else np.uint32).ravel(), 'SCALAR', 34963,
                           ctype=5123 if len(used) < 65535 else 5125), 'material': keep_material(pr.get('material', 0))}
    m = {'name': 'Scythe' if k == 0 else f'Scythe_LOD{k}', 'primitives': [prim]}
    meshes.append(m)
    base = re.sub(r'_LOD\d+$', '', mats[prim['material']]['name'])      # renamed to the runtime level
    mats[prim['material']]['name'] = base if k == 0 else f'{base}_LOD{k}'
    rep.append({'level': k, 'triangles': int(len(F)), 'vertices': int(len(used)),
                'material': mats[prim['material']]['name'],
                'off_own_charts': off_chart(Fn, UVl[used], chart_raster(P[used], UVl[used], Fn))})
meshes[0]['extras'] = {'openyamm_lods': [1, 2, 3]}
images = []
for si in imgs:
    im = doc['images'][si]; bv = doc['bufferViews'][im['bufferView']]
    d = bytes(binary[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]); off = len(blob); blob += pad(d)
    bviews.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(d)}); images.append({'bufferView': len(bviews) - 1, 'mimeType': im.get('mimeType', 'image/png')})
out = {'asset': doc['asset'], 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Scythe', 'mesh': 0}],
       'meshes': meshes, 'materials': mats, 'textures': texs, 'samplers': doc['samplers'],
       'images': images, 'bufferViews': bviews, 'accessors': accs, 'buffers': [{'byteLength': len(blob)}]}
js = pad(json.dumps(out, separators=(',', ':')).encode(), b' ')
with open(OUT, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(bytes(blob))
print('PROMOTED', OUT, rep, 'bytes', 12 + 8 + len(js) + 8 + len(blob))
