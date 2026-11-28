#!/usr/bin/env python3
"""Check standing approaches and sight lines to Cinder's cages against the installed rendered and collision meshes."""
import argparse
import json
from pathlib import Path

import numpy as np

from grounding import ground, lod_levels, rendered_heights


def local_geometry(native, meshes, assets, chests):
    visible = {entity: [] for entity in chests}
    solid = {entity: [] for entity in chests}
    obstacles = {entity: [] for entity in chests}

    def add(triangles, table, name, own_entity=None):
        if not len(triangles):
            return
        low, high = triangles.min(1), triangles.max(1)
        for entity, centre in chests.items():
            if entity == own_entity:
                continue
            nearby = (high > centre - [580, 580, 480]).all(1) & (low < centre + [580, 580, 650]).all(1)
            if not np.any(nearby):
                continue
            table[entity].append(triangles[nearby])
            if table is visible:
                # The fitted bowl and both leaves reach ±83 east, ±115 north and 125 up over the four LODs.
                sweep = (high > centre - [85, 120, .5]).all(1) & (low < centre + [85, 120, 160]).all(1)
                if np.any(sweep):
                    obstacles[entity].append([name, int(sweep.sum())])

    for mesh in meshes:
        triangles = lod_levels(assets / mesh['model'])[0][1]
        for placement in mesh['placements']:
            matrix = np.asarray(placement['matrix']).reshape(4, 4).T
            entity = placement['entity']
            add(triangles @ matrix[:3, :3].T + matrix[:3, 3], visible, f"{Path(mesh['model']).name}.{entity}", entity)

    for model in native['bmodels']:
        vertices = np.asarray(model['vertices'])
        rendered, collision = [], []
        for face in model['faces']:
            indices = face['vertices']
            triangles = [vertices[[indices[0], a, b]] for a, b in zip(indices[1:], indices[2:])]
            if not face['attributes'] & 0x2000:  # FaceAttribute::Invisible
                rendered.extend(triangles)
            if not face['attributes'] & 0x20000000:  # FaceAttribute::Untouchable
                collision.extend(triangles)
        add(np.asarray(rendered), visible, model['name'])
        add(np.asarray(collision), solid, model['name'])
    return visible, solid, obstacles


def segment_blocker(groups):
    if not groups:
        return lambda _a, _b: False
    triangles = np.concatenate(groups)
    low, high = triangles.min(1), triangles.max(1)
    a = triangles[:, 0]
    edge1, edge2 = triangles[:, 1] - a, triangles[:, 2] - a

    def blocked(start, end):
        # Möller–Trumbore, double sided. Keep intersections within the finite segment.
        candidates = (high >= np.minimum(start, end)).all(1) & (low <= np.maximum(start, end)).all(1)
        direction = end - start
        e1, e2 = edge1[candidates], edge2[candidates]
        cross = np.cross(direction, e2)
        det = np.einsum('ij,ij->i', cross, e1)
        valid = abs(det) > 1e-7
        if not np.any(valid):
            return False
        origin = start - a[candidates][valid]
        q = np.cross(origin, e1[valid])
        u = np.einsum('ij,ij->i', cross[valid], origin) / det[valid]
        v = (q @ direction) / det[valid]
        distance = np.einsum('ij,ij->i', q, e2[valid]) / det[valid]
        return np.any((u >= 0) & (v >= 0) & (u + v <= 1) & (distance >= 0) & (distance <= 1))

    return blocked


def walk_clear(centre, direction, heights, blocked):
    path = centre[:2] + np.arange(130, 481, 35)[:, None] * direction
    if np.any(abs(np.diff(ground(heights, path))) >= 35 * .6):
        return False
    # The standing party has a 37-unit collision radius. Follow the ground at both shoulders and the centre.
    sideways = np.array([-direction[1], direction[0]])
    for offset in (-37, 0, 37):
        xy = path + offset * sideways
        track = np.column_stack((xy, ground(heights, xy)))
        for height in (25, 85, 150):
            lift = np.array([0, 0, height])
            if any(blocked(a + lift, b + lift) for a, b in zip(track[:-1], track[1:])):
                return False
    return True


def terrain_blocks(start, end, surfaces):
    # Within a terrain triangle the ray and the ground are both linear. Test its intersections with the
    # grid's two axes and NW–SE diagonals to cover the whole segment, including the smoothed render meshes.
    cell = start[:2] * [1 / 512, -1 / 512] + 64
    delta = (end[:2] - start[:2]) * [1 / 512, -1 / 512]
    for steps, surface in enumerate(surfaces, 1):
        cuts = [0., 1.]
        for origin, change in zip([*cell, cell[0] - cell[1]], [*delta, delta[0] - delta[1]]):
            if abs(change) < 1e-9:
                continue
            first, last = sorted((origin * steps, (origin + change) * steps))
            borders = np.arange(np.ceil(first), np.floor(last) + 1)
            cuts.extend((borders / steps - origin) / change)
        locations = start + np.asarray(cuts)[:, None] * (end - start)
        if np.any(locations[:, 2] < ground(surface, locations[:, :2])):
            return True
    return False


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('native', 'placements', 'assets', 'out'):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    native = json.loads(args.native.read_text())['map']
    meshes = json.loads(args.placements.read_text())['models']
    terrain = native['terrain']
    heights = np.asarray(terrain['height_map']).reshape(128, 128) * terrain['height_scale']
    surfaces = [rendered_heights(heights, steps) for steps in range(1, 9)]
    cage, = [mesh for mesh in meshes if mesh['model'].endswith('/hh_spoils_cage.glb')]
    chests = {p['entity']: np.asarray(p['matrix'][12:15]) for p in cage['placements']}
    visible, solid, obstacles = local_geometry(native, meshes, args.assets, chests)
    rows = []
    for entity, centre in chests.items():
        seen, wall = segment_blocker(visible[entity]), segment_blocker(solid[entity])
        sight, walk = {}, []
        for angle in range(0, 360, 5):
            direction = np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))])
            if walk_clear(centre, direction, heights, wall):
                walk.append(angle)
            for radius in (160, 240, 340, 480):
                xy = centre[:2] + radius * direction
                eye = np.r_[xy, ground(heights, xy[None, :])[0] + 164]
                for height in (40, 75):
                    rays = sight.setdefault(f'{radius}/{height}', [])
                    target = centre + [0, 0, height]
                    if not seen(eye, target) and not terrain_blocks(eye, target, surfaces):
                        rays.append(angle)
        usable = sorted(set(walk) & set(sight['480/40']) & set(sight['340/75']))
        rows.append({'entity': entity, 'xyz': centre.astype(int).tolist(), 'part_sweep_obstacles': obstacles[entity],
                     'clear_walk_angles': walk, 'clear_sight_angles': sight, 'approach_and_view_angles': usable})
        print(f"{entity}  sweep obstacles {len(obstacles[entity])}  walk {len(walk)}/72"
              f"  bowl visible at 480 units {len(sight['480/40'])}/72  walk and view {len(usable)}/72")
    args.out.write_text(json.dumps(rows, indent=2) + '\n')


if __name__ == '__main__':
    main()
