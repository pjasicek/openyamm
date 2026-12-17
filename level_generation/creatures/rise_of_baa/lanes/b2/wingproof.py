"""Inspect Plague Serpentfly wings with lighting off. Draw only the front faces of each side.

Pass a tier C review GLB baked with rob_review_viewer.py and the destination PNG. Both wing faces are
geometry in the base model. The region ramps have already been applied to the review copy.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'rob_serpentfly_claude/scripts'))
from glb import Glb

model = Glb(sys.argv[1])
doc = model.doc
width, height = 770, 225
sheet = Image.new('RGB', (width * 2, height * 4), '#41454b')
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype('DejaVuSans.ttf', 15)


def draw_wings(prim, sign):
    mat = doc['materials'][prim['material']]
    pbr = mat['pbrMetallicRoughness']
    assert mat['name'].startswith('DflyWing_C')
    assert mat['extras']['openyamm_specular'] == 0 and pbr['metallicFactor'] == 0
    base = model.image(doc['textures'][pbr['baseColorTexture']['index']]['source']).convert('RGB')
    pixels = np.asarray(base)
    triangles = model.accessor(prim['indices']).reshape(-1, 3)
    uv = model.accessor(prim['attributes']['TEXCOORD_0']) * base.size
    points = model.accessor(prim['attributes']['POSITION'])
    projection = points[:, [0, 2]] * [575, sign * 575] + [width / 2, height / 2 + sign * .217 * 575 + 10]
    plane = np.full((height, width), -np.inf)
    out = np.full((height, width, 3), [65, 69, 75], dtype=np.uint8)
    for indices in triangles:
        a, b, c = projection[indices]
        matrix = np.stack((b - a, c - a), axis=1)
        if np.linalg.det(matrix) > -1e-8:
            continue
        x0, y0 = np.floor(projection[indices].min(axis=0)).astype(int)
        x1, y1 = np.ceil(projection[indices].max(axis=0)).astype(int)
        y, x = np.mgrid[y0:y1, x0:x1].reshape(2, -1)
        s, t = np.linalg.inv(matrix) @ (np.array([x, y]) + .5 - a[:, None])
        weights = np.array([1 - s - t, s, t]).T
        depth = weights @ (points[indices, 1] * sign)
        visible = (weights.min(axis=1) >= 0) & (depth > plane[y, x])
        px, py = (weights[visible] @ uv[indices]).astype(int).T
        plane[y[visible], x[visible]] = depth[visible]
        out[y[visible], x[visible]] = pixels[py, px]
    covered = np.isfinite(plane)
    print(mat['name'], sign, 'px', covered.sum(), 'neutral white (>230 in every channel)',
          np.all(out[covered] > 230, axis=1).sum())
    return Image.fromarray(out)


for level, mesh in enumerate([0] + doc['meshes'][0]['extras']['openyamm_lods']):
    wing = doc['meshes'][mesh]['primitives'][1]
    for col, (name, direction) in enumerate([('above', 1), ('below', -1)]):
        sheet.paste(draw_wings(wing, direction), (col * width, level * height))
        draw.text((col * width + 10, level * height + 5), f'LOD{level} · {name} · unlit albedo', fill='white', font=font)
sheet.save(sys.argv[2])
