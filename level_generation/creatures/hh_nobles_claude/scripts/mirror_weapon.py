"""Left-hand twin of a held weapon: the right GLB mirrored across its local Z (as the old hes_ssekh_fang_l was the
right fang with z negated), winding flipped, the node renamed. UVs and images are shared (same paint).

    mirror_weapon.py <right.glb> <left.glb> <right node> <left node> <left mesh name>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from region_variants import read_glb, write_glb  # noqa: E402

src, dst, right_node, left_node, mesh_name = sys.argv[1:6]
doc, binary = read_glb(src)
binary = bytearray(binary)
TYPES = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def view(index):
    acc = doc['accessors'][index]
    bv = doc['bufferViews'][acc['bufferView']]
    dtype = np.dtype(TYPES[acc['componentType']])
    width = WIDTH[acc['type']]
    assert bv.get('byteStride', dtype.itemsize * width) == dtype.itemsize * width, 'packed accessors only'
    start = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    count = acc['count'] * width
    return np.frombuffer(binary, dtype, count, start).reshape(acc['count'], width).copy(), start


done = set()
for mesh in doc['meshes']:
    for primitive in mesh['primitives']:
        for key in ('POSITION', 'NORMAL', 'TANGENT'):
            index = primitive['attributes'].get(key)
            if index is None or index in done:
                continue
            data, start = view(index)
            data[:, 2] *= -1
            if key == 'TANGENT':
                data[:, 3] *= -1
            binary[start:start + data.nbytes] = data.tobytes()
            if key == 'POSITION':
                doc['accessors'][index]['min'] = [float(v) for v in data.min(0)]
                doc['accessors'][index]['max'] = [float(v) for v in data.max(0)]
            done.add(index)
        index = primitive.get('indices')
        if index is not None and index not in done:
            data, start = view(index)
            tri = data.reshape(-1, 3)[:, [0, 2, 1]]
            binary[start:start + tri.nbytes] = tri.tobytes()
            done.add(index)
for node in doc['nodes']:
    if node.get('name') == right_node:
        node['name'] = left_node
        if 'mesh' in node:
            doc['meshes'][node['mesh']]['name'] = mesh_name
write_glb(dst, doc, bytes(binary))
print('MIRRORED', src, '->', dst)
