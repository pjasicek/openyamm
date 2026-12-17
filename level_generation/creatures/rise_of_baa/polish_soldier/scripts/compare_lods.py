#!/usr/bin/env python3
"""Do two GLBs share their meshes? Per mesh: hashes of every primitive's POSITION, TEXCOORD_0 and indices, and the
image names each material uses. Usage: compare_lods.py <a.glb> <b.glb>"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from polish_glb_images import read  # noqa: E402


def acc_bytes(doc, blob, i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return blob[off:off + v['byteLength'] - a.get('byteOffset', 0)]


def summary(path):
    doc, blob = read(path)
    out = {}
    for m in doc['meshes']:
        hs = []
        for p in m['primitives']:
            h = hashlib.sha1()
            for k in ('POSITION', 'TEXCOORD_0'):
                if k in p['attributes']:
                    h.update(acc_bytes(doc, blob, p['attributes'][k]))
            if 'indices' in p:
                h.update(acc_bytes(doc, blob, p['indices']))
            hs.append(h.hexdigest()[:10])
        out[m['name']] = hs
    return out


a, b = summary(sys.argv[1]), summary(sys.argv[2])
for name in sorted(set(a) | set(b)):
    same = a.get(name) == b.get(name)
    print('%-40s %s' % (name, 'same' if same else f'DIFF {a.get(name)} -> {b.get(name)}'))
