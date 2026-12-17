#!/usr/bin/env python3
"""Crossbowman (lane L6b): drop accessors and buffer views nothing references (left behind by xb_hide.py's split
and the clip rewrites). Usage: xb_compact.py <in glb> <out glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_glbio  # noqa: E402
import xb_retarget as xr  # noqa: E402

g = xr.gp.Glb(sys.argv[1])
n0 = (len(g.json['accessors']), len(g.bin))
xb_glbio.compact(g)
g.write(sys.argv[2])
print('COMPACT accessors', n0[0], '->', len(g.json['accessors']), '| bytes', n0[1], '->', len(g.bin))
