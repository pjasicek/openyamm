#!/usr/bin/env python3
"""Offline preview of the whirlwind clips (README.md): the crossbow set's software raster (preview.py) with a weapon
template on the right hand's Weapon node and, optionally, one on the left hand's OffHandWeapon node, from the engine's
eye (60 degree vertical field, 16:9, crosshair).

    preview_spin.py <arms.glb> <out.png> <clip> <right weapon.glb|none> <left weapon.glb|none> [seconds ...]

Without seconds: 12 frames over the 0.5 s spin, tiled three to a row, and below them one picture of every frame laid
over each other (the sweep's path). numpy and Pillow only.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'dual_wield_20261114', 'scripts'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'crossbow_set_20261114', 'scripts'))
import preview  # noqa: E402
from bake_dual_clips import load_glb  # noqa: E402


class SpinScene(preview.Scene):
    def __init__(self, arms_path, weapons):
        j, blob = load_glb(arms_path)
        self.arms = preview.Arms(j, blob)
        self.skinned = []
        for node in j['nodes']:
            if 'mesh' not in node or 'skin' not in node:
                continue
            skin = j['skins'][node['skin']]
            inverse = preview.accessor(j, blob, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
            for primitive in j['meshes'][node['mesh']]['primitives']:
                a = primitive['attributes']
                faces = preview.accessor(j, blob, primitive['indices']).astype(int).reshape(-1, 3)
                self.skinned.append((preview.accessor(j, blob, a['POSITION']),
                                     preview.accessor(j, blob, a['JOINTS_0']).astype(int),
                                     preview.accessor(j, blob, a['WEIGHTS_0']), faces,
                                     preview.vertex_colours(j, blob, primitive), skin['joints'], inverse))
        self.weapons = {}
        for node, path in weapons.items():
            if path is None:
                continue
            j, blob = load_glb(path)
            meshes = []
            for primitive in (p for mesh in j['meshes'] for p in mesh['primitives']):
                meshes.append((preview.accessor(j, blob, primitive['attributes']['POSITION']),
                               preview.accessor(j, blob, primitive['indices']).astype(int).reshape(-1, 3),
                               preview.vertex_colours(j, blob, primitive)))
            self.weapons[node] = meshes

    def triangles(self, clip, seconds):
        arms = self.arms
        world = arms.world(arms.local(clip, seconds))
        eye = world[arms.index['Camera01']][:3, 3]
        out = []
        for positions, joints, weights, faces, colours, skin_joints, inverse in self.skinned:
            mats = np.array([world[n] for n in skin_joints]) @ inverse
            blended = np.einsum('vk,vkij->vij', weights, mats[joints])
            p = np.einsum('vij,vj->vi', blended[:, :3, :3], positions) + blended[:, :3, 3]
            out.append((p - eye, faces, colours))
        for node, meshes in self.weapons.items():
            m = world[arms.index[node]]
            for positions, faces, colours in meshes:
                out.append((positions @ m[:3, :3].T + m[:3, 3] - eye, faces, colours))
        return out


def main():
    if len(sys.argv) < 6:
        print(__doc__)
        return 2
    arms_path, out_path, clip, right, left = sys.argv[1:6]
    weapons = {'Weapon': None if right == 'none' else right, 'OffHandWeapon': None if left == 'none' else left}
    scene = SpinScene(arms_path, weapons)
    times = [float(s) for s in sys.argv[6:]] or [k * 0.5 / 12 for k in range(12)]
    pictures = [preview.render(scene, clip, t) for t in times]
    columns = 3
    rows = (len(pictures) + columns - 1) // columns
    w, h = preview.WIDTH, preview.HEIGHT
    overlay = None
    if len(sys.argv) == 6:
        # Every frame laid over each other: where they differ from the empty sky, the darker pixel wins.
        sky = Image.new('RGB', (w, h), tuple(int(c * 255) for c in (0.55, 0.62, 0.7)))
        overlay = sky
        for picture in pictures:
            overlay = ImageChops.darker(overlay, picture)
        ImageDraw.Draw(overlay).text((6, h - 16), f'{clip}: all {len(pictures)} frames', fill=(0, 0, 0))
    sheet = Image.new('RGB', (w * columns, h * (rows + (1 if overlay else 0))), (0, 0, 0))
    for index, picture in enumerate(pictures):
        sheet.paste(picture, ((index % columns) * w, (index // columns) * h))
    if overlay:
        sheet.paste(overlay, (w, rows * h))
    sheet.save(out_path)
    print('wrote', out_path)
    return 0


if __name__ == '__main__':
    sys.exit(main())
