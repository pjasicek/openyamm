#!/usr/bin/env python3
"""Lane L6: where two GLBs differ: JSON chunk (first differing paths, up to 20) and BIN chunk (length, first
differing byte offsets mapped to bufferViews).
Usage: l6_json_diff.py <a glb> <b glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

A, B = Glb(sys.argv[1]), Glb(sys.argv[2])
diffs = []


def walk(x, y, path):
    if len(diffs) >= 20:
        return
    if type(x) is not type(y):
        diffs.append(f'{path}: type {type(x).__name__} vs {type(y).__name__}')
    elif isinstance(x, dict):
        for k in sorted(set(x) | set(y)):
            if k not in x or k not in y:
                diffs.append(f'{path}.{k}: only in {"b" if k not in x else "a"}')
            else:
                walk(x[k], y[k], f'{path}.{k}')
    elif isinstance(x, list):
        if len(x) != len(y):
            diffs.append(f'{path}: length {len(x)} vs {len(y)}')
        for i, (u, v) in enumerate(zip(x, y)):
            walk(u, v, f'{path}[{i}]')
    elif x != y:
        diffs.append(f'{path}: {x!r} vs {y!r}')


walk(A.json, B.json, '')
print('JSON differences:', len(diffs))
for d in diffs:
    print(' ', d)
a, b = np.frombuffer(bytes(A.bin), np.uint8), np.frombuffer(bytes(B.bin), np.uint8)
print('BIN lengths', len(a), len(b))
n = min(len(a), len(b))
idx = np.flatnonzero(a[:n] != b[:n])
print('BIN differing bytes', len(idx))
views = A.json['bufferViews']
hit = {}
for i in idx[:100000]:
    for k, v in enumerate(views):
        o = v.get('byteOffset', 0)
        if o <= i < o + v['byteLength']:
            hit[k] = hit.get(k, 0) + 1
            break
print('by bufferView', dict(list(hit.items())[:20]))
