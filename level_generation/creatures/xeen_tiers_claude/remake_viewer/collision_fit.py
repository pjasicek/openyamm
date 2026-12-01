#!/usr/bin/env python3
"""Collision cylinders of the remade Xeen monsters against the bodies they are drawn with (2026-12-01).

For every binding in manifest.json (build_manifest.py), the drawn body at its bind pose, as WorldFxSystem draws it
(model x scale, scale_reference sprite ratio, z_offset), against the descriptor's Height and Radius
(monster_descriptors.txt):
- top: the drawn top (tools/xeen/check_actor_heights.py's measure);
- body: the 90th percentile of the vertices' horizontal distance from the actor's axis (the trunk, not the arms);
- reach: the largest horizontal distance (arms, wings, weapons in their rest pose).
Verdicts: height outside 0.8-1.25 x the drawn top; radius under 0.6 x body (the body pokes far through walls) or over
max(1.3 x body, reach) (the actor is blocked and hit far from its body). Placed actors keep the height their map was
built with, so the report also lists the maps that place each row.
    python3 level_generation/creatures/xeen_tiers_claude/remake_viewer/collision_fit.py [--json out.json]
"""
import argparse
import json
import pathlib
import re
import struct
import sys

import numpy as np
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools/xeen'))
import check_actor_heights as cah  # noqa: E402

ASSETS = ROOT / 'assets_dev'
WORLD = ASSETS / 'worlds/xeen'


def read_glb(path):
    data = path.read_bytes()
    offset, gltf, binary = 12, None, b''
    while offset < len(data):
        length, kind = struct.unpack_from('<II', data, offset)
        chunk = data[offset + 8:offset + 8 + length]
        if kind == 0x4E4F534A:
            gltf = json.loads(chunk)
        elif kind == 0x004E4942:
            binary = chunk
        offset += 8 + length
    return gltf, binary


def accessor_array(gltf, binary, index):
    accessor = gltf['accessors'][index]
    view = gltf['bufferViews'][accessor['bufferView']]
    count = accessor['count']
    start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
    stride = view.get('byteStride', 12)
    raw = np.frombuffer(binary, dtype=np.uint8, count=stride * (count - 1) + 12, offset=start)
    return np.lib.stride_tricks.as_strided(raw.view(np.float32), shape=(count, 3), strides=(stride, 4)).copy()


def bind_pose_points(path):
    """LOD0 vertices in the bind pose, in the model's space (Y up), the way check_actor_heights places them."""
    gltf, binary = read_glb(path)
    nodes = gltf['nodes']
    parents = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}

    def world(index):
        m = cah.node_matrix(nodes[index])
        while index in parents:
            index = parents[index]
            m = cah.node_matrix(nodes[index]) @ m
        return m

    points = []
    for index, node in enumerate(nodes):
        if 'mesh' not in node:
            continue
        m = world(index)
        if 'skin' in node:
            skin = gltf['skins'][node['skin']]
            if skin.get('joints') and 'inverseBindMatrices' in skin:
                accessor = gltf['accessors'][skin['inverseBindMatrices']]
                view = gltf['bufferViews'][accessor['bufferView']]
                start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
                inverse = np.array(struct.unpack_from('<16f', binary, start)).reshape(4, 4).T
                m = world(skin['joints'][0]) @ inverse
        for primitive in gltf['meshes'][node['mesh']]['primitives']:
            p = accessor_array(gltf, binary, primitive['attributes']['POSITION'])
            points.append((np.c_[p, np.ones(len(p))] @ m.T)[:, :3])
    return np.concatenate(points)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--json')
    args = parser.parse_args()
    manifest = json.loads((pathlib.Path(__file__).parent / 'manifest.json').read_text())
    descriptors = {c[1]: c for c in cah.table_rows(WORLD / 'data_tables/monster_descriptors.txt')}
    scales = cah.sprite_scales()
    actors = yaml.safe_load((WORLD / 'models/actors.yml').read_text())['actors']
    bindings = {a['descriptor']: a for a in actors}
    rows = cah.table_rows(WORLD / 'data_tables/monster_data.txt')
    ids_by_descriptor = {}
    for cells in rows:
        ids_by_descriptor.setdefault(cells[2], []).append(int(cells[0]))
    placed = {}
    for scene in sorted((WORLD / 'maps').glob('*.scene.yml')):
        for match in re.finditer(r'monster_info_id: (\d+)', scene.read_text(encoding='utf-8')):
            placed.setdefault(int(match.group(1)), set()).add(scene.name[:-len('.scene.yml')].replace('xeen_', ''))

    measured = {}
    results = []
    bodies = [s for g in manifest['groups'] if 'ttachments' not in g['title'] for s in g['stems']]
    for stem in bodies:
        for monster in manifest['models'][stem]['monsters']:
            entry = bindings[monster['descriptor']]
            model = ASSETS / entry['model']
            if model not in measured:
                pts = bind_pose_points(model)
                horizontal = np.hypot(pts[:, 0], pts[:, 2])
                measured[model] = (pts[:, 1].min(), pts[:, 1].max(), float(np.percentile(horizontal, 90)),
                                   float(horizontal.max()))
            low, high, body, reach = measured[model]
            scale = float(entry['scale'])
            if entry.get('scale_reference'):
                own, ref = descriptors.get(entry['descriptor']), descriptors.get(entry['scale_reference'])
                if own and ref:
                    scale *= scales.get(own[11], 1.0) / scales.get(ref[11], 1.0)
            top = float(entry.get('z_offset', 0.0)) + high * scale
            body_r, reach_r = body * scale, reach * scale
            d = descriptors[monster['descriptor']]
            height, radius = int(d[2]), int(d[3])
            issues = []
            if height < 0.8 * top or height > 1.25 * top:
                issues.append(f'height {height} vs drawn {top:.0f}')
            if radius < 0.6 * body_r:
                issues.append(f'radius {radius} small (body {body_r:.0f})')
            elif radius > max(1.3 * body_r, reach_r):
                issues.append(f'radius {radius} large (body {body_r:.0f}, reach {reach_r:.0f})')
            ids = ids_by_descriptor.get(monster['descriptor'], [])
            maps = sorted(set().union(*[placed.get(i, set()) for i in ids])) if ids else []
            results.append({'stem': stem, 'descriptor': monster['descriptor'],
                            'rows': [f'{r[0]} {r[1]}' for r in monster['rows']], 'height': height, 'radius': radius,
                            'drawn_top': round(top), 'body_radius': round(body_r), 'reach': round(reach_r),
                            'issues': issues, 'placed_on': maps})
    for r in results:
        flag = '!!' if r['issues'] else 'ok'
        print(f"{flag} {r['stem'][5:]:14} {r['descriptor'][:24]:24} {', '.join(r['rows'])[:34]:34} h {r['height']:4} "
              f"top {r['drawn_top']:4} | r {r['radius']:4} body {r['body_radius']:4} reach {r['reach']:4} "
              f"{'; '.join(r['issues'])}{'  [placed: ' + ' '.join(r['placed_on']) + ']' if r['placed_on'] and r['issues'] else ''}")
    print(f"{sum(1 for r in results if r['issues'])} of {len(results)} bindings outside the fit rules")
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(results, indent=1))


if __name__ == '__main__':
    main()
