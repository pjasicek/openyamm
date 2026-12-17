"""F5. Show and measure LOD0 paint on the two faces of each fluke, without the viewer's reflections.

Usage: check_fluke_paint.py output.png tier_a.glb tier_b.glb tier_c.glb
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from fluke_frame import fluke_vertices, frame
from glb import Glb

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from clone_fill import raster


def render(path, row):
    model = Glb(path)
    origin, along, up, normal, _ = frame(model)
    prim, vertices = fluke_vertices(model, 0)
    p = model.doc['meshes'][0]['primitives'][prim]
    material = model.doc['materials'][p['material']]
    pbr = material['pbrMetallicRoughness']
    assert material['extras']['openyamm_specular'] == 0 and pbr['metallicFactor'] == 0
    img = model.image(model.doc['textures'][pbr['baseColorTexture']['index']]['source']).convert('RGB')
    pos = model.accessor(p['attributes']['POSITION']) - origin
    uv = model.accessor(p['attributes']['TEXCOORD_0'])
    triangles = model.accessor(p['indices']).reshape(-1, 3)
    triangles = triangles[np.isin(triangles[:, 0], vertices)]
    a, b, c = pos[triangles].transpose(1, 0, 2)
    facing = np.cross(b - a, c - a) @ normal
    center = (pos[vertices].min(axis=0) + pos[vertices].max(axis=0)) / 2
    for side in range(2):
        sign = 1 if side == 0 else -1
        camera = (pos - center) @ np.stack([along * sign, -up]).T
        plane = camera * 405 / [width, height] + [.5, .535]
        ids, coords = raster(np.c_[uv, np.ones(len(uv))], plane, triangles[sign * facing > 1e-8], height, width)
        mask = ids >= 0
        x, y = (coords[mask, :2] * img.size).astype(int).T
        rgb = np.asarray(img)[y, x]
        white = np.all(rgb > 225, axis=1).mean()
        median = np.median(rgb, axis=0).astype(int).tolist()
        print(path.name, sign, 'samples', len(rgb), 'median RGB', median, 'white %.2f%%' % (100 * white))
        panel = np.full((height, width, 3), [64, 69, 74], dtype=np.uint8)
        panel[mask] = rgb
        sheet.paste(Image.fromarray(panel), (width * side, height * row))
        label = f'{path.stem} · side {side + 1} · median RGB {median}'
        draw.text((width * side + 10, height * row + 4), label, font=font, fill='white')


width, height = 530, 380
sheet = Image.new('RGB', (width * 2, height * (len(sys.argv) - 2)))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype('DejaVuSans.ttf', 15)
for index, arg in enumerate(sys.argv[2:]):
    render(Path(arg), index)
sheet.save(sys.argv[1])
