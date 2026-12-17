#!/usr/bin/env python3
"""Lane F1: a grip json with the finger quaternions (and curl/clearance reports) of a new solve and every handle
placement field of the old one. Usage: merge_quats.py <old json> <new json> <out json>"""
import json
import sys

old, new = (json.load(open(p)) for p in sys.argv[1:3])
out = dict(old)
for k in ('quats', 'curl_deg', 'clearance_cm'):
    out[k] = new[k]
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print('merged', sys.argv[3], 'curl', new['curl_deg'])
