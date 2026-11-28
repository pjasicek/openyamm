"""Check Hesper's native indoor prop meshes, lid sweeps and chest fronts against the rooms they occupy."""
import argparse
from collections import deque
from functools import cache
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.spatial import ConvexHull
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model
from item_model_shapes import node_matrix
from merge_head_material import accessor_array, read_glb


@cache
def vertices(path):
    document, binary = read_glb(path)
    meshes = document['meshes']
    scene = document['scenes'][document.get('scene', 0)]
    stack = [(i, np.eye(4)) for i in scene['nodes']]
    levels = [[] for _ in range(4)]
    while stack:
        index, parent = stack.pop()
        node = document['nodes'][index]
        matrix = parent @ node_matrix(node)
        stack.extend((child, matrix) for child in node.get('children', []))
        if 'mesh' not in node:
            continue
        base = node['mesh']
        chain = [base, *meshes[base].get('extras', {}).get('openyamm_lods', [])]
        for distance, result in enumerate(levels):
            mesh = chain[min(distance, len(chain) - 1)]
            for primitive in meshes[mesh]['primitives']:
                points = accessor_array(document, binary, primitive['attributes']['POSITION'])
                result.append(points @ matrix[:3, :3].T + matrix[:3, 3])
    return [np.concatenate(level) for level in levels]


@cache
def moving_lid(path):
    model = Model(Glb(path))
    node, = [index for index in model.order if 'mesh' in model.glb.json['nodes'][index]]
    inverse_rest = np.linalg.inv(model.world({})[node])
    points = np.concatenate(vertices(path))
    # A rigid mesh's minimum distance to a wall, floor or ceiling is attained on its convex hull.
    points = points[ConvexHull(points).vertices]
    local = points @ inverse_rest[:3, :3].T + inverse_rest[:3, 3]
    poses = []
    for clip in ('open', 'close'):
        times = model.clip_times(clip)
        for t in np.unique(np.r_[times, np.linspace(0, times[-1], 81)]):
            world = model.world(model.sample(clip, t))[node]
            poses.append(local @ world[:3, :3].T + world[:3, 3])
    return np.concatenate(poses)


def approach_doors(native, start):
    """Portals on shortest paths from the party start, including alternative routes of the same length."""
    vertex = np.array(native['vertices'])
    adjacent = [[] for _ in native['sectors']]
    for face in native['faces']:
        if face['is_portal']:
            a, b = face['room'], face['room_behind']
            center = vertex[face['vertices'], :2].mean(axis=0)
            adjacent[a].append((b, center))
            adjacent[b].append((a, center))
    hops = {start: 0}
    queue = deque([start])
    while queue:
        sector = queue.popleft()
        for neighbor, _ in adjacent[sector]:
            if neighbor not in hops:
                hops[neighbor] = hops[sector] + 1
                queue.append(neighbor)
    return {sector: [point for neighbor, point in adjacent[sector] if hops[neighbor] < hops[sector]]
            for sector in hops}


def outline_planes(outline):
    corners = np.array(outline)
    edges = np.roll(corners, -1, axis=0) - corners
    tangent = edges / np.linalg.norm(edges, axis=1)[:, None]
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
    plane = (corners * normal).sum(axis=1)
    assert (corners @ normal.T - plane).min() >= -0.01, outline
    return tangent, normal, plane


def placed_points(binding, levels, entity):
    # The native placement scales from the near mesh once, then selects the distance mesh.
    scale = binding['height'] / np.ptp(levels[0][:, 1])
    points = np.concatenate(levels)[:, [0, 2, 1]] * scale
    points[:, 0] *= -1
    yaw = math.radians(entity['facing']) + binding.get('yaw_offset', 0)
    cs, sn = math.cos(yaw), math.sin(yaw)
    points[:, :2] = points[:, :2] @ np.array([[cs, sn], [-sn, cs]])
    points += entity['position']
    points[:, 2] += binding.get('z_offset', 0)
    return points


def clearance(points, levels, entity, room, portals):
    # Each sector containing a placed prop in the four authored dungeons has a convex floor plan.
    tangent, normal, plane = outline_planes(room['outline'])
    distances = points[:, :2] @ normal.T - plane
    for portal in portals:
        # The native doorway can be part of the usable space. Check its jambs, sill and lintel.
        deviation = np.abs(portal[:, :2] @ normal.T - plane).max(axis=0)
        edge = deviation.argmin()
        if deviation[edge] > 1:
            continue
        along = points[:, :2] @ tangent[edge]
        sides = portal[:, :2] @ tangent[edge]
        bottom, top = portal[:, 2].min(), portal[:, 2].max()
        opening = np.minimum(np.minimum(along - sides.min(), sides.max() - along), top - points[:, 2])
        if bottom > room['floor'] + 1:
            opening = np.minimum(opening, points[:, 2] - bottom)
        # Passing the entire swept cross-section through the aperture also covers edges between vertices.
        if opening.min() >= 0 and points[:, 2].min() >= bottom - 1:
            distances[:, edge] = np.maximum(distances[:, edge], opening)
    wall = distances.min()
    foot = points[:, 2].min() - room['floor']
    if entity['name'].startswith('chest:') and entity['position'][2] > room['floor'] + 1:
        # On an island/deck, every bearing vertex of the four body LODs needs solid floor beneath it.
        body = points[:sum(len(level) for level in levels[:4])]
        bearings = body[body[:, 2] <= body[:, 2].min() + 4, :2]
        coverage = []
        for platform in room.get('platforms', []):
            if abs(room['floor'] + platform['rise'] - entity['position'][2]) <= 1:
                _, normal, plane = outline_planes(platform['outline'])
                coverage.append((bearings @ normal.T - plane).min(axis=1))
        assert coverage and np.maximum.reduce(coverage).min() >= -1, (room['id'], entity['name'])
        foot = points[:, 2].min() - entity['position'][2]
    overhead = room['ceiling'] - points[:, 2].max()
    return wall, foot, overhead


