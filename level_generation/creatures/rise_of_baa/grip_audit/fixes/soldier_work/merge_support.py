#!/usr/bin/env python3
"""Merge the per-clip .support.json reports of chained support_hand_rob.py passes (later files add their clips).
Usage: merge_support.py <out json> <in json> [...]"""
import json
import sys
from pathlib import Path

out = {'passes': [], 'clips': {}}
for p in sys.argv[2:]:
    r = json.loads(Path(p).read_text())
    out['passes'].append({k: r[k] for k in ('body', 'props', 'fist')})
    out['clips'].update(r['clips'])
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
print('MERGED', sys.argv[1], sorted(out['clips']))
