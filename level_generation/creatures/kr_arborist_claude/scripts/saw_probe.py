#!/usr/bin/env python3
"""C-07 Arborist: the pole saw on the rig, measured per clip (humanoid playbook G6 and the arm and hand gate), and an
optional pose sheet with the saw drawn on Socket_Saw.

Per clip, over every key: the pole's pitch above the horizontal; the saw disc's centre height and its distance ahead of
the pelvis (+z); the lowest point of the saw (the hook may not go under the floor while the body stands); the left
palm's distance from the pole's axis (in the chop the left hand holds the haft); and the body's vertices inside the pole
(closer than 1.5 pole radii to the pole's segment, hands and the right forearm left out), as a count. Units are the
model's (1.0 = 320 game units); the report prints game units.

    saw_probe.py <rig glb> <saw glb> [<sheet.png> <clip:time> ...]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / 'claude_shared/floor'))
sys.path.insert(0, str(HERE.parent))
import glb_pose  # noqa: E402
from pose_sheet import draw  # noqa: E402

GAME = 320.0
POLE_TOP, POLE_BOTTOM, POLE_RADIUS = 0.5, -0.4, 0.008
DISC = np.array([0.0, 0.53, 0.07])
SKIP = ('B_R_Hand', 'B_L_Hand', 'B_R_Forearm', 'B_R_Fing1', 'B_R_Fing2', 'B_R_Fing3', 'B_L_Fing1', 'B_L_Fing2',
        'B_L_Fing3')


def saw_mesh(path):
    glb = glb_pose.Glb(path)
    points, triangles, colours = [], [], []
    for primitive in glb.json['meshes'][0]['primitives']:
        p = glb.accessor(primitive['attributes']['POSITION']).astype(np.float64)
        t = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3) + sum(len(x) for x in points)
        colour = glb.json['materials'][primitive['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]
        points.append(p)
        triangles.append(t)
        colours.append(np.tile(np.array(colour) * 255, (len(t), 1)))
    return np.concatenate(points), np.concatenate(triangles), np.concatenate(colours).astype(int)


def segment_distance(points, a, b):
    d = b - a
    s = np.clip((points - a) @ d / (d @ d), 0, 1)
    return np.linalg.norm(points - (a + s[:, None] * d), axis=1)


def main():
    rig_path, saw_path = sys.argv[1], sys.argv[2]
    glb = glb_pose.Glb(rig_path)
    model = glb_pose.Model(glb)
    nodes = glb.json['nodes']
    node = {n.get('name'): i for i, n in enumerate(nodes)}
    names = [nodes[j]['name'] for j in model.joints]
    body = model.primitives[0]
    vertex_bone = np.array(names)[body['joints'][:, 0]]
    check = ~np.isin(vertex_bone, SKIP)
    saw_p, saw_t, saw_c = saw_mesh(saw_path)
    homogeneous = np.c_[saw_p, np.ones(len(saw_p))]

    def pose(clip, time):
        world = model.world({} if clip == 'bind' else model.sample(clip, time))
        points = model.skinned_positions(world)
        socket = world[node['Socket_Saw']]
        return world, points, socket

    report = {}
    for clip in model.clips:
        rows = []
        for time in model.clip_times(clip):
            world, posed, socket = pose(clip, time)
            body_points = posed[0][0]
            top = (socket @ [0, POLE_TOP, 0, 1])[:3]
            bottom = (socket @ [0, POLE_BOTTOM, 0, 1])[:3]
            axis = (top - bottom) / np.linalg.norm(top - bottom)
            disc = (socket @ np.r_[DISC, 1])[:3]
            saw_world = (homogeneous @ socket.T)[:, :3]
            palm = world[node['Socket_Grip_Left']][:3, 3]
            pelvis = world[node['B_Pelvis']][:3, 3]
            inside = int((segment_distance(body_points[check], bottom, top) < 1.5 * POLE_RADIUS).sum())
            rows.append({'t': round(time, 3), 'pitch': round(float(np.degrees(np.arcsin(axis[1]))), 1),
                         'disc_y': round(float(disc[1]) * GAME), 'disc_ahead': round(float(disc[2] - pelvis[2]) * GAME),
                         'saw_low': round(float(saw_world[:, 1].min()) * GAME, 1),
                         'palm_off': round(float(segment_distance(palm[None], bottom, top)[0]) * GAME, 1),
                         'inside': inside})
        report[clip] = rows
        pitch = [r['pitch'] for r in rows]
        print(f"{clip:9s} pitch {min(pitch):6.1f}..{max(pitch):5.1f}  disc y {min(r['disc_y'] for r in rows):4d}.."
              f"{max(r['disc_y'] for r in rows):4d}  ahead {min(r['disc_ahead'] for r in rows):4d}.."
              f"{max(r['disc_ahead'] for r in rows):4d}  saw low {min(r['saw_low'] for r in rows):6.1f}  "
              f"palm off {min(r['palm_off'] for r in rows):5.1f}..{max(r['palm_off'] for r in rows):5.1f}  "
              f"inside max {max(r['inside'] for r in rows)} (keys with any: {sum(r['inside'] > 0 for r in rows)}"
              f" of {len(rows)})")
    out = Path(rig_path).with_name('saw_probe.json')
    out.write_text(json.dumps(report, indent=1))
    if len(sys.argv) > 3:
        sheet_path, poses = sys.argv[3], sys.argv[4:]
        triangles = body['triangles']
        bone = body['joints'][:, 0][triangles[:, 0]]
        rng = np.random.default_rng(5)
        colour_of = np.r_[rng.integers(70, 255, (bone.max() + 1, 3))[bone], saw_c]
        size, span, tiles = 420, 1.5, []
        for item in poses:
            clip, time = item.split(':')
            _, posed, socket = pose(clip, float(time))
            points = np.r_[posed[0][0], (homogeneous @ socket.T)[:, :3]]
            tris = np.r_[triangles, saw_t + len(posed[0][0])]
            tile = Image.new('RGB', (size * 2, size + 20), (20, 20, 22))
            tile.paste(draw(points, tris, colour_of, (0, 1), 1, size, span, (0.0, -0.2)), (0, 20))
            tile.paste(draw(points, tris, colour_of, (2, 1), 1, size, span, (0.0, -0.2)), (size, 20))
            ImageDraw.Draw(tile).text((6, 4), f'{item}  front | side (+z right)', fill=(230, 230, 230))
            tiles.append(tile)
        columns = 3
        rows = (len(tiles) + columns - 1) // columns
        sheet = Image.new('RGB', (columns * size * 2, rows * (size + 20)), (10, 10, 10))
        for i, tile in enumerate(tiles):
            sheet.paste(tile, ((i % columns) * size * 2, (i // columns) * (size + 20)))
        sheet.save(sheet_path)
        print('wrote', sheet_path)


if __name__ == '__main__':
    main()
