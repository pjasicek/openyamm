#!/usr/bin/env python3
"""Layout gate of the body and head sets of the shared upload square (body v 0.25..1, head v 0..0.25 in glTF v):
writes <prefix>_body.glb / _head.glb with only that set's triangles and its UVs rescaled to [0,1], then uv_gate.py.
Usage: gate_split.py <upload.glb> <out prefix>"""
import struct, subprocess, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parents[2] / 'tools')]
from build_actor_lods import read_glb, write_glb
src, prefix = Path(sys.argv[1]), sys.argv[2]
for part, lo, hi in (('body', 0.25, 1.0), ('head', 0.0, 0.25)):
    doc, raw = read_glb(src)
    b = bytearray(raw)
    prim = doc['meshes'][0]['primitives'][0]

    def acc(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]
        off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(bytes(b[off:off + a['count'] * n * np.dtype(dt).itemsize]), dt).reshape(a['count'], n), off, dt
    uv, uoff, _ = acc(prim['attributes']['TEXCOORD_0'])
    idx, ioff, idt = acc(prim['indices'])
    tri = idx.reshape(-1, 3)
    vc = uv[tri][..., 1].mean(1)
    keep = tri[(vc >= lo) & (vc < hi)]
    uv2 = uv.copy()
    uv2[:, 1] = np.clip((uv2[:, 1] - lo) / (hi - lo), 0, 1)
    b[uoff:uoff + uv2.nbytes] = uv2.astype(np.float32).tobytes()
    flat = np.zeros(len(tri) * 3, idt)
    flat[:keep.size] = keep.ravel()
    flat[keep.size:] = keep.ravel()[0] if keep.size else 0      # degenerate tail triangles (zero area)
    b[ioff:ioff + flat.nbytes] = flat.tobytes()
    out = Path(f'{prefix}_{part}.glb')
    write_glb(out, doc, b)
    print(part, 'triangles', len(keep))
    subprocess.run([sys.executable, str(P / 'scripts/uv_gate.py'), str(out), f'{prefix}_{part}'], check=True)
