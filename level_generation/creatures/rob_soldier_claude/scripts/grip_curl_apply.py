#!/usr/bin/env python3
"""Write a body GLB with the right-hand finger and thumb offsets baked into every clip's digit rotation keys
(grip_curl.py: constant offsets about each segment's axes taken at the clip's first key of the INPUT, so always start
from the uncorrected export). Nothing else changes (meshes, skins, materials, other channels); the edited rotation
accessors are float32 and not shared (grip_finger_channels.py).
Usage: grip_curl_apply.py <in glb> <out glb> <curl json>
curl json: {"Index": [a1, a2, a3], ..., "Thumb": {"1": {"flex": a, "swing": b, "twist": c}, "2": {...}}} degrees"""
import json
import sys

import numpy as np

import grip_audit_lib as G
import grip_curl

src, dst, cj = sys.argv[1:4]
angles = grip_curl.parse(json.load(open(cj)))
rig = G.Rig(src, G.HERE / 'export' / 'rob_soldier_spear.glb')
g = rig.g
names = rig.names
axes_by_clip = {a['name']: grip_curl.local_axes(rig, a['name']) for a in g.json['animations']}   # before any edit
seen = set()
n_keys = 0
for anim in g.json['animations']:
    offs = grip_curl.offsets(angles, axes_by_clip[anim['name']])
    for ch in anim['channels']:
        node = names[ch['target']['node']]
        if ch['target']['path'] != 'rotation':
            continue
        key = next((k for k in offs if node == f'Bip01 R {k[0]}{k[1]}'), None)
        if key is None:
            continue
        ai = anim['samplers'][ch['sampler']]['output']
        assert ai not in seen, 'shared rotation accessor'
        seen.add(ai)
        a = g.json['accessors'][ai]
        assert a['componentType'] == 5126 and a['type'] == 'VEC4' and 'sparse' not in a
        view = g.json['bufferViews'][a['bufferView']]
        start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = view.get('byteStride', 0) or 16
        arr = np.ndarray((a['count'], 4), np.float32, buffer=g.bin, offset=start, strides=(stride, 4))
        for i in range(a['count']):
            q = arr[i].astype(float)
            q = grip_curl.qmul(q / np.linalg.norm(q), offs[key])
            arr[i] = (q / np.linalg.norm(q)).astype(np.float32)
        if 'min' in a:
            a['min'] = arr.min(0).tolist()
            a['max'] = arr.max(0).tolist()
        n_keys += a['count']
g.write(dst)
print('angles', angles, 'channels', len(seen), 'keys', n_keys, '->', dst)
