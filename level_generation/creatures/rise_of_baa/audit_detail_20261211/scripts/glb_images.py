#!/usr/bin/env python3
"""List the materials and images of a GLB and extract every material's baseColorTexture image (read-only on the GLB).
Usage: glb_images.py <model.glb> <out_dir> <prefix>
Writes <out_dir>/<prefix>__<material>__base.png (first occurrence per image) and prints a table."""
import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image


def read_glb(path):
    data = Path(path).read_bytes()
    magic, version, length = struct.unpack_from('<III', data, 0)
    assert magic == 0x46546C67, 'not a GLB'
    off = 12; doc = None; binc = None
    while off < length:
        clen, ctype = struct.unpack_from('<II', data, off)
        chunk = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            doc = json.loads(chunk)
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return doc, binc


def image_bytes(doc, binc, idx):
    im = doc['images'][idx]
    bv = doc['bufferViews'][im['bufferView']]
    o = bv.get('byteOffset', 0)
    return binc[o:o + bv['byteLength']]


def main():
    glb, out, prefix = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    doc, binc = read_glb(glb)
    texs = doc.get('textures', [])
    done = set()
    for mi, m in enumerate(doc.get('materials', [])):
        pbr = m.get('pbrMetallicRoughness', {})
        bct = pbr.get('baseColorTexture')
        if bct is None:
            print('MAT', mi, m.get('name'), 'no base colour texture', json.dumps(m.get('extras', {}))[:80])
            continue
        src = texs[bct['index']]['source']
        raw = image_bytes(doc, binc, src)
        img = Image.open(io.BytesIO(raw))
        print('MAT', mi, m.get('name'), 'image', src, doc['images'][src].get('name'), img.size, img.mode,
              'texCoord', bct.get('texCoord', 0), 'extras', ','.join(m.get('extras', {}).keys())[:80])
        if src not in done:
            done.add(src)
            name = (m.get('name') or 'mat%d' % mi).replace('/', '_')
            img.convert('RGB').save(out / f'{prefix}__{name}__img{src}.png')
    for ii, im in enumerate(doc.get('images', [])):
        raw = image_bytes(doc, binc, ii)
        img = Image.open(io.BytesIO(raw))
        print('IMG', ii, im.get('name'), img.size, img.mode, len(raw))


main()
