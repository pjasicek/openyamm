"""GLB helpers of the triangle reduction (opus_wave/REDUCTION_BRIEF.md): read, write, skin one frame, hang the weapon on its node, bounds as the game measures a creature's size. Plain numpy."""
import copy, json, struct
from pathlib import Path
import numpy as np
CT = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def load(path):
    b = Path(path).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def save(path, d, B):
    B = bytes(B) + b'\0' * (-len(B) % 4); d['buffers'] = [dict(byteLength=len(B))]
    j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j
                           + struct.pack('<II', len(B), 0x004E4942) + B)


def acc(d, B, i):
    a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = K[a['type']]
    return np.ndarray((a["count"], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0),
                      (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()


def add(d, B, x, component, kind, bounds=False):
    B.extend(b'\0' * (-len(B) % 4)); x = np.ascontiguousarray(x, CT[component])
    d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes)); B.extend(x.tobytes())
    a = dict(bufferView=len(d['bufferViews']) - 1, componentType=component, count=len(x), type=kind)
    if bounds: a.update(min=np.atleast_1d(x.min(0)).tolist(), max=np.atleast_1d(x.max(0)).tolist())
    d['accessors'].append(a); return len(d['accessors']) - 1


def weights(d, B, p):
    at = p['attributes']; sets = [k for k in (0, 1) if f'JOINTS_{k}' in at]
    J = np.concatenate([acc(d, B, at[f'JOINTS_{k}']) for k in sets], 1).astype(int); W = []
    for k in sets: w = acc(d, B, at[f'WEIGHTS_{k}']); W.append(w / {'u1': 255, '<u2': 65535}.get(CT[d['accessors'][at[f'WEIGHTS_{k}']]['componentType']], 1))
    return J, np.concatenate(W, 1).astype(float)


def rot(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Pose:
    """World matrices of every node at one moment of a clip (nearest key at or after it)."""
    def __init__(s, d, B, clip, t):
        L = {i: [np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float), np.array(x.get('scale', [1, 1, 1]), float)] for i, x in enumerate(d['nodes'])}
        a = next(x for x in d['animations'] if x['name'] == clip); s.length = 0
        for c in a['channels']:
            q = a['samplers'][c['sampler']]; ti = acc(d, B, q['input'])[:, 0]; s.length = max(s.length, float(ti[-1])); v = acc(d, B, q['output']); k = min(np.searchsorted(ti, t - 1e-4), len(ti) - 1)
            L[c['target']['node']][('translation', 'rotation', 'scale').index(c['target']['path'])] = v[k].astype(float)
        par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; s.M = {}
        def w(i):
            if i not in s.M: m = np.eye(4); m[:3, :3] = rot(L[i][1]) * L[i][2]; m[:3, 3] = L[i][0]; s.M[i] = w(par[i]) @ m if i in par else m
            return s.M[i]
        for i in range(len(d['nodes'])): w(i)
        k = d['skins'][0]; IB = acc(d, B, k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.S = np.array([s.M[j] for j in k['joints']]) @ IB


def skin(d, B, p, pose):
    X = acc(d, B, p['attributes']['POSITION']).astype(float); J, W = weights(d, B, p)
    return np.einsum('vk,vkab,vb->va', W, pose.S[J][:, :, :3], np.c_[X, np.ones(len(X))])


def hang(d, B, e, E, node):
    """The weapon GLB (e, E) as a child of `node`: accessors, pictures, materials and meshes with their LODs."""
    d, B = copy.deepcopy(d), bytearray(B); e = copy.deepcopy(e); B.extend(b'\0' * (-len(B) % 4)); o = len(B); B.extend(E); n = {k: len(d.get(k, [])) for k in ('bufferViews', 'accessors', 'images', 'samplers', 'textures', 'materials', 'meshes', 'nodes')}
    for v in e['bufferViews']: v['byteOffset'] = v.get('byteOffset', 0) + o
    for a in e['accessors']: a['bufferView'] += n['bufferViews']
    for i in e.get('images', []): i['bufferView'] += n['bufferViews']
    for t in e.get('textures', []):
        t['source'] += n['images']
        if 'sampler' in t: t['sampler'] += n['samplers']
    def tex(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == 'index' and isinstance(v, int): x[k] = v + n['textures']
                else: tex(v)
        elif isinstance(x, list): [tex(v) for v in x]
    for m in e['materials']: tex(m)
    for m in e['meshes']:
        for p in m['primitives']: p['attributes'] = {k: v + n['accessors'] for k, v in p['attributes'].items()}; p['indices'] += n['accessors']; p['material'] += n['materials']; p.pop('extensions', None)
        for k in ('openyamm_lods', 'openyamm_shadow_lods'):
            if k in m.get('extras', {}): m['extras'][k] = [i + n['meshes'] for i in m['extras'][k]]
    at = next(i for i, x in enumerate(d['nodes']) if x.get('name') == node); hung = next(x for x in e['nodes'] if 'mesh' in x)
    for k in ('bufferViews', 'accessors', 'images', 'samplers', 'textures', 'materials', 'meshes'):
        if e.get(k): d.setdefault(k, []).extend(e[k])
    d['nodes'].append({**{k: v for k, v in hung.items() if k in ('translation', 'rotation', 'scale')}, 'name': 'Held', 'mesh': hung['mesh'] + n['meshes']})
    d['nodes'][at].setdefault('children', []).append(len(d['nodes']) - 1); return d, B


def tier(d, k):
    """Material variant k as the default look (the debug console cannot choose one)."""
    d = copy.deepcopy(d)
    for m in d['meshes']:
        for p in m['primitives']:
            for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if k in q['variants']: p['material'] = q['material']
    return d


def counts(d):
    return {m['name']: sum(d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']) for m in d['meshes']}
