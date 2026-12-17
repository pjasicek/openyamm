#!/usr/bin/env python3
"""Count each failing check over the frames of grip_audit_gate.py jsons (all frames; hidden/no-handle skipped).
Usage: fail_counts.py <gate json> [...]"""
import collections
import json
import sys

for p in sys.argv[1:]:
    r = json.load(open(p))
    c = collections.Counter(x for cl in r['clips'].values() for f in cl['frames'] for x in f.get('fails', []))
    n = sum(len(cl['frames']) for cl in r['clips'].values())
    print(p.split('/')[-1], n, 'frames', dict(c))
