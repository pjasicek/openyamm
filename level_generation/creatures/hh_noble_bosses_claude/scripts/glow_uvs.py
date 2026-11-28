"""Give the factor-only glow primitive (<Boss>_AddGlow: every UV on one point, so lod_repair's transfer cannot
rasterise it) a planar UV layout: positions projected onto their two main axes, scaled into 0.05-0.95. The
material has no texture, so the look does not change; only far-LOD repair needs non-degenerate UVs.

    glow_uvs.py <in.glb> <out.glb> <material name prefix>
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from region_variants import read_glb, write_glb  # noqa: E402

src, dst, prefix = sys.argv[1:4]
doc, binary = read_glb(src)
binary = bytearray(binary)


def view(accessor_index):
    acc = doc['accessors'][accessor_index]
    bv = doc['bufferViews'][acc['bufferView']]
    width = {'VEC2': 2, 'VEC3': 3}[acc['type']]
    offset = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = bv.get('byteStride', 4 * width)
    assert acc['componentType'] == 5126 and stride == 4 * width, 'tightly packed float accessor expected'
    return offset, acc['count'], width


done = set()
for mesh in doc['meshes']:
    for primitive in mesh['primitives']:
        name = doc['materials'][primitive.get('material', 0)].get('name', '')
        if not name.startswith(prefix) or 'TEXCOORD_0' not in primitive['attributes']:
            continue
        uv_index = primitive['attributes']['TEXCOORD_0']
        if uv_index in done:
            continue
        p_off, count, _ = view(primitive['attributes']['POSITION'])
        pos = np.frombuffer(bytes(binary[p_off:p_off + count * 12]), np.float32).reshape(-1, 3).astype(float)
        centre = pos.mean(0)
        _, vec = np.linalg.eigh(np.cov((pos - centre).T))
        flat = (pos - centre) @ vec[:, ::-1][:, :2]
        lo, hi = flat.min(0), flat.max(0)
        uv = 0.05 + 0.9 * (flat - lo) / max(float((hi - lo).max()), 1e-9)
        u_off, ucount, _ = view(uv_index)
        assert ucount == count
        binary[u_off:u_off + count * 8] = uv.astype(np.float32).tobytes()
        acc = doc['accessors'][uv_index]
        acc['min'], acc['max'] = [float(v) for v in uv.min(0)], [float(v) for v in uv.max(0)]
        done.add(uv_index)
        print('GLOW UVS', mesh.get('name'), name, count, 'vertices')
write_glb(dst, doc, bytes(binary))
print('WROTE', dst, len(done), 'accessors')
