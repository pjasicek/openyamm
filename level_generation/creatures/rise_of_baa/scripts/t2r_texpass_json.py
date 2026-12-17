#!/usr/bin/env python3
"""T -> R phase, lane B1: write a family's texpass.json (called by t2r_b1_texpass.sh).
Usage: t2r_texpass_json.py <out json> <family> <stem> <world> <layout mesh> <head factor>"""
import json
import sys

out, f, s, w, mesh, hf = sys.argv[1:]
json.dump({
    'comment': f'rob_{f} (R of {s}, T -> R phase lane B1, 2026-12-12): texpass toolkit config. The whole LOD0 body '
               f'(head included) on one new uv_atlas layout at 2048, head factor {hf}. targets names the base the copy '
               f'started from (work/before_texpass/{s}.glb, staged by rise_of_baa/scripts/t2r_b1_texpass.sh); '
               f'nothing is installed to {w}.',
    'targets': [[w, s]], 'layout_meshes': [mesh], 'head_bones': ['B_Head'], 'head_factor': float(hf),
    'group_factors': {}, 'head_upload': False, 'no_ao_meshes': [], 'ao_reach': 0.03, 'layout': 'work/uv_rob1.npz',
}, open(out, 'w'), indent=1)
