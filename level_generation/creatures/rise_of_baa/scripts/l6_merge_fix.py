#!/usr/bin/env python3
"""Lane L6 grip fixes: merge recorded fixes (l6_grip_apply.py JSONs) that were solved one after another into one fix
that goes from the original body to the final one: for each channel the last fix's target, and the first fix's
"expect" (a later fix's "expect" must equal the earlier fix's target for that channel, else exit 1). Per-key "keys"
and "rest_values" merge the same way; "rest" lists are joined. One fix applied once is then idempotent on its own
(the original and the final values are the only accepted inputs).
Usage: l6_merge_fix.py <out json> <fix json> [<fix json> ...]"""
import json
import sys
from pathlib import Path

import numpy as np

out, paths = sys.argv[1], sys.argv[2:]
merged = {'about': [], 'rotations': {}, 'translations': {}, 'rest': [], 'expect': {'rotations': {}, 'translations': {}},
          'keys': {}, 'expect_keys': {}, 'rest_values': {}, 'expect_rest_values': {}}


def close(x, y, rot):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.abs(x - y).max()
    if rot:
        d = min(d, np.abs(x + y).max())
    return d < 2e-3


for p in paths:
    f = json.loads(Path(p).read_text())
    merged['about'].append(f'{Path(p).name}: {f.get("about", "")}')
    for kind, rot in (('rotations', True), ('translations', False)):
        for n, v in f.get(kind, {}).items():
            ex = f.get('expect', {}).get(kind, {}).get(n)
            if n in merged[kind]:
                if ex is None or not close(ex, merged[kind][n], rot):
                    raise SystemExit(f'{p}: {kind} {n} expects a value the earlier fix does not give')
            else:
                merged['expect'][kind][n] = ex
            merged[kind][n] = v
    for clip, nodes in f.get('keys', {}).items():
        for n, paths_ in nodes.items():
            for path, v in paths_.items():
                ex = f.get('expect_keys', {}).get(clip, {}).get(n, {}).get(path)
                cur = merged['keys'].get(clip, {}).get(n, {}).get(path)
                if cur is not None:
                    if ex is None or not all(close(a, b, path == 'rotation') for a, b in zip(ex, cur)):
                        raise SystemExit(f'{p}: keys {clip} {n} {path} expect a value the earlier fix does not give')
                else:
                    merged['expect_keys'].setdefault(clip, {}).setdefault(n, {})[path] = ex
                merged['keys'].setdefault(clip, {}).setdefault(n, {})[path] = v
    for n, paths_ in f.get('rest_values', {}).items():
        for path, v in paths_.items():
            ex = f.get('expect_rest_values', {}).get(n, {}).get(path)
            if n in merged['rest_values'] and path in merged['rest_values'][n]:
                if ex is None or not close(ex, merged['rest_values'][n][path], path == 'rotation'):
                    raise SystemExit(f'{p}: rest {n} {path} expects a value the earlier fix does not give')
            else:
                merged['expect_rest_values'].setdefault(n, {})[path] = ex
            merged['rest_values'].setdefault(n, {})[path] = v
    for n in f.get('rest', []):
        if n not in merged['rest']:
            merged['rest'].append(n)
# a node whose rest is set from per-key data and from constants would clash: constants win for their own paths
merged['about'] = ' | '.join(merged['about'])
Path(out).write_text(json.dumps(merged) + '\n')
print('merged', len(paths), 'fixes ->', out, {k: len(v) for k, v in merged.items() if isinstance(v, (dict, list))})
