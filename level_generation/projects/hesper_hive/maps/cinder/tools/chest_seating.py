#!/usr/bin/env python3
"""Measure Cinder's installed chest soles and open loot chambers against every rendered terrain subdivision."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import label

from grounding import ground, lod_levels, rendered_heights, support


def chamber_floor(triangles, scale):
    """Cast one downward ray per world unit through the installed fixed bowl, then flood its inside from the centre."""
    triangles = triangles * scale
    dx, dz = np.ceil(np.abs(triangles[:, :, [0, 2]]).max(axis=(0, 1))).astype(int)
    height = np.full((2 * dz + 1, 2 * dx + 1), -np.inf)
    for tri in triangles:
        a, b, c = tri
        ab, ac = b - a, c - a
        det = ab[0] * ac[2] - ab[2] * ac[0]
        if abs(det) < 1e-8:
            continue
        left, top = np.ceil(tri[:, [0, 2]].min(0)).astype(int)
        right, bottom = np.floor(tri[:, [0, 2]].max(0)).astype(int)
        if right < left or bottom < top:
            continue
        x = np.arange(left, right + 1)[None, :] - a[0]
        z = np.arange(top, bottom + 1)[:, None] - a[2]
        u, v = (x * ac[2] - z * ac[0]) / det, (ab[0] * z - ab[2] * x) / det
        hit = (u >= -1e-8) & (v >= -1e-8) & (u + v <= 1 + 1e-8)
        window = height[top+dz:bottom+dz+1, left+dx:right+dx+1]
        np.maximum(window, np.where(hit, a[1] + u * ab[1] + v * ac[1], -np.inf), out=window)
    # The solid rim stands 42–51 world units high at scale 80. At 40 the continuous inner basin is isolated
    # from the outside of the feet even at the coarsest LOD. Include every interior shelf below that rim.
    regions, _ = label(np.isfinite(height) & (height < .50 * scale))
    inside = regions[dz, dx]
    assert inside, 'the bowl centre must be inside the open chamber'
    z, x = np.where(regions == inside)
    return np.column_stack((x - dx, height[z, x], z - dz)) / scale


def audit(heights, mesh, assets):
    path = assets / mesh['model']
    scale = round(np.linalg.norm(np.array(mesh['placements'][0]['matrix']).reshape(4, 4)[1, :3]), 4)
    levels = lod_levels(path)
    feet = [support(path, scale, lod)[0] for lod, *_ in levels]
    chambers = [chamber_floor(triangles, scale) for _, triangles, *_ in levels]
    rows = []
    for sub in range(1, 9):
        terrain = rendered_heights(heights, sub)
        for inst in mesh['placements']:
            matrix = np.array(inst['matrix']).reshape(4, 4).T
            assert np.isclose(np.linalg.norm(matrix[:3, 1]), scale)
            for lod, (sole, floor) in enumerate(zip(feet, chambers)):
                def clearance(points):
                    world = points @ matrix[:3, :3].T + matrix[:3, 3]
                    return world[:, 2] - ground(terrain, world[:, :2])
                contact, cavity = clearance(sole), clearance(floor)
                rows.append({'entity': inst['entity'], 'lod': lod, 'subdivision': sub,
                             'origin_z': int(matrix[2, 3]), 'largest_foot_gap': round(float(contact.max()), 3),
                             'deepest_foot': round(float(contact.min()), 3),
                             'minimum_chamber_clearance': round(float(cavity.min()), 3),
                             'covered_chamber_samples': int(np.count_nonzero(cavity < 0)),
                             'chamber_samples': len(cavity)})
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('native', 'placements', 'assets', 'out'):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    terrain = json.loads(args.native.read_text())['map']['terrain']
    heights = np.asarray(terrain['height_map']).reshape(128, 128) * terrain['height_scale']
    mesh, = [m for m in json.loads(args.placements.read_text())['models'] if m['model'].endswith('/hh_spoils_cage.glb')]
    rows = audit(heights, mesh, args.assets)
    args.out.write_text(json.dumps(rows, indent=2) + '\n')
    for entity in sorted({r['entity'] for r in rows}):
        group = [r for r in rows if r['entity'] == entity]
        print(f"{entity}  z {group[0]['origin_z']:4}  largest foot gap {max(r['largest_foot_gap'] for r in group):7.3f}"
              f"  deepest foot {min(r['deepest_foot'] for r in group):7.3f}"
              f"  chamber clearance {min(r['minimum_chamber_clearance'] for r in group):7.3f}"
              f"  max covered chamber {max(r['covered_chamber_samples']/r['chamber_samples'] for r in group):6.1%}")


if __name__ == '__main__':
    main()
