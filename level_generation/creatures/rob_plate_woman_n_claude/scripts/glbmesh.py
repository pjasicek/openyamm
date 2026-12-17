"""Minimal GLB static mesh loader (node transforms applied, all primitives). Self-contained: json + numpy only
(pygltflib is no longer installed on this machine)."""
import json
import struct

import numpy as np


def read_glb(path):
    data = open(path, 'rb').read()
    magic, _, length = struct.unpack_from('<4sII', data, 0)
    assert magic == b'glTF', path
    off, js, blob = 12, None, b''
    while off < length:
        clen, ctype = struct.unpack_from('<I4s', data, off)
        chunk = data[off + 8:off + 8 + clen]
        if ctype == b'JSON':
            js = json.loads(chunk)
        elif ctype == b'BIN\x00':
            blob = chunk
        off += 8 + clen
    return js, blob


def load(path):
    g, blob = read_glb(path)

    def acc(i):
        a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
        comp = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride')
        size = np.dtype(comp).itemsize * n
        if stride and stride != size:
            raw = np.frombuffer(blob, np.uint8, count=stride * a['count'], offset=off).reshape(a['count'], stride)
            return raw[:, :size].copy().view(comp).reshape(a['count'], n)
        return np.frombuffer(blob, comp, count=a['count'] * n, offset=off).reshape(a['count'], n)

    def local(nd):
        if 'matrix' in nd: return np.array(nd['matrix'], float).reshape(4, 4).T
        M = np.eye(4)
        if 'scale' in nd: M = np.diag([*nd['scale'], 1]) @ M
        if 'rotation' in nd:
            x, y, z, w = nd['rotation']
            R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            R4 = np.eye(4); R4[:3, :3] = R; M = R4 @ M
        if 'translation' in nd:
            T = np.eye(4); T[:3, 3] = nd['translation']; M = T @ M
        return M
    cos, tris = [], []; base = 0

    def walk(i, P):
        nonlocal base
        nd = g['nodes'][i]; M = P @ local(nd)
        if 'mesh' in nd:
            for pr in g['meshes'][nd['mesh']]['primitives']:
                co = acc(pr['attributes']['POSITION']).astype(float); co = co @ M[:3, :3].T + M[:3, 3]
                t = acc(pr['indices']).reshape(-1, 3).astype(int)
                cos.append(co); tris.append(t + base); base += len(co)
        for c in nd.get('children', []): walk(c, M)
    for r in g['scenes'][g.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    return np.vstack(cos), np.vstack(tris)
