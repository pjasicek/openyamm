#!/usr/bin/env python3
"""Before/after sheet for Robot B (11611): the original Darkside image 2 standing and firing frames, the bestiary
capture of the old body (MM6 sphere robot, review/bestiary/before_11611.png, 2026-11-21) and the new capture
(output/xeen_site_monsters/11611.png) -> review/bestiary/before_after_11611.png"""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
H = 420


def fit(im, h=H):
    im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (70, 70, 74, 255)); bg.alpha_composite(im)
    return bg.convert('RGB').resize((round(im.width * h / im.height), h), Image.NEAREST if im.height < 200 else Image.LANCZOS)


tiles = [('original D2 (standing)', fit(Image.open(ROOT / 'native/mon_0000.png'))),
         ('original D2 (firing)', fit(Image.open(ROOT / 'native/att_0001.png'))),
         ('before: MM6 sphere robot', fit(Image.open(ROOT / 'review/bestiary/before_11611.png'))),
         ('after: xeen_annihilator', fit(Image.open(REPO / 'output/xeen_site_monsters/11611.png')))]
W = sum(t.width for _, t in tiles) + 20 * (len(tiles) + 1)
S = Image.new('RGB', (W, H + 60), (30, 30, 34)); d = ImageDraw.Draw(S); x = 20
for label, t in tiles:
    S.paste(t, (x, 40)); d.text((x, 12), label, fill=(230, 230, 230)); x += t.width + 20
S.save(ROOT / 'review/bestiary/before_after_11611.png'); print('SHEET', ROOT / 'review/bestiary/before_after_11611.png')
