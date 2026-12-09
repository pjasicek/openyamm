#!/usr/bin/env python3
"""C-07: a quick numeric-free look at the rig: the GLB posed at clip times (linear skinning, glb_pose), drawn flat-shaded
from the front (+z) and the left side, one tile per pose, pieces coloured by bone.

    pose_sheet.py <glb> <out.png> <clip:time> [<clip:time> ...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose  # noqa: E402


def draw(points, triangles, colour_of, axes, flip, size, span, centre):
    a, b = axes
    depth = 3 - a - b
    image = Image.new('RGB', (size, size), (40, 42, 46))
    d = ImageDraw.Draw(image)
    tris = points[triangles]
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    shade = 0.4 + 0.6 * np.abs(normal[:, depth])
    order = np.argsort(flip * tris[:, :, depth].mean(1))
    scale = size / span
    for i in order:
        q = [((x - centre[0]) * scale * (1 if a == 0 or flip > 0 else -1) + size / 2,
              size * 0.95 - (y - centre[1]) * scale) for x, y in tris[i][:, [a, b]]]
        d.polygon(q, fill=tuple(int(c * shade[i]) for c in colour_of[i]))
    d.line([(0, size * 0.95), (size, size * 0.95)], fill=(90, 90, 90))
    return image


def main():
    path, out, poses = sys.argv[1], sys.argv[2], sys.argv[3:]
    glb = glb_pose.Glb(path)
    model = glb_pose.Model(glb)
    primitive = model.primitives[0]
    triangles = primitive['triangles']
    bone = primitive['joints'][:, 0][triangles[:, 0]]
    rng = np.random.default_rng(5)
    palette = rng.integers(70, 255, (bone.max() + 1, 3))
    colour_of = palette[bone]
    size, span = 420, float(__import__("os").environ.get("SPAN", "1.15"))
    tiles = []
    for pose in poses:
        clip, time = pose.split(':')
        local = {} if clip == 'bind' else model.sample(clip, float(time))
        points = model.skinned_positions(model.world(local))[0][0]
        front = draw(points, triangles, colour_of, (0, 1), 1, size, span, (0.0, 0.0))
        side = draw(points, triangles, colour_of, (2, 1), 1, size, span, (0.0, 0.0))
        tile = Image.new('RGB', (size * 2, size + 20), (20, 20, 22))
        tile.paste(front, (0, 20))
        tile.paste(side, (size, 20))
        ImageDraw.Draw(tile).text((6, 4), f'{pose}  front | side (+z right)', fill=(230, 230, 230))
        tiles.append(tile)
    columns = 3
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * size * 2, rows * (size + 20)), (10, 10, 10))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % columns) * size * 2, (i // columns) * (size + 20)))
    sheet.save(out)
    print('wrote', out, sheet.size)


if __name__ == '__main__':
    main()
