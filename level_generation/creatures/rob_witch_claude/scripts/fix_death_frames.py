#!/usr/bin/env python3
"""A grip_audit_gate.py JSON's frames of one clip between two times: offset, angle, fails (fix lane, 2026-12-12).
    fix_death_frames.py <gate json> <clip> <t0> <t1>"""
import json
import sys

r = json.load(open(sys.argv[1]))
t0, t1 = float(sys.argv[3]), float(sys.argv[4])
for fr in r['clips'][sys.argv[2]]['frames']:
    if t0 <= fr['t'] <= t1:
        print(f"{fr['t']:.4f} off {fr['offset_cm']:6.2f} ang {fr.get('angle_deg', fr.get('ang_deg', '-'))} fails {fr['fails']}")
