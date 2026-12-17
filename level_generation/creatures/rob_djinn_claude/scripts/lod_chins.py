"""Check Djinn head materials at each level, unlit and in bind pose.
Samples the actual tier's base colour and alpha test. The second row at each tier
is a close-up of underside and side profile to check the chin mask in particular.
"""
from pathlib import Path
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from glb import Glb
from texlib import bilinear

project = Path(__file__).resolve().parents[1]
g = Glb(sys.argv[1])
meshes = g.doc["meshes"]
indices = [0] + meshes[0]["extras"]["openyamm_lods"]
size = 280
scale = 2
width = size * scale
target = project / "review/t2r/lod_chins.png"
sheet = Image.new("RGB", (4 * size, 6 * (size + 24)), "#282b31")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)


def render(mesh, tier, angle, elevation):
    r = math.radians(angle)
    e = math.radians(elevation)
    yaw = np.array([[np.cos(r), 0, -np.sin(r)], [0, 1, 0], [np.sin(r), 0, np.cos(r)]])
    pitch = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    depth = np.full((width, width), -np.inf)
    rgb = np.full((width, width, 3), 77, np.uint8)
    for prim in mesh["primitives"]:
        mapping = prim["extensions"]["KHR_materials_variants"]["mappings"]
        mat = next(g.doc["materials"][v["material"]] for v in mapping if tier in v["variants"])
        tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        img = np.asarray(g.image(g.doc["textures"][tex]["source"]).convert("RGBA"))
        masked = mat.get("alphaMode") == "MASK"
        idx = g.accessor(prim["indices"]).reshape(-1, 3)
        pos = g.accessor(prim["attributes"]["POSITION"])[idx]
        uv = g.accessor(prim["attributes"]["TEXCOORD_0"])[idx]
        pts = (pos - [0, 1.83, .067]) @ yaw @ pitch
        screen = pts[:, :, :2] * [width / .365, -width / .365] + width / 2
        for i, tri in enumerate(screen):
            x0, y0 = np.maximum(0, np.floor(tri.min(0)).astype(int))
            x1, y1 = np.minimum(width, np.ceil(tri.max(0)).astype(int))
            if x0 >= x1 or y0 >= y1:
                continue
            y, x = np.mgrid[y0:y1, x0:x1]
            matrix = np.c_[tri, np.ones(3)]
            if abs(np.linalg.det(matrix)) < 1e-8:
                continue
            bary = np.c_[x.ravel() + .5, y.ravel() + .5, np.ones(x.size)] @ np.linalg.inv(matrix)
            z = bary @ pts[i, :, 2]
            valid = (bary.min(1) >= -1e-6) & (z > depth[y.ravel(), x.ravel()])
            if not valid.any():
                continue
            samples = bilinear(img, bary[valid] @ uv[i])
            visible = samples[:, 3] >= (127.5 if masked else 0)
            rows, cols = y.ravel()[valid][visible], x.ravel()[valid][visible]
            depth[rows, cols] = z[valid][visible]
            rgb[rows, cols] = samples[visible, :3]
    return Image.fromarray(rgb).resize((size, size), Image.Resampling.LANCZOS)


for t in range(3):
    for j, (angle, elevation) in enumerate([(0, 0), (65, 20)]):
        for level, mi in enumerate(indices):
            image = render(meshes[mi], t, angle, elevation)
            x, y = level * size, (2 * t + j) * (size + 24)
            draw.text((x + 7, y + 3), f"Djinn {'ABC'[t]}   LOD{level}   {angle}°", font=font)
            sheet.paste(image, (x, y + 24))
sheet.save(target)
