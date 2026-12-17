#!/usr/bin/env python3
"""Review experiments only: a copy of a GLB with named images replaced by PNG files (no rebuild of LODs and clips).
Args: <in glb> <out glb> <image name>=<png> [...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402
doc, binary = read_glb(Path(sys.argv[1]))
binary = bytearray(binary)
for arg in sys.argv[3:]:
    name, png = arg.split('=', 1)
    im = next(i for i in doc['images'] if i.get('name') == name)
    data = Path(png).read_bytes(); binary.extend(b'\0' * (-len(binary) % 4))
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)}); binary.extend(data)
    im['bufferView'] = len(doc['bufferViews']) - 1
    print('SWAP', name, png)
doc['buffers'][0]['byteLength'] = len(binary)
write_glb(Path(sys.argv[2]), doc, bytes(binary))
