"""Hellwyrm LOD0 GLB: the accepted MM9 Dragon King LOD0 geometry, weights, skeleton and clips (work/dk_runtime.glb)
with the new UV layouts (work/uv_sets.npz from uv_sets.py) and the composed Hellwyrm maps (textures/), two materials
HwBody / HwHead; extra clips (work/extra_clips.json from clips.py, optional) and Socket_Crown on the head bone.
LOD1-3 and shadow meshes of the source are dropped (build_actor_lods.py and lod_repair rebuild them).

Usage: build_lod0.py <out glb> [--no-textures]  (--no-textures: grey material, for clip and floor work)"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbanim as g

P = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1])
TEX = '--no-textures' not in sys.argv
j, b = g.read(P / 'work/dk_runtime.glb')
uvz = np.load(P / 'work/uv_sets.npz')

nj = {'asset': {'version': '2.0', 'generator': 'hh_hellwyrm_claude build_lod0.py'}, 'scene': 0,
      'scenes': j['scenes'], 'nodes': json.loads(json.dumps(j['nodes'])), 'buffers': [{'byteLength': 0}],
      'bufferViews': [], 'accessors': [], 'meshes': [], 'materials': [], 'skins': [], 'animations': []}
nb = bytearray()


def copy_acc(i):
    a = j['accessors'][i]
    arr = g.acc(j, b, i)
    nb.extend(b'\0' * (-len(nb) % 4))
    raw = np.ascontiguousarray(arr).tobytes()
    nj['bufferViews'].append({'buffer': 0, 'byteOffset': len(nb), 'byteLength': len(raw)})
    nb.extend(raw)
    na = {k: v for k, v in a.items() if k not in ('bufferView', 'byteOffset', 'sparse')}
    na['bufferView'] = len(nj['bufferViews']) - 1
    nj['accessors'].append(na)
    return len(nj['accessors']) - 1


def add_arr(arr, ctype, typ, minmax=False, target=None):
    arr = np.ascontiguousarray(arr)
    nb.extend(b'\0' * (-len(nb) % 4))
    view = {'buffer': 0, 'byteOffset': len(nb), 'byteLength': arr.nbytes}
    if target:
        view['target'] = target
    nj['bufferViews'].append(view)
    nb.extend(arr.tobytes())
    a = {'bufferView': len(nj['bufferViews']) - 1, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
    if minmax:
        a['min'] = [float(x) for x in arr.min(0)]
        a['max'] = [float(x) for x in arr.max(0)]
    nj['accessors'].append(a)
    return len(nj['accessors']) - 1


# skin and clips, unchanged
for s in j['skins']:
    ns = dict(s)
    ns['inverseBindMatrices'] = copy_acc(s['inverseBindMatrices'])
    nj['skins'].append(ns)
for a in j['animations']:
    na = {'name': a['name'], 'channels': a['channels'], 'samplers': []}
    for s in a['samplers']:
        na['samplers'].append({'input': copy_acc(s['input']), 'output': copy_acc(s['output']),
                               'interpolation': s.get('interpolation', 'LINEAR')})
    nj['animations'].append(na)

# geometry with the new UVs
mesh = j['meshes'][0]
tri_pos, tri_uv = uvz['pos'], uvz['uv']
start = 0
prims = []
for pi, p in enumerate(mesh['primitives']):
    idx = g.acc(j, b, p['indices'])[:, 0].astype(np.int64).reshape(-1, 3)
    attr = {k: g.acc(j, b, v) for k, v in p['attributes'].items()}
    n = len(idx)
    pos = attr['POSITION'][idx]
    ref = tri_pos[start:start + n]
    err = float(np.abs(pos - ref).max())
    if err > 1e-3:
        raise SystemExit(f'primitive {pi}: triangle order differs from the UV npz (max {err})')
    uv = tri_uv[start:start + n]
    start += n
    key = np.concatenate([idx.reshape(-1, 1).astype(np.float64), np.round(uv.reshape(-1, 2) * 4e6)], 1)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    src = uniq[:, 0].astype(np.int64)
    nuv = np.zeros((len(uniq), 2), np.float32)
    nuv[inv] = uv.reshape(-1, 2)
    acc_ids = {'POSITION': add_arr(attr['POSITION'][src].astype(np.float32), 5126, 'VEC3', True, 34962),
               'NORMAL': add_arr(attr['NORMAL'][src].astype(np.float32), 5126, 'VEC3', False, 34962),
               'TEXCOORD_0': add_arr(nuv, 5126, 'VEC2', False, 34962),
               'JOINTS_0': add_arr(attr['JOINTS_0'][src].astype(np.uint16), 5123, 'VEC4', False, 34962),
               'WEIGHTS_0': add_arr(attr['WEIGHTS_0'][src].astype(np.float32), 5126, 'VEC4', False, 34962)}
    ind = add_arr(inv.astype(np.uint32).reshape(-1, 1), 5125, 'SCALAR', False, 34963)
    nj['accessors'][ind]['type'] = 'SCALAR'
    prims.append({'attributes': acc_ids, 'indices': ind, 'material': pi})
    print(f'prim {pi}: {n} triangles, {len(attr["POSITION"])} -> {len(uniq)} vertices, order err {err:.2e}')
nj['meshes'].append({'name': 'Hellwyrm', 'primitives': prims})
for node in nj['nodes']:
    if 'mesh' in node:
        node['mesh'] = 0
        node['name'] = 'Hellwyrm'

# materials
if TEX:
    nj['images'], nj['textures'] = [], []
    nj['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]

    def image(path):
        data = (P / 'textures' / path).read_bytes()
        nb.extend(b'\0' * (-len(nb) % 4))
        nj['bufferViews'].append({'buffer': 0, 'byteOffset': len(nb), 'byteLength': len(data)})
        nb.extend(data)
        nj['images'].append({'name': Path(path).stem, 'bufferView': len(nj['bufferViews']) - 1,
                             'mimeType': 'image/png'})
        nj['textures'].append({'sampler': 0, 'source': len(nj['images']) - 1})
        return {'index': len(nj['textures']) - 1}

for name, part in (('HwBody', 'body'), ('HwHead', 'head')):
    m = {'name': name, 'doubleSided': True,
         'pbrMetallicRoughness': {'metallicFactor': 0.0, 'roughnessFactor': 1.0, 'baseColorFactor': [.5, .5, .5, 1]}}
    if TEX:
        m['pbrMetallicRoughness'] = {'baseColorTexture': image(f'{part}_base.png'),
                                     'metallicRoughnessTexture': image(f'{part}_orm.png'),
                                     'metallicFactor': 0.0, 'roughnessFactor': 1.0}
        m['normalTexture'] = image(f'{part}_normal.png')
    nj['materials'].append(m)

# Socket_Crown: on the head bone, at the base of the horns (work/crown_socket.json from fit_crown.py)
sock = P / 'work/crown_socket.json'
names = {n.get('name'): i for i, n in enumerate(nj['nodes'])}
if sock.exists() and 'Socket_Crown' not in names:
    s = json.loads(sock.read_text())
    nj['nodes'].append({'name': 'Socket_Crown', 'translation': s['translation'], 'rotation': s['rotation']})
    parent = nj['nodes'][names[s['bone']]]
    parent.setdefault('children', []).append(len(nj['nodes']) - 1)

# extra clips (clips.py writes them as JSON arrays)
extra = P / 'work/extra_clips.json'
if extra.exists():
    for name, chans in json.loads(extra.read_text()).items():
        ch = {(int(k.split('|')[0]), k.split('|')[1]): (np.array(v[0], np.float32), np.array(v[1], np.float32))
              for k, v in chans.items()}
        nj['animations'] = [a for a in nj['animations'] if a['name'] != name]
        g.add_clip(nj, nb, name, ch)
g.write(OUT, nj, nb)
print('WROTE', OUT, len(nb) // 1024, 'KiB;', [a['name'] for a in nj['animations']])
