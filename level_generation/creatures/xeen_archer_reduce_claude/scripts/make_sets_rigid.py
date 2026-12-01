#!/usr/bin/env python3
"""Sets for a rigid attachment's LOD0 (mpqem.py format): nothing kept, one group, unless KEEP_ABOVE / KEEP_BELOW (glTF y,
metres in the attachment's joint space) name a band of faces to keep exactly. Usage: make_sets_rigid.py <glb> <label>"""
import os
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
import bglbio as gb  # noqa: E402
doc, b = gb.read(sys.argv[1]); node = next(n for n in doc['nodes'] if 'mesh' in n)
T = np.concatenate([p['T'] for p in gb.prims(doc, b, node['mesh'])])
keep = np.zeros(len(T), bool)
np.savez(HERE / f'work/glb_sets_{sys.argv[2]}.npz', keep=keep, group=np.zeros(len(T), np.int64),
         lining=np.zeros(len(T), bool), lined=np.zeros(len(T), bool))
print('SETS', sys.argv[2], node['name'], len(T), 'kept', int(keep.sum()))
