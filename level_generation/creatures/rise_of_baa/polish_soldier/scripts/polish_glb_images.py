#!/usr/bin/env python3
"""Dump (or replace) named images of a GLB (texture polish, rob_POLISH 2026-12-11).
  polish_glb_images.py dump <glb> <out dir> <image name>...            writes <out dir>/<name>.png
  polish_glb_images.py put <in glb> <out glb> <name>=<png>...           replaces those images' bytes (PNG), keeps
                                                                        everything else; buffer views relaid out
Images are matched by their glTF image name."""
import json
import struct
import sys
from pathlib import Path


def read(path):
    raw = Path(path).read_bytes()
    jl = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + jl])
    bl = struct.unpack_from('<I', raw, 20 + jl)[0]
    return doc, raw[28 + jl:28 + jl + bl]


def write(path, doc, views):
    payload = bytearray()
    for view, content in zip(doc['bufferViews'], views):
        payload.extend(b'\0' * (-len(payload) % 4))
        view['byteOffset'] = len(payload); view['byteLength'] = len(content)
        payload.extend(content)
    doc['buffers'][0]['byteLength'] = len(payload)
    payload.extend(b'\0' * (-len(payload) % 4))
    enc = json.dumps(doc, separators=(',', ':')).encode(); enc += b' ' * (-len(enc) % 4)
    Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(enc) + len(payload))
                           + struct.pack('<II', len(enc), 0x4E4F534A) + enc
                           + struct.pack('<II', len(payload), 0x004E4942) + payload)


def main():
    mode = sys.argv[1]
    doc, binary = read(sys.argv[2])
    views = [binary[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in doc['bufferViews']]
    by_name = {im.get('name'): i for i, im in enumerate(doc['images'])}
    if mode == 'dump':
        out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
        for name in sys.argv[4:]:
            im = doc['images'][by_name[name]]
            (out / f'{name}.png').write_bytes(views[im['bufferView']])
            print('DUMP', name, im.get('mimeType'))
    elif mode == 'put':
        for spec in sys.argv[4:]:
            name, png = spec.split('=', 1)
            im = doc['images'][by_name[name]]
            data = Path(png).read_bytes()
            assert data[:8] == b'\x89PNG\r\n\x1a\n', png
            shared = [i for i, other in enumerate(doc['images']) if other['bufferView'] == im['bufferView']]
            assert len(shared) == 1, f'{name}: buffer view shared by images {shared}'
            views[im['bufferView']] = data; im['mimeType'] = 'image/png'
            print('PUT', name, len(data))
        write(sys.argv[3], doc, views)


if __name__ == "__main__":
    main()
