"""Plain GLB reading, posing and bounds, as the engine does them (joint boxes)."""
import json, struct, numpy as np
from pathlib import Path
T = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class Glb:
    def __init__(s, path):
        b = Path(path).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; s.d = json.loads(b[20:20 + n]); s.B = bytearray(b[28 + n:]); s.path = Path(path)
    def acc(s, i):
        a = s.d['accessors'][i]; v = s.d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]
        return np.ndarray((a['count'], k), t, bytes(s.B) if False else s.B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
    def add(s, x, typ, comp=5126, mm=False):
        s.B.extend(bytes(-len(s.B) % 4)); x = np.ascontiguousarray(x, T[comp]); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.B), byteLength=x.nbytes)); s.B.extend(x.tobytes())
        q = dict(bufferView=len(s.d['bufferViews']) - 1, componentType=comp, count=len(x), type=typ)
        if mm: q.update(min=x.reshape(len(x), -1).min(0).tolist(), max=x.reshape(len(x), -1).max(0).tolist())
        s.d['accessors'].append(q); return len(s.d['accessors']) - 1
    def write(s, out):
        s.B.extend(bytes(-len(s.B) % 4)); s.d['buffers'][0]['byteLength'] = len(s.B); j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        Path(out).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.B), 0x004E4942) + s.B)
