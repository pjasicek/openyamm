#!/usr/bin/env python3
"""Copy of a part GLB whose node shows LOD<level> (for renders): lod_glb.py <in.glb> <level> <out.glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose
g = glb_pose.Glb(sys.argv[1])
level = int(sys.argv[2])
for n in g.json['nodes']:
    if 'mesh' in n:
        n['mesh'] = level
g.json['meshes'][0].pop('extras', None)
g.write(sys.argv[3])
