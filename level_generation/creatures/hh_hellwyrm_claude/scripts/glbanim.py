"""Small glTF animation helpers for the Hellwyrm clip work (read/write channels of a GLB)."""
import json, struct
import numpy as np

COMP = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read(path):
    d = open(path, 'rb').read()
    l = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + l])
    off = 20 + l
    bl = struct.unpack('<I', d[off:off + 4])[0]
    return j, bytearray(d[off + 8:off + 8 + bl])


def write(path, j, b):
    b = bytes(b) + b'\0' * (-len(b) % 4)
    j['buffers'][0]['byteLength'] = len(b)
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(b))
    out += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(b), 0x004E4942) + b
    open(path, 'wb').write(out)


def acc(j, b, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    dt = COMP[a['componentType']]
    n = NCOMP[a['type']]
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride')
    size = np.dtype(dt).itemsize * n
    if stride and stride != size:
        raw = np.frombuffer(bytes(b[start:start + stride * a['count']]), np.uint8).reshape(a['count'], stride)[:, :size]
        arr = np.frombuffer(raw.tobytes(), dt).reshape(a['count'], n)
    else:
        arr = np.frombuffer(bytes(b[start:start + size * a['count']]), dt).reshape(a['count'], n)
    if a.get('normalized'):
        arr = arr.astype(np.float32) / np.iinfo(dt).max
    return arr.copy()


def add_acc(j, b, arr, typ, minmax=False):
    arr = np.ascontiguousarray(arr, np.float32)
    b += b'\0' * (-len(b) % 4)
    j['bufferViews'].append({'buffer': 0, 'byteOffset': len(b), 'byteLength': arr.nbytes})
    b += arr.tobytes()
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': int(arr.shape[0]), 'type': typ}
    if minmax:
        a['min'] = [float(x) for x in arr.min(0).ravel()]
        a['max'] = [float(x) for x in arr.max(0).ravel()]
    j['accessors'].append(a)
    return len(j['accessors']) - 1


def clip(j, b, name):
    """{(node, path): (times, values)}"""
    a = next(a for a in j['animations'] if a['name'] == name)
    out = {}
    for c in a['channels']:
        s = a['samplers'][c['sampler']]
        out[(c['target']['node'], c['target']['path'])] = (acc(j, b, s['input'])[:, 0], acc(j, b, s['output']))
    return out


def add_clip(j, b, name, channels):
    """channels {(node, path): (times, values)}; replaces a clip of the same name."""
    j['animations'] = [a for a in j['animations'] if a['name'] != name]
    anim = {'name': name, 'channels': [], 'samplers': []}
    cache = {}
    for (node, path), (t, v) in channels.items():
        key = (len(t), float(t[0]), float(t[-1]))
        if key not in cache:
            cache[key] = add_acc(j, b, np.asarray(t, np.float32).reshape(-1, 1), 'SCALAR', True)
        out = add_acc(j, b, v, {3: 'VEC3', 4: 'VEC4'}[v.shape[1]])
        anim['samplers'].append({'input': cache[key], 'output': out, 'interpolation': 'LINEAR'})
        anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': node, 'path': path}})
    j['animations'].append(anim)


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def qaxis(axis, angle):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    angle = np.asarray(angle, float)[..., None]
    return np.concatenate([axis * np.sin(angle / 2), np.cos(angle / 2)], -1)


def slerp_sample(t, q, tt):
    """Sample a quaternion track at times tt (nlerp between keys)."""
    tt = np.clip(tt, t[0], t[-1])
    i = np.clip(np.searchsorted(t, tt) - 1, 0, len(t) - 2)
    f = ((tt - t[i]) / np.maximum(t[i + 1] - t[i], 1e-9))[:, None]
    a, c = q[i], q[i + 1].copy()
    c[(a * c).sum(1) < 0] *= -1
    r = a * (1 - f) + c * f
    return r / np.linalg.norm(r, axis=1, keepdims=True)


def lerp_sample(t, v, tt):
    tt = np.clip(tt, t[0], t[-1])
    return np.stack([np.interp(tt, t, v[:, k]) for k in range(v.shape[1])], 1)
