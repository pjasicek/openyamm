#!/usr/bin/env python3
"""Vharakesh's journal and HUD map (lane V-O, K9's tool) (1024 x 1024 over the whole 160 terrain frame, +/-40,960; K1's v2 rule).

A top-down picture from the installed map: the terrain material preview (tools/materials.py --preview), shaded by
the built heights, the lava glowing, the BModels' roofs drawn over it. Cinder's Blender minimap recipe
(level_generation/minimaps) reads the classic 128 frame only; this numpy picture is the cheap stand-in until it reads
a v2 frame.

    python3 tools/minimap.py     (after build.py --maps vharakesh)
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MAP = Path(__file__).resolve().parents[1]
PROJECT = MAP.parents[1]
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive'
WORLD = OUT / 'root/worlds/hesper'
SIZE = 1024
HALF = 40960


def main():
    odm = WORLD / 'maps/hh_vharakesh.odm'
    with tempfile.TemporaryDirectory() as folder:
        export = Path(folder) / 'export.json'
        subprocess.run([REPO / 'openyamm-studio/build-hesper/oymap', 'export', odm, '--out', export], check=True,
                       capture_output=True)
        data = json.loads(export.read_text())['map']
    terrain = data['terrain']
    side = terrain['width']
    heights = np.array(terrain['height_map'], np.float32).reshape(side, side) * terrain['height_scale']
    ground = Image.open(OUT / 'V-O/ground.png').convert('RGB').resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    rgb = np.asarray(ground, np.float32) / 255
    h = np.asarray(Image.fromarray(heights).resize((SIZE, SIZE), Image.Resampling.BILINEAR), np.float32)
    units = 2 * HALF / SIZE
    gy, gx = np.gradient(h, units)
    shade = np.clip(0.78 + (gx * -0.6 + gy * -0.6) * 0.9, 0.35, 1.25)
    rgb = rgb * shade[..., None]
    image = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    draw = ImageDraw.Draw(image, 'RGBA')

    def px(x, y):
        return (x + HALF) / units, (HALF - y) / units

    for model in data['bmodels']:
        vertices = model['vertices']
        for face in model['faces']:
            if face['attributes'] & 0x2000 or len(face['vertices']) < 3 or face['plane_normal'][2] < 0.3 * 65536:
                continue
            poly = [px(vertices[i][0], vertices[i][1]) for i in face['vertices']]
            draw.polygon(poly, fill=(58, 30, 52, 235), outline=(150, 110, 120, 255))
    image = image.filter(ImageFilter.SMOOTH)
    target = PROJECT / 'art/ui/install/icons_x2/hh_vharakesh.png'
    image.save(OUT / 'V-O/minimap.png')
    shutil.copy2(OUT / 'V-O/minimap.png', target)
    shutil.copy2(OUT / 'V-O/minimap.png', WORLD / 'icons_x2/hh_vharakesh.png')
    print(target)


if __name__ == '__main__':
    main()
