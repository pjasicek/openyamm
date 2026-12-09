#!/usr/bin/env python3
"""Top-down layout diagrams of the three maps (1024 px, north up) as references for the painted atlases."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import kore_data as K

LO, HI, PX = 20.0, 140.0, 1024


def p(x, y):
    k = PX / (HI - LO)
    return ((x - LO) * k, (y - LO) * k)


def pts(poly):
    return [p(x, y) for x, y in poly]


def circle(d, x, y, r, **kw):
    (cx, cy), k = p(x, y), PX / (HI - LO)
    d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], **kw)


FILL = {'skylight': '#9ad06a', 'hill': '#3f7d35', 'hedge': '#2f5f33', 'frost': '#dff1fa', 'silos': '#e8dcc0'}

for m in K.MAPS:
    im = Image.new('RGB', (PX, PX), '#05070c' if m['key'] == 'rind' else '#d9d2c0')
    d = ImageDraw.Draw(im)
    d.rectangle([p(23.5, 23.5), p(136.5, 136.5)], fill=m['ground'])
    for _, poly, colour in m['zones']:
        d.polygon(pts(poly), fill=colour)
    for lake in m['lakes']:
        d.polygon(pts(lake), fill='#4d9ad0')
    for river in m['water']:
        d.line(pts(river), fill='#4d9ad0', width=14, joint='curve')
    for ridge in m['ridges']:
        d.line(pts(ridge), fill='#dcebf5', width=18, joint='curve')
    if m.get('swath'):
        d.line(pts(m['swath']), fill='#e8d9a0', width=30)
    for _, x, y, r, kind in m['circles']:
        circle(d, x, y, r, fill=FILL[kind], outline='#f4efe2', width=6)
    if m['ring']:
        x, y, r = m['ring']
        circle(d, x, y, r, outline='#2b2f36', width=8)
    for road in m['roads']:
        d.line(pts(road), fill='#2b2f36' if m['key'] == 'rind' else '#cbb98a', width=8, joint='curve')
    if m['rail']:
        d.line(pts(m['rail']), fill='#f4efe2', width=5, joint='curve')
    for kind, x, y, _, _ in m['pins']:
        if kind in ('dungeon', 'gate', 'boss', 'mark'):
            circle(d, x, y, 1.6, fill={'dungeon': '#c2271d', 'gate': '#16b6c4', 'boss': '#7a2bc4',
                                        'mark': '#111111'}[kind])
    im.save(HERE / f'layout_{m["key"]}.png')
    print('layout', m['key'])
