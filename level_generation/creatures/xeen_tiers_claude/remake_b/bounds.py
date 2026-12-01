#!/usr/bin/env python3
"""Bind-pose mesh-space bounds of each mesh's first primitive (for add_region.py `bounds`).

python3 bounds.py <model.glb>"""
import json
import struct
import sys

import numpy as np


def main():
    data = open(sys.argv[1], 'rb').read()
    n = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + n])
    binary = data[20 + n + 8:]
    for mesh in doc['meshes']:
        pr = mesh['primitives'][0]
        acc = doc['accessors'][pr['attributes']['POSITION']]
        view = doc['bufferViews'][acc['bufferView']]
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        stride = view.get('byteStride', 12)
        raw = np.frombuffer(binary, np.uint8, count=stride * acc['count'], offset=start).reshape(-1, stride)[:, :12]
        pos = np.frombuffer(raw.tobytes(), np.float32).reshape(-1, 3)
        print(mesh.get('name'), len(pos), 'min', np.round(pos.min(0), 3), 'max', np.round(pos.max(0), 3))


if __name__ == '__main__':
    main()
