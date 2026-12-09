#!/usr/bin/env python3
"""Make a finished prop one rigid mesh node (so a whole-model clip can move it, ANIMATED_DECORATIONS.md): every other
mesh node of the scene (the hanging basket's untextured chains, which have no LODs) is added as primitives to the base
mesh and to each of its LOD meshes (`openyamm_lods`), and its node is removed. Other nodes must have identity
transforms. No Blender. Usage: merge_nodes.py <export.glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'creatures/claude_shared/floor'))
from glb_pose import Glb  # noqa: E402


def main(path):
    glb = Glb(path)
    doc = glb.json
    nodes = doc['nodes']
    base = next(i for i, n in enumerate(nodes) if 'mesh' in n and doc['meshes'][n['mesh']].get('extras', {}).get('openyamm_lods'))
    base_mesh = nodes[base]['mesh']
    targets = [base_mesh] + list(doc['meshes'][base_mesh]['extras']['openyamm_lods'])
    others = [i for i, n in enumerate(nodes) if i != base and 'mesh' in n]
    for i in others:
        n = nodes[i]
        assert all(k not in n for k in ('rotation', 'scale', 'matrix')) and np.allclose(n.get('translation', [0, 0, 0]), 0), \
            f'node {n.get("name")} is not at identity'
        for m in targets:
            doc['meshes'][m]['primitives'].extend(dict(p) for p in doc['meshes'][n['mesh']]['primitives'])
    keep = [i for i in range(len(nodes)) if i not in others]
    remap = {old: new for new, old in enumerate(keep)}
    doc['nodes'] = [nodes[i] for i in keep]
    for scene in doc.get('scenes', []):
        scene['nodes'] = [remap[i] for i in scene['nodes'] if i in remap]
    for node in doc['nodes']:
        if 'children' in node:
            node['children'] = [remap[c] for c in node['children'] if c in remap]
    # Meshes no node uses any more stay referenced only if they are LODs; drop the merged ones from the file.
    used = {n['mesh'] for n in doc['nodes'] if 'mesh' in n} | set(targets)
    old_meshes = doc['meshes']
    order = [m for m in range(len(old_meshes)) if m in used]
    mremap = {old: new for new, old in enumerate(order)}
    doc['meshes'] = [old_meshes[m] for m in order]
    for n in doc['nodes']:
        if 'mesh' in n:
            n['mesh'] = mremap[n['mesh']]
    for m in doc['meshes']:
        if m.get('extras', {}).get('openyamm_lods'):
            m['extras']['openyamm_lods'] = [mremap[x] for x in m['extras']['openyamm_lods']]
    glb.write(path)
    print('MERGED', path, 'nodes', len(doc['nodes']), 'primitives a level', len(doc['meshes'][doc['nodes'][0]['mesh']]['primitives']))


if __name__ == '__main__':
    main(sys.argv[1])