def nearest_other_box(box, others, own_name):
    # Separation of the boxes is a conservative lower bound on the separation of their meshes.
    return min((np.linalg.norm(np.maximum(0, np.maximum(box[0] - other[1], other[0] - box[1]))), name)
               for name, other in others.items() if name != own_name)


def check(studio, root):
    world = root / 'worlds/hesper'
    bindings = {r['name']: r for r in yaml.safe_load((world / 'models/indoor_decorations.yml').read_text())['decorations']}
    table = (line.split('\t') for line in (world / 'data_tables/decoration_data.txt').read_text().splitlines())
    native_rows = {int(row[0]) - 1: row for row in table if row[0].isdigit()}
    for key in ('d01', 'd02', 'd03', 'd05'):
        project = PROJECT / 'maps' / key
        rooms = {r['id']: r for r in yaml.safe_load((project / 'rooms.yml').read_text())['rooms']}
        objects = yaml.safe_load((project / 'objects.yml').read_text())
        sectors = yaml.safe_load((project / 'ids.lock.yml').read_text())['sectors']
        props = {d['id'].removeprefix('deco:'): d for d in objects['decorations']}
        props.update({c['id']: c for c in objects['chests'] if 'decoration' in c})
        native = json.loads(subprocess.check_output([studio, 'export', world / 'maps' / f'hh_{key}.blv']))['map']
        doors = approach_doors(native, sectors[objects['start']['room']])
        vertex = np.array(native['vertices'])
        bounds = {}
        approaches = {}
        for entity in native['entities']:
            prop = props[entity['name']]
            row = native_rows[entity['decoration_list_id']]
            name = row[1]
            assert name == prop['decoration'], (key, prop['id'], name)
            binding = bindings[name]
            levels = vertices(root / binding['model']) + [moving_lid(root / p) for p in binding.get('parts', [])]
            points = placed_points(binding, levels, entity)
            bounds[entity['name']] = (points.min(axis=0), points.max(axis=0))
            sector = sectors[prop['room']]
            portals = [vertex[native['faces'][face]['vertices']] for face in native['sectors'][sector]['portal_faces']]
            wall, foot, overhead = clearance(points, levels, entity, rooms[prop['room']], portals)
            reading = f"{key} {entity['name']}: wall {wall:.1f}, floor {foot:.1f}, ceiling {overhead:.1f}"
            if entity['name'].startswith('chest:'):
                # Both Hesper chests present the lit front on glTF +Z, which maps to north at zero native yaw.
                yaw = math.radians(entity['facing']) + binding.get('yaw_offset', 0)
                front = np.array([-math.sin(yaw), math.cos(yaw)])
                toward = np.array(doors[sector]) - entity['position'][:2]
                cosines = toward @ front / np.linalg.norm(toward, axis=1)
                angle = math.degrees(math.acos(np.clip(cosines.min(), -1, 1)))
                reading += f", front {angle:.1f} degrees from approach"
                assert angle <= 45, reading
                # From the tested Interact position to cylinder contact, with the native indoor party capsule.
                direction = np.r_[front, 0]
                center = np.array(entity['position'])
                click, contact = center + 188 * direction, center + (37 + int(row[4])) * direction
                approaches[entity['name']] = (np.minimum(click, contact) - [37, 37, 0],
                                              np.maximum(click, contact) + [37, 37, 160])
            print(reading)
            assert min(wall, foot, overhead) >= -1, (key, prop['id'], prop['room'])
        for name, corridor in approaches.items():
            gap, neighbor = nearest_other_box(bounds[name], bounds, name)
            free, beside = nearest_other_box(corridor, bounds, name)
            print(f'{key} {name}: nearest prop {neighbor} at least {gap:.1f}, approach clear of {beside} by {free:.1f}')
            assert gap > 0 and free > 0, (key, name, neighbor, beside)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--studio', type=Path, default=REPO / 'openyamm-studio/build-hesper/oymap')
    args = parser.parse_args()
    check(args.studio, args.root)
