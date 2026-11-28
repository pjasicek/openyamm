#!/usr/bin/env python3
"""A reduced export is a drop-in replacement of its source: same nodes, scenes, materials, textures, samplers,
extensions, asset, mesh names/extras/materials and image bytes; only accessors and buffer views differ.
    dropin_check.py <source.glb> <reduced.glb>..."""
import hashlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose


def sig(path):
    g = glb_pose.Glb(path)
    d = dict(g.json)
    imgs = []
    for im in d.get('images', []):
        v = d['bufferViews'][im['bufferView']]
        o = v.get('byteOffset', 0)
        imgs.append((im.get('name'), im.get('mimeType'), hashlib.sha1(bytes(g.bin[o:o + v['byteLength']])).hexdigest()))
    meshes = [(m.get('name'), m.get('extras'), [(sorted(p['attributes']), p.get('material'), p.get('mode'))
                                                for p in m['primitives']]) for m in d['meshes']]
    keys = {k: d.get(k) for k in ('nodes', 'scenes', 'scene', 'materials', 'textures', 'samplers', 'extensionsUsed',
                                  'extensions', 'asset', 'animations', 'skins')}
    return keys, imgs, meshes


for src, red in zip(sys.argv[1::2], sys.argv[2::2]):
    a, b = sig(src), sig(red)
    ok = a == b
    print('OK  ' if ok else 'DIFF', Path(red).name, '' if ok else [n for n, x, y in zip(('json', 'images', 'meshes'), a, b) if x != y])
