#!/usr/bin/env python3
"""Undo the shadow tuck at the feet. The tucks (shrink_shadow_lods.py for shadow LOD1, lod_repair's
splice_lods.tuck_shadow for LOD2/LOD3) push each shadow vertex 4-15 mm inward along the nearest LOD0 normal; on the
thin sandals a toe-top vertex then lies below the sole and the posed shadow levels cut the floor (shared gate
floor_penetration_mm 2-6 mm on shadow1-3 where the base passes). Every shadow vertex below FOOT_Y in bind space goes
back to the LOD0 vertex it came from (far LOD vertices are LOD0 vertices): among the LOD0 vertices within 16 mm (the
largest tuck is 15 mm), the one whose skin weights match best, then the nearest. Feet are small; their self-shadow
does not show. Usage: shadow_feet.py <in glb> <out glb> [mesh node]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shrink_shadow_lods import read_glb, view, write_glb  # noqa: E402

FOOT_Y = 0.10
REACH = 0.016


def dense_weights(doc, binary, primitive, count):
    joints = view(doc, binary, primitive['attributes']['JOINTS_0'])[0].astype(np.int64)
    weights_acc = doc['accessors'][primitive['attributes']['WEIGHTS_0']]
    weights = view(doc, binary, primitive['attributes']['WEIGHTS_0'])[0].astype(np.float64)
    if weights_acc['componentType'] != 5126:
        weights = weights / {5121: 255.0, 5123: 65535.0}[weights_acc['componentType']]
    out = np.zeros((len(joints), count))
    np.add.at(out, (np.repeat(np.arange(len(joints)), joints.shape[1]), joints.ravel()), weights.ravel())
    return out


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    name = sys.argv[3] if len(sys.argv) > 3 else 'Cleric'
    doc, binary = read_glb(src)
    node = next(n for n in doc['nodes'] if n.get('name') == name and 'mesh' in n)
    count = len(doc['skins'][node['skin']]['joints'])
    base = doc['meshes'][node['mesh']]
    ref = np.concatenate([view(doc, binary, p['attributes']['POSITION'])[0].astype(np.float64)
                          for p in base['primitives']])
    ref_w = np.concatenate([dense_weights(doc, binary, p, count) for p in base['primitives']])
    tree = cKDTree(ref)
    report = {}
    for level, mesh_index in enumerate(base['extras']['openyamm_shadow_lods']):
        if level == 0:
            continue
        for p in doc['meshes'][mesh_index]['primitives']:
            acc = p['attributes']['POSITION']
            pos, offset = view(doc, binary, acc)
            pos = pos.astype(np.float64)
            w = dense_weights(doc, binary, p, count)
            moved = []
            for i in np.nonzero(pos[:, 1] < FOOT_Y)[0]:
                cand = tree.query_ball_point(pos[i], REACH)
                if not cand:
                    continue
                cand = np.array(cand)
                diff = np.abs(ref_w[cand] - w[i]).sum(1) + np.linalg.norm(ref[cand] - pos[i], axis=1)
                j = cand[int(np.argmin(diff))]
                moved.append(float(np.linalg.norm(ref[j] - pos[i])))
                pos[i] = ref[j]
            binary[offset:offset + pos.size * 4] = pos.astype(np.float32).tobytes()
            a = doc['accessors'][acc]
            a['min'] = pos.min(0).tolist(); a['max'] = pos.max(0).tolist()
            report[doc['meshes'][mesh_index]['name']] = {'feet_vertices': len(moved),
                                                         'max_move_mm': round(max(moved, default=0) * 1000, 1)}
    write_glb(dst, doc, binary)
    print('SHADOW_FEET', json.dumps(report))


if __name__ == '__main__':
    main()
