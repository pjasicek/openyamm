"""Minimal static GLB reader (positions, triangles, node matrices or TRS applied) for meshes Meshy returns with matrix
nodes (claude_shared/floor/glb_pose.py reads TRS only). load(path) -> (V world positions, F triangles)."""
import json, struct
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def _acc(js, bin_, i):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']]); n = NC[a['type']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0); stride = bv.get('byteStride', 0)
    if stride and stride != dt.itemsize * n:
        raw = np.frombuffer(bin_, np.uint8, count=stride * a['count'], offset=off).reshape(a['count'], stride)
        return raw[:, :dt.itemsize * n].copy().view(dt).reshape(a['count'], n)
    return np.frombuffer(bin_, dt, count=a['count'] * n, offset=off).reshape(a['count'], n)


def _local(nd):
    if 'matrix' in nd:
        return np.array(nd['matrix'], float).reshape(4, 4).T
    M = np.eye(4)
    if 'scale' in nd: M = np.diag(list(nd['scale']) + [1]) @ M
    if 'rotation' in nd:
        x, y, z, w = nd['rotation']
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        Rm = np.eye(4); Rm[:3, :3] = R; M = Rm @ M
    if 'translation' in nd: T = np.eye(4); T[:3, 3] = nd['translation']; M = T @ M
    return M


def load(path):
    data = open(path, 'rb').read()
    jl = struct.unpack('<I', data[12:16])[0]; js = json.loads(data[20:20 + jl])
    bin_ = data[20 + jl + 8:]
    Vs, Fs, off = [], [], 0

    def walk(ni, P):
        nd = js['nodes'][ni]; W = P @ _local(nd)
        nonlocal off
        if 'mesh' in nd:
            for pr in js['meshes'][nd['mesh']]['primitives']:
                V = _acc(js, bin_, pr['attributes']['POSITION']).astype(float)
                V = V @ W[:3, :3].T + W[:3, 3]
                F = _acc(js, bin_, pr['indices']).reshape(-1, 3).astype(np.int64) if 'indices' in pr else np.arange(len(V)).reshape(-1, 3)
                Vs.append(V); Fs.append(F + off); off += len(V)
        for c in nd.get('children', []):
            walk(c, W)
    for r in js['scenes'][js.get('scene', 0)]['nodes']:
        walk(r, np.eye(4))
    return np.concatenate(Vs), np.concatenate(Fs)


def read_mesh(path):
    """First primitive of the first mesh node, node transform ignored: (positions, normals, uv, triangles)."""
    data = open(path, 'rb').read()
    jl = struct.unpack('<I', data[12:16])[0]; js = json.loads(data[20:20 + jl])
    bin_ = data[20 + jl + 8:]
    pr = js['meshes'][0]['primitives'][0]; at = pr['attributes']
    P = _acc(js, bin_, at['POSITION']).astype(float)
    N = _acc(js, bin_, at['NORMAL']).astype(float) if 'NORMAL' in at else np.zeros_like(P)
    UV = _acc(js, bin_, at['TEXCOORD_0']).astype(float)
    T = _acc(js, bin_, pr['indices']).reshape(-1, 3).astype(np.int64)
    return P, N, UV, T
