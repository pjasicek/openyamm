#!/usr/bin/env python3
"""bind.py <actors.yml in> <out>: this model's three rows (Archer A, B, C) with the new blow, strides, head-turn limits (look_gate.py), bow and arrow. Text edit, everything else byte for byte; other rows that use the old bow and arrow stay."""
import re, sys
s = open(sys.argv[1]).read(); n = 0
def row(m):
    global n; t = m[0]
    if 'models/mm7_m154.glb' not in t or not re.match(r'- descriptor: Archer [ABC]\n', t): return t
    n += 1
    for a, b, k in ((r'(?<=\n    stride_length: )[\d.]+', '1.411', 1), (r'(?<=run_stride_length: )[\d.]+', '2.151', 1), (r'(?<=impact: )[\d.]+', '0.8', 3), (r'max_yaw_degrees: 60', 'max_yaw_degrees: 40', 1), (r'max_pitch_degrees: 35', 'max_pitch_degrees: 5\n      min_pitch_degrees: 0', 1), (r'mm7_m154_bow\.glb', 'mm7_m154_bow_opus.glb', 1), (r'mm7_m154_arrow\.glb', 'mm7_m154_arrow_opus.glb', 1)):
        t, c = re.subn(a, b, t); assert c == k, (a, c)
    return t
s = re.sub(r'- descriptor:.*?(?=\n- descriptor:|\n\n?# |\Z)', row, s, flags=re.S); assert n == 3, n
open(sys.argv[2], 'w').write(s)
