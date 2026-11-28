#!/usr/bin/env python3
"""Measure the native terrain under the solid feet of Cinder Reach's models.

Use an `oymap export` JSON and the game's `--headless-export-decoration-models` JSON.
Both exports, the scene sidecar and the GLBs must come from the same installed map.
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import minimum_filter
import yaml

REPO = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO / 'tools/xeen'))
from check_open_interiors import lod_levels
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model


def ground(heights, xy):
    """Interpolate the NW–SE triangle split on a native or subdivided height grid."""
    steps = (len(heights) - 1) // 127
    grid = np.clip(xy * [1 / 512, -1 / 512] + 64, 0, 127) * steps
    indices = np.minimum(np.floor(grid).astype(int), len(heights) - 2)
    x, y = indices.T
    u, v = (grid - indices).T
    nw, ne, sw, se = heights[y, x], heights[y, x+1], heights[y+1, x], heights[y+1, x+1]
    return np.where(u >= v, nw + u*(ne-nw) + v*(se-ne), nw + v*(sw-nw) + u*(se-sw))


def rendered_heights(heights, steps):
    """World-space vertices used by OutdoorTerrainMaterials at full terrain smoothing."""
    if steps == 1:
        return heights
    steps_grid = np.arange(127 * steps + 1) / steps
    x, y = np.meshgrid(steps_grid, steps_grid)
    ix, iy = np.minimum(x.astype(int), 126), np.minimum(y.astype(int), 126)
    u, v = x - ix, y - iy

    def corner(dx, dy):
        return heights[np.clip(iy + dy, 0, 127), np.clip(ix + dx, 0, 127)]

    def cubic(a, b, c, d, t):
        return .5 * (2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t*t*t)

    nw, ne, sw, se = (corner(dx, dy) for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)])
    native = np.where(u >= v, nw + u*(ne-nw) + v*(se-ne), nw + v*(sw-nw) + u*(se-sw))
    rows = [cubic(*(corner(dx, dy) for dx in (-1, 0, 1, 2)), u) for dy in (-1, 0, 1, 2)]
    lo = np.minimum.reduce([nw, ne, sw, se]) - 16
    hi = np.maximum.reduce([nw, ne, sw, se]) + 16
    curved = np.clip(cubic(*rows, v), lo, hi)
    return native + 32 * np.tanh((curved - native) / 32)


@lru_cache(maxsize=None)
def support(path, scale, lod=0, shell=None):
    # Rasterize the true underside from below. Normals on the first hit distinguish a pressure face from a vertical
    # fillet. At a pointed foot the lowest three native units also carry weight even if every adjacent face slopes.
    levels = lod_levels(path)
    def solid(level):
        triangles = levels[level][1]
        if shell:
            burst = np.array(['burst' in material for material in levels[level][3]])
            triangles = triangles[burst if shell == 'Husk' else ~burst]
        return triangles * scale
    triangles = solid(lod)
    low = triangles[:, :, 1].min()
    # A coarse sliver can extend below the intended foot. Its presence does not remove other feet from the audit.
    near = solid(0)[:, :, 1]
    datum = near.min()
    band = np.clip(np.ptp(near) * .035, 8, 32)
    triangles = triangles[triangles[:, :, 1].min(1) <= datum + band]
    step = 4
    x0, y0 = np.floor(triangles[:, :, [0, 2]].min(axis=(0, 1))/step).astype(int)
    x1, y1 = np.ceil(triangles[:, :, [0, 2]].max(axis=(0, 1))/step).astype(int)
    depth = np.full((y1-y0+1, x1-x0+1), np.inf)
    upness = np.zeros_like(depth)
    for tri in triangles:
        a, b, c = tri
        ab, ac = b-a, c-a
        normal = np.cross(ab, ac)
        det = ab[0]*ac[2] - ab[2]*ac[0]
        if abs(det) < 1e-7:
            continue
        left, north = np.ceil(tri[:, [0, 2]].min(0)/step).astype(int)
        right, south = np.floor(tri[:, [0, 2]].max(0)/step).astype(int)
        if right < left or south < north:
            continue
        x = np.arange(left, right+1)[None, :]*step - a[0]
        y = np.arange(north, south+1)[:, None]*step - a[2]
        u = (x*ac[2] - y*ac[0])/det
        v = (ab[0]*y - ab[2]*x)/det
        z = a[1] + u*ab[1] + v*ac[1]
        window = np.s_[north-y0:south-y0+1, left-x0:right-x0+1]
        closer = (u >= 0) & (v >= 0) & (u+v <= 1) & (z < depth[window])
        depth[window][closer] = z[closer]
        upness[window][closer] = abs(normal[1])/np.linalg.norm(normal)
    # Keep local soles and tips. A raised bevel beside a lower flat sole is an intentional underside recess.
    surrounding = minimum_filter(depth, size=25, mode='constant', cval=np.inf)
    bearing = (depth <= datum+band) & (depth <= surrounding+3) & ((upness >= .55) | (depth <= low+3))
    y, x = np.where(bearing)
    points = np.column_stack(((x+x0)*step, depth[y, x], (y+y0)*step))
    # Preserve a narrow tip between grid rays. These points are on the very bottom skin of the actual mesh.
    tips = triangles.reshape(-1, 3)
    points = np.concatenate((points, tips[tips[:, 1] <= low+1]))
    return points / scale, low / scale


def measure(label, index, p, base, xy, heights):
    clearance = base - ground(heights, xy)
    i = clearance.argmax()
    return {'name':label, 'index':int(index), 'xyz':np.round(p, 1).tolist(), 'samples':len(clearance),
            'gap':round(float(clearance[i]), 2), 'p95':round(float(np.quantile(clearance, .95)), 2),
            'uphill':round(float(-clearance.min()), 2), 'worst_xy':np.round(xy[i], 1).tolist()}


def native_floor_edges(model, threshold):
    vertices = np.array(model['vertices'], dtype=float)
    rows = []
    for face in model['faces']:
        loop = vertices[face['vertices']]
        for a, b in zip(loop, np.roll(loop, -1, axis=0)):
            if max(a[2], b[2]) <= threshold:
                rows.extend(np.linspace(a, b, max(2, int(np.linalg.norm(a-b)/16)+1)))
    return np.unique(rows, axis=0)


def bridge_bearings(model, axis, arches):
    """Sample each abutment and intermediate pier across its full bearing rectangle."""
    vertices = np.asarray(model['vertices'])
    cross = 1 - axis
    lo, hi = vertices.min(0), vertices.max(0)
    bearings = []
    for bearing in np.linspace(lo[axis], hi[axis], arches + 1):
        edges = []
        for side in (lo[cross], hi[cross]):
            for face in model['faces']:
                poly = vertices[face['vertices']]
                span = np.ptp(poly[:, axis])
                if (len(poly) != 4 or not np.all(poly[:, cross] == side)
                        or not poly[:, axis].min() <= bearing <= poly[:, axis].max()
                        or not 0 < span < (hi[axis]-lo[axis])/2):
                    continue
                edge = []
                for at in sorted(set(poly[:, axis])):
                    plane = poly[poly[:, axis] == at]
                    if len(plane) > 1:
                        edge.append(plane[np.argmin(plane[:, 2])])
                if len(edge) == 2:
                    edges.append(edge)
        assert len(edges) == 2, (model['name'], bearing, len(edges))
        first, last = np.asarray(edges)
        along = max(2, int(abs(first[1, axis]-first[0, axis])/8)+1)
        for a, b in zip(np.linspace(*first, along), np.linspace(*last, along)):
            bearings.extend(np.linspace(a, b, max(2, int(abs(b[cross]-a[cross])/8)+1)))
    return np.asarray(bearings)


def placed_models(placements, scene, assets):
    names = {entity['entity_index']: entity['name'] for entity in scene['entities']}
    manifest = yaml.safe_load((assets / 'worlds/hesper/models/decorations.yml').read_text())
    lids = {(entry['name'], part) for entry in manifest['decorations']
            if entry['name'] in ('hh_spoils_cage', 'hh_breach_cache') for part in entry['parts']}
    for mesh in placements['models']:
        # Several decorations bind the same GLB at different sizes.
        bindings = {names[instance['entity']] for instance in mesh['placements']}
        if bindings:
            name, = bindings
            # Hinged lids bear on the fixed bowl. Their lowest vertices are above the ground.
            if (name, mesh['model']) in lids:
                continue
        else:
            name = Path(mesh['model']).stem
        yield name, mesh


def run(native, placements, scene, assets, terrain_subdivision=1):
    modelmap = native['map']
    terrain = modelmap['terrain']
    heights = np.array(terrain['height_map']).reshape(128, 128) * terrain['height_scale']
    heights = rendered_heights(heights, terrain_subdivision)
    rows = []
    model_rows = list(placed_models(placements, scene, assets))
    for name, mesh in model_rows:
        path = assets / mesh['model']
        instances = mesh['placements']
        if name == 'hh_imp_vent_dead':
            # Its native height is 38 against the live vent's 120. Both meshes retain their authored common footprint.
            instances = [p for binding, live in model_rows if binding == 'hh_imp_vent' for p in live['placements']]
        for instance in instances:
            matrix = np.array(instance['matrix']).reshape(4, 4).T
            if name == 'hh_imp_vent_dead':
                matrix[:3, :3] *= 38 / (np.ptp(lod_levels(path)[0][1][:, :, 1]) * np.linalg.norm(matrix[:3, 1]))
            scale = round(np.linalg.norm(matrix[:3, 1]), 4)
            position = matrix[:3, 3]
            levels = []
            for lod in range(4):
                points, low = support(path, scale, lod)
                pts = points @ matrix[:3, :3].T + position
                base = position[2] + low * matrix[2, 1]
                level = measure(name, instance['entity'], position, pts[:, 2], pts[:, :2], heights)
                level['datum_gap'] = round(float(np.max(base - ground(heights, pts[:, :2]))), 2)
                levels.append(level)
            row = levels[0].copy()
            row['lod_gaps'] = [q['gap'] for q in levels]
            rows.append(row)
    # These immobile actors may turn toward a player. Test the whole swept circular footprint at their true scale.
    pod = assets / 'worlds/hesper/models/hh_spawn_pod_actor.glb'
    pod_model = Model(Glb(pod))
    nodes = {n.get('name'): i for i, n in enumerate(pod_model.glb.json['nodes'])}
    shells = ('Pod', 'Husk')
    max_scale = {name: 0 for name in shells}
    posed_floor = []
    for clip in pod_model.glb.json['animations']:
        for t in pod_model.clip_times(clip['name']):
            pose = pod_model.sample(clip['name'], t)
            posed_floor.append(80 * pod_model.lowest(clip['name'], t))
            for name in shells:
                node = nodes[name]
                max_scale[name] = max(max_scale[name], max(pose.get(node, pod_model.rest[node])[2]))
    # All six clips only scale the two separate live/dead shells around their point of contact, including the burst.
    # A rotating actor can put its most distant bearing at any angle. Test the entire floor disk swept by those feet.
    angles = np.arange(128) * (2 * np.pi / 128)
    directions = np.stack((np.cos(angles), np.sin(angles)), axis=1)
    rings = []
    for lod in range(4):
        radius = 0
        shell_data = {}
        for name in shells:
            points, low = support(pod, 80, lod, name)
            scale = 80 * max_scale[name]
            radius = max(radius, scale * np.linalg.norm(points[:, [0, 2]], axis=1).max())
            shell_data[name] = round(float(low * scale), 3)
        rings.append((np.concatenate([directions*r for r in np.linspace(0, radius, 1 + int(np.ceil(radius / 8)))]),
                      float(radius), shell_data))
    for actor in scene['initial_state']['actors']:
        if 10070 <= actor['monster_info_id'] <= 10079:
            p = np.array([actor['position'][a] for a in 'xyz'])
            levels = [measure('hh_spawn_pod_actor', actor['actor_index'], p, p[2], circle+p[:2], heights)
                      for circle, _, _ in rings]
            row = levels[0].copy()
            row['lod_gaps'] = [q['gap'] for q in levels]
            row['swept_radii'] = [round(r, 2) for _, r, _ in rings]
            row['mesh_sole_heights'] = [data for _, _, data in rings]
            row['animated_sole_range'] = np.round([min(posed_floor), max(posed_floor)], 3).tolist()
            rows.append(row)
    for index, m in enumerate(modelmap['bmodels']):
        name = m['name'].split(':')[-1]
        if all(face['attributes'] & 0x2000 for face in m['faces']):  # Invisible collision geometry.
            continue
        if name == 'hall_beam':  # bottom 3552 lies inside the ziggurat roof at 3584
            continue
        verts = np.array(m['vertices'])
        lo = verts[:, 2].min()
        if name in ('rock_arch','rib_bridge'):
            # Bridge bottoms are support piers. The deck, vault soffits and kerbs deliberately span open air.
            limit = 512
        else:
            limit = lo + 1
        edges = native_floor_edges(m, limit)
        if name in ('rock_arch', 'rib_bridge'):
            axis, arches = (0, 1) if name == 'rock_arch' else (1, 3)
            edges = np.concatenate([edges, bridge_bearings(m, axis, arches)])
        if len(edges):
            row = measure(name, index, np.mean(verts, axis=0), edges[:, 2], edges[:, :2], heights)
            if name in ('rock_arch', 'rib_bridge'):
                axis = 0 if name == 'rock_arch' else 1
                row['end_cap_gaps'] = []
                for end in (verts[:, axis].min(), verts[:, axis].max()):
                    cap = verts[verts[:, axis] == end]
                    sole = cap[cap[:, 2] == cap[:, 2].min()]
                    span = np.linspace(sole[0, :2], sole[-1, :2], 65)
                    row['end_cap_gaps'].append(round(float(sole[0, 2] - ground(heights, span).min()), 2))
                row['open_span_clearance'] = []
                for fraction in ([.5] if axis == 0 else [1/6, .5, 5/6]):
                    xy = (verts[:, :2].min(0) + verts[:, :2].max(0)) / 2
                    xy[axis] = verts[:, axis].min() + fraction * np.ptp(verts[:, axis])
                    crossings = []
                    for face in m['faces']:
                        poly = verts[face['vertices']]
                        for i in range(1, len(poly)-1):
                            a, b, c = poly[[0, i, i+1]]
                            matrix = np.stack((b[:2]-a[:2], c[:2]-a[:2]), axis=1)
                            if abs(np.linalg.det(matrix)) < 1:
                                continue
                            u, v = np.linalg.solve(matrix, xy - a[:2])
                            if min(u, v) >= -1e-6 and u+v <= 1+1e-6:
                                crossings.append(a[2] + u*(b[2]-a[2]) + v*(c[2]-a[2]))
                    row['open_span_clearance'].append(round(float(min(crossings) - ground(heights, xy[None])[0]), 2))
            rows.append(row)
    return rows


def write_contacts(placements, scene, assets, output):
    """Derive the map's sparse original-frame bearing points from its actual installed contact faces at all LODs."""
    names = {}
    for name, mesh in placed_models(placements, scene, assets):
        path = assets / mesh['model']
        if mesh['placements']:
            scale = np.linalg.norm(np.array(mesh['placements'][0]['matrix']).reshape(4, 4)[1, :3])
        else:
            assert name == 'hh_imp_vent_dead'
            scale = 38 / np.ptp(lod_levels(path)[0][1][:, :, 1])
        points = np.concatenate([support(path, round(scale, 4), lod)[0] for lod in range(4)])
        # When facing zero the game maps glTF +X west, +Z north and +Y up. Changing a vent swaps its mesh in place.
        name = 'hh_imp_vent' if name == 'hh_imp_vent_dead' else name
        names.setdefault(name, []).append(points[:, [0, 2, 1]] * [-scale, scale, scale])
    contacts = {}
    for name, groups in sorted(names.items()):
        points = np.concatenate(groups)
        cells = np.floor(points[:, :2] / 128).astype(int)
        probes = set()
        # Extremes facing each compass direction preserve a small foot or an outward toe on the outline.
        angles = np.arange(32) * (2 * np.pi / 32)
        directions = np.stack([np.cos(angles), np.sin(angles)], axis=1)
        def keep(row):
            probes.add((round(row[0]), round(row[1]), int(np.ceil(row[2])) + 1))
        for point in points[np.argmax(points[:, :2] @ directions.T, axis=0)]:
            keep(point)
        for cell in np.unique(cells, axis=0):
            region = points[(cells == cell).all(axis=1)]
            keep(region[np.argmin(np.linalg.norm(region[:, :2] - 128*(cell+.5), axis=1))])
            slopes = np.vstack((directions[::4]*.15, directions[::4]*.5, directions[::4]*1.5, [[0, 0]]))
            for row in region[np.argmax(region[:, 2, None] - region[:, :2] @ slopes.T, axis=0)]:
                keep(row)
        contacts[name] = sorted(probes)
    output.write_text('{\n' + ',\n'.join('  ' + json.dumps(name) + ': ' + json.dumps(points, separators=(',', ':'))
                                         for name, points in contacts.items()) + '\n}\n')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('native', type=Path)
    cli.add_argument('placements', type=Path)
    cli.add_argument('scene', type=Path)
    cli.add_argument('assets', type=Path)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--write-contacts', type=Path)
    cli.add_argument('--terrain-subdivision', type=int, choices=range(1, 9), default=1,
                     help='1 for native physics terrain, 2–8 for the subdivided terrain mesh')
    cli.add_argument('--check', action='store_true', help='require all placed bearing surfaces within two native units of terrain')
    args = cli.parse_args()
    placements = json.loads(args.placements.read_text())
    scene = yaml.safe_load(args.scene.read_text())
    if args.write_contacts:
        write_contacts(placements, scene, args.assets, args.write_contacts)
    rows = run(json.loads(args.native.read_text()), placements, scene, args.assets, args.terrain_subdivision)
    args.out.write_text(json.dumps(rows, indent=1) + '\n')
    for name in sorted({row['name'] for row in rows}):
        group = [r for r in rows if r['name'] == name]
        gaps = [max(r.get('lod_gaps', [r['gap']])) for r in group]
        row = group[int(np.argmax(gaps))]
        print(f"{name:24} {len(group):3} placed, {sum(g > 8 for g in gaps):3} above 8, "
              f"{sum(g > 24 for g in gaps):3} above 24; "
              f"max {max(gaps):7.2f} across all levels at {row['index']} ({row['xyz']})")
    if args.check:
        authored = {e['entity_index']: e for e in scene['entities'] if e['name'].startswith('hh_')}
        expected = set(authored)
        measured = {r['index'] for r in rows if 'lod_gaps' in r and r['name'] != 'hh_spawn_pod_actor'}
        assert measured == expected, (expected - measured, measured - expected)
        assert sum(r['name'] == 'hh_spawn_pod_actor' for r in rows) == 10
        assert sum('lod_gaps' not in r for r in rows) == 12
        for row in rows:
            gaps = row.get('lod_gaps', [row['gap']]) + row.get('end_cap_gaps', [])
            if row['name'] in ('hh_hot_scoria', 'hh_glassfall_scoria'):
                assert row['xyz'][2] == authored[row['index']]['position']['z'], row
            if row['name'] == 'rock_arch':
                assert row['open_span_clearance'][0] >= 300, row
            if 'mesh_sole_heights' in row:
                gaps += [z for lod in row['mesh_sole_heights'] for z in lod.values()]
                gaps += row['animated_sole_range']
            assert max(gaps) <= 2, row
        print('Four LODs, both vent states, all ten stationary actors, twelve foundations and both bridge ends passed.')


if __name__ == '__main__':
    main()
