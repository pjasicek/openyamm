#!/usr/bin/env python3
"""A pose sheet of a skinned GLB without Blender (lane C, for the numpy rigs): flat-shaded renders coloured by joint,
one tile per (clip, time), from the side and the front, the floor drawn as a line.

    pose_sheet.py <glb> <out.png> <clip>[@<t>[,<t>...]] ...      (no times: the clip's start, middle and end)
    e.g. pose_sheet.py rig.glb sheet.png Standing Attack@0.25,0.5 Death@0,0.5,1,1.5 Dead
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'claude_shared/floor'))
import glb_pose  # noqa: E402

TILE = 360


def render(points, triangles, colours, axes, bounds):
    image = Image.new('RGB', (TILE, TILE), (38, 40, 46))
    draw = ImageDraw.Draw(image)
    (u, v, depth), (lo, hi) = axes, bounds
    span = max(hi[u] - lo[u], hi[v] - lo[v]) * 1.1
    mid_u, mid_v = (lo[u] + hi[u]) / 2, (lo[v] + hi[v]) / 2

    def xy(p):
        return (TILE / 2 + (p[..., u] - mid_u) / span * TILE, TILE / 2 - (p[..., v] - mid_v) / span * TILE)

    floor_y = TILE / 2 + mid_v / span * TILE
    draw.line([(0, floor_y), (TILE, floor_y)], fill=(90, 160, 90), width=1)
    tri = points[triangles]
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-12
    light = np.clip(np.abs(normal @ np.array([0.3, 0.8, 0.5]) / np.linalg.norm([0.3, 0.8, 0.5])), 0.25, 1.0)
    order = np.argsort(tri[:, :, depth].mean(1))
    xs, ys = xy(tri)
    for i in order:
        c = tuple(int(x) for x in colours[i] * light[i])
        draw.polygon([(xs[i, k], ys[i, k]) for k in range(3)], fill=c)
    return image


def main():
    glb_path, out = sys.argv[1], Path(sys.argv[2])
    model = glb_pose.Model(glb_pose.Glb(glb_path))
    requests = []
    for item in sys.argv[3:]:
        clip, _, times = item.partition('@')
        if times:
            requests += [(clip, float(t)) for t in times.split(',')]
        else:
            keys = model.clip_times(clip)
            requests += [(clip, keys[0]), (clip, keys[len(keys) // 2]), (clip, keys[-1])]
    rng = np.random.default_rng(3)
    palette = rng.uniform(80, 240, (64, 3))
    frames = []
    for clip, time in requests:
        posed = model.skinned_positions(model.world(model.sample(clip, time)))
        pts, tris, cols = [], [], []
        offset = 0
        for (points, triangles), primitive in zip(posed, model.primitives):
            joint = primitive['joints'][:, 0] if primitive['skinned'] else np.zeros(len(points), int)
            pts.append(points)
            tris.append(triangles + offset)
            cols.append(palette[joint[triangles[:, 0]] % 64])
            offset += len(points)
        frames.append((clip, time, np.concatenate(pts), np.concatenate(tris), np.concatenate(cols)))
    allp = np.concatenate([f[2] for f in frames])
    bounds = (np.minimum(allp.min(0), 0), allp.max(0))
    sheet = Image.new('RGB', (TILE * len(frames), TILE * 2 + 20), (20, 20, 24))
    draw = ImageDraw.Draw(sheet)
    for n, (clip, time, points, triangles, colours) in enumerate(frames):
        sheet.paste(render(points, triangles, colours, (2, 1, 0), bounds), (n * TILE, 20))       # side: z right
        sheet.paste(render(points, triangles, colours, (0, 1, 2), bounds), (n * TILE, 20 + TILE))  # front: x right
        low = points[:, 1].min()
        draw.text((n * TILE + 6, 4), f'{clip} {time:.2f}s  low {low * 100:.1f} cm', fill=(230, 230, 230))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print('wrote', out, len(frames), 'tiles')


if __name__ == '__main__':
    main()
