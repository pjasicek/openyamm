#!/usr/bin/env python3
"""C-13 Bloomstag: collapse the ruff and moss cards the detached-parts audit still finds lifting, unseen, keeping
their faces (the paid layout_v1's face count and order). Plain python3, after rig_anim.py:

    scripts/collapse_cards.py <audit json> <export glb the audit read> <rig version in> <rig version out>

The audit's parts are component ids of the export's LOD0 (claude_shared/detached_parts_audit.py welds and labels them);
their bind centres are found there, and the rig GLB's component of 12 triangles or fewer whose centre lies within
1 cm of one collapses to that centre (as kr_shared/chips.py does for numpy rigs). rig_v2 (per-vertex card weights)
left 22 of 429 cards lifting 5-31 mm, several already floating at bind: weights cannot seat those.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(SHARED / 'floor'))
from detached_parts_audit import Creature  # noqa: E402


def main():
    audit_path, export_glb, version_in, version_out = sys.argv[1:5]
    audit = json.loads(Path(audit_path).read_text())[0]
    export = Creature(export_glb)
    centres = []
    for key in audit['parts']:
        faces = export.tri_comp == int(key)
        centres.append(export.rest[np.unique(export.tris[faces])].mean(0))
    centres = np.array(centres)
    src = PROJECT / 'work' / version_in / 'kr_bloomstag_rig.glb'
    out_dir = PROJECT / 'work' / version_out
    out_dir.mkdir(parents=True, exist_ok=True)
    rig = Creature(src)
    sizes = np.bincount(rig.tri_comp)
    rig_centres = np.array([rig.rest[np.unique(rig.tris[rig.tri_comp == k])].mean(0) for k in range(rig.ncomp)])
    reach = 0.01 * float(np.ptp(rig.rest, axis=0).max()) / 1.7     # 1 cm on a body about 1.7 m long
    chosen = []
    for c in centres:
        d = np.linalg.norm(rig_centres - c, axis=1)
        d[sizes > 12] = np.inf
        k = int(np.argmin(d))
        if d[k] <= reach:
            chosen.append(k)
    print(f'COLLAPSE {len(chosen)} of {len(centres)} audit parts matched in {src.name}')
    positions = rig.rest.copy()
    for k in chosen:
        verts = np.unique(rig.tris[rig.tri_comp == k])
        positions[verts] = positions[verts].mean(0)
    # Write the collapsed positions back, primitive by primitive, as new accessors.
    glb = rig.glb
    offset = 0
    for prim_entry in rig.model.primitives:
        n = len(prim_entry['positions'])
        node = glb.json['nodes'][prim_entry['node']]
        mesh = glb.json['meshes'][node['mesh']]
        for primitive in mesh['primitives']:
            if len(glb.accessor(primitive['attributes']['POSITION'])) == n:
                index = glb.append_accessor(positions[offset:offset + n].astype(np.float32), 'VEC3')
                accessor = glb.json['accessors'][index]
                accessor['min'] = positions[offset:offset + n].min(0).tolist()
                accessor['max'] = positions[offset:offset + n].max(0).tolist()
                primitive['attributes']['POSITION'] = index
                break
        offset += n
    glb.write(out_dir / 'kr_bloomstag_rig.glb')
    for name in ('info.json',):
        if (PROJECT / 'work' / version_in / name).exists():
            shutil.copy(PROJECT / 'work' / version_in / name, out_dir / name)
    (out_dir / 'collapsed.json').write_text(json.dumps({'from': version_in, 'audit': audit_path,
                                                        'components': chosen}, indent=1) + '\n')
    print('WROTE', out_dir / 'kr_bloomstag_rig.glb')


if __name__ == '__main__':
    main()
