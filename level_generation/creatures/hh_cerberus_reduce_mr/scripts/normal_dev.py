#!/usr/bin/env python3
"""Median / p90 angle between each stored vertex normal and the face normals of its faces, per colour LOD of the body
node: how far a GLB's shading normals are from its geometry. Usage: normal_dev.py <glb> [node]"""
import sys
import numpy as np
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__file__), '../../claude_shared/floor'))
from glb_pose import Glb
g = Glb(sys.argv[1]); d = g.json; node = sys.argv[2] if len(sys.argv) > 2 else 'Cerberus'
mi = next(n['mesh'] for n in d['nodes'] if n.get('name') == node)
mesh = d['meshes'][mi]
for level, idx in enumerate([mi] + mesh.get('extras', {}).get('openyamm_lods', [])):
    angs = []
    for p in d['meshes'][idx]['primitives']:
        if d['materials'][p['material']]['name'].startswith('MawGlow'):
            continue
        v = g.accessor(p['attributes']['POSITION']).astype(float); n = g.accessor(p['attributes']['NORMAL']).astype(float)
        f = g.accessor(p['indices']).astype(int).reshape(-1, 3)
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        angs.append(np.degrees(np.arccos(np.clip((n[f] * fn[:, None]).sum(2), -1, 1))).ravel())
    a = np.concatenate(angs)
    print(f'LOD{level}: corner normal vs face normal median {np.median(a):.1f} p90 {np.percentile(a, 90):.1f} >90deg {(a > 90).mean() * 100:.2f}%')
