#!/usr/bin/env python3
"""Tier C 03_left: the robe's holes are transparent (alpha 0) where the base is opaque; reviewers r1-r3 and the
orchestrator (2026-12-11): paint them dark, not see-through. Copies the tier's five masters to <out> and, in the given
views, makes every hole enclosed by the figure (alpha < 128 inside the filled figure) opaque with a dark cloth colour
(the darkest decile of the robe's own pixels round the hole, x 0.7), its edge feathered 1 px.
Usage: fill_holes.py <src dir> <out dir> <view> [<view> ...]; sheet review/masters_prep/holes_<view>.png"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for v in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    shutil.copyfile(src / f'{v}.png', out / f'{v}.png')
for v in sys.argv[3:]:
    im = np.asarray(Image.open(src / f'{v}.png').convert('RGBA')).astype(np.float64)
    fig = im[..., 3] >= 128
    holes = ndimage.binary_fill_holes(fig) & ~fig
    ring = ndimage.binary_dilation(holes, iterations=6) & fig
    px = im[ring][:, :3]
    lum = px.mean(1)
    dark = px[lum <= np.percentile(lum, 10)].mean(0) * 0.7
    res = im.copy()
    w = ndimage.gaussian_filter(holes.astype(np.float64), 0.7)
    w[holes] = 1
    w = np.clip(w, 0, 1)
    res[..., :3] = im[..., :3] * (1 - w[..., None]) + dark * w[..., None]
    res[..., 3] = np.maximum(im[..., 3], 255 * w)
    Image.fromarray(res.round().astype(np.uint8)).save(out / f'{v}.png')
    ys, xs = np.nonzero(holes)
    box = (max(xs.min() - 40, 0), max(ys.min() - 40, 0), min(xs.max() + 40, im.shape[1]), min(ys.max() + 40, im.shape[0]))
    tiles = []
    for arr in (im, res):
        bg = Image.new('RGBA', (im.shape[1], im.shape[0]), (230, 80, 200, 255))
        bg.alpha_composite(Image.fromarray(arr.round().astype(np.uint8)))
        tiles.append(bg.crop(box).convert('RGB'))
    sheet = Image.new('RGB', (tiles[0].width * 2 + 8, tiles[0].height), (30, 30, 30))
    sheet.paste(tiles[0], (0, 0))
    sheet.paste(tiles[1], (tiles[0].width + 8, 0))
    sheet.save(HERE / 'review' / 'masters_prep' / f'holes_{v}.png')
    print(v, 'holes filled px', int(holes.sum()), 'colour', dark.round().tolist())
