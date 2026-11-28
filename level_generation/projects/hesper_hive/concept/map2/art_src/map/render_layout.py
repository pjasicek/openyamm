#!/usr/bin/env python3
"""Render Vharakesh's layout from concept/map2/design.py as the composition reference for the atlas painting.

Writes layout_render.png (no text, attached to the Codex brief) and layout_labelled.png (with names, for review).
Image covers cells 12-148 of the 160-cell grid; north is up (design y grows south). Same method as map 1's
concept/kreegfall_art/map/render_layout.py.

    python3 render_layout.py
"""
import importlib.util
import math
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('design2', HERE.parents[1] / 'design.py')
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
M = design.MAP

PX = 1024
O = 12.0
K = PX / (design.GRID - 2 * O)
BONE = (226, 214, 184)


def p(pt):
    return ((pt[0] - O) * K, (pt[1] - O) * K)


def poly(d, pts, **kw):
    d.polygon([p(q) for q in pts], **kw)


def line(d, pts, fill, width):
    d.line([p(q) for q in pts], fill=fill, width=width, joint='curve')
    r = width / 2
    for q in pts:
        x, y = p(q)
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def circle(d, c, r, **kw):
    x, y = p(c)
    R = r * K
    d.ellipse((x - R, y - R, x + R, y + R), **kw)


def render(labelled):
    img = Image.new('RGB', (PX, PX), (30, 24, 28))
    d = ImageDraw.Draw(img)
    # walkable regions: the Shelf sulphur-dark, the Crown block black glass highland round the caldera
    tint = {'brim': (92, 80, 40), 'crown': (30, 22, 30)}
    for region in M['regions']:
        poly(d, region['poly'], fill=tint[region['tint']])
    # sulphur terraces: brighter yellow bands across the Shelf's middle
    for y0 in (48, 58, 88, 100):
        poly(d, [(30, y0), (70, y0 - 1), (70, y0 + 2.2), (30, y0 + 3.2)], fill=(150, 128, 44))
    # rim continuations of the four edges
    poly(d, [(0, 0), (27.5, 0), (28, 118), (23.5, 120), (23.5, 160), (0, 160)], fill=(16, 14, 22))   # Glass Teeth
    poly(d, [(0, 0), (160, 0), (160, 27.5), (0, 27.5)], fill=(40, 34, 40))                           # Ashen Heights
    poly(d, [(136.5, 0), (160, 0), (160, 86), (136.5, 86)], fill=(40, 34, 40))                       # heights, NE
    poly(d, [(124, 86), (160, 86), (160, 160), (110, 160), (114, 128), (120, 110)], fill=(232, 112, 30))  # Burning Sea
    poly(d, [(0, 132.5), (110, 132.5), (112, 160), (0, 160)], fill=(14, 10, 10))                     # Sulphur Scarp
    poly(d, [(0, 141), (113, 141), (113, 160), (0, 160)], fill=(214, 96, 26))                        # lava below it
    for kind, name, pts in M['edges']:
        col = {'sea': (238, 120, 34), 'cliff': (20, 18, 28), 'scarp': (120, 100, 30)}[kind]
        if name == 'The Ashen Heights':
            col = (48, 40, 46)
        poly(d, pts, fill=col)
    # the Gap: Kreegfall's canyon arriving through the Glass Teeth to the west edge
    poly(d, [(0, 117), (24, 118), (30, 121), (24, 126), (0, 127)], fill=(120, 104, 40))
    # the Crown: lava ring round the caldera cliffs, the caldera floor, the shield dome outline
    cx, cy, r = M['caldera']
    circle(d, (cx, cy), r + 3.2, fill=(220, 90, 26))
    circle(d, (cx, cy), r + 1.2, fill=(12, 8, 12))
    circle(d, (cx, cy), r, fill=(46, 22, 26))
    circle(d, (cx, cy), r + 4.6, outline=(200, 40, 50), width=3)
    # areas
    area_col = {'mouth': (110, 96, 50), 'geysers': (168, 140, 48), 'forge': (40, 30, 36), 'roost': (26, 22, 30),
                'ridges': (60, 44, 52), 'city': (74, 32, 40), 'causeway': (226, 214, 184)}
    for key, name, pts in M['areas']:
        if key == 'causeway':
            continue
        poly(d, pts, fill=area_col[key])
    # the ruins zone: pale alloy ground with tower plinths
    poly(d, M['ruins'], fill=(120, 128, 136))
    for i in range(16):
        tx = 56 + (i * 37 % 40)
        ty = 100 + (i * 23 % 26)
        x, y = p((tx, ty))
        d.rectangle((x - 7, y - 7, x + 7, y + 7), fill=(200, 206, 212), outline=(150, 30, 40), width=2)
        d.rectangle((x - 2, y - 2, x + 2, y + 2), fill=(90, 170, 240))
    x, y = p((88, 120))                                   # the Archive spire
    d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(235, 238, 240), outline=(170, 30, 50), width=5)
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(90, 170, 240))
    # lava rivers (the Hellforge runoff and the sea inlet) and roads
    for pts in M['lava']:
        line(d, pts, (240, 120, 30), 9)
    for pts in M['roads']:
        line(d, pts, (150, 140, 138), 4)
    # the rib causeway: a pale spine with ribs out over the sea to the Storm Spire
    line(d, [(110, 103), (128, 103)], BONE, 6)
    for t in range(9):
        x = 111 + t * 2
        line(d, [(x, 100.5), (x, 105.5)], BONE, 2)
    x, y = p((130, 103))
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(40, 30, 44), outline=(140, 230, 140), width=3)
    # geyser vents and lightning circles
    for gx, gy in ((57, 67), (62, 72), (66, 66), (58, 79), (66, 79), (61, 75)):
        x, y = p((gx, gy))
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 150, 40), outline=(30, 20, 20), width=2)
    for lx, ly in ((50, 44), (55, 48), (48, 50)):
        circle(d, (lx, ly), 2.2, outline=(160, 240, 170), width=2)
    # the Hellforge on its cliff: a dark mass with fire
    poly(d, [(33, 64), (42, 62), (44, 70), (35, 72)], fill=(70, 34, 50), outline=BONE)
    # wyrm cliffs: ridges
    for i in range(5):
        x0 = 34 + i * 4.5
        line(d, [(x0, 30), (x0 + 3, 38)], (60, 54, 70), 4)
    # gun ridges: six turrets
    for i in range(6):
        x, y = p((82 + i * 8.5, 83))
        d.polygon([(x, y - 9), (x - 7, y + 5), (x + 7, y + 5)], fill=(90, 50, 80), outline=BONE)
    # Hornholt: dense dark-red blocks round the crater, brood spires, the Blooding Ring
    for i in range(46):
        a = i / 46 * 2 * math.pi
        rr = 12 + (i * 7 % 9)
        bx, by = 102 + rr * math.cos(a), 54 + rr * 0.85 * math.sin(a)
        if math.hypot(bx - 102, by - 52) > 22:
            continue
        x, y = p((bx, by))
        d.rectangle((x - 5, y - 4, x + 5, y + 4), fill=(110, 40, 50))
    for key, name, cx_, cy_, rr in M['circles']:
        circle(d, (cx_, cy_), rr, fill=(22, 14, 16), outline=(120, 80, 70), width=3)
    poly(d, [(98, 44), (110, 42), (112, 46), (100, 50)], fill=(80, 40, 80), outline=(240, 120, 30))  # hive-ship
    for sx, sy in M['spires']:
        x, y = p((sx, sy))
        d.polygon([(x, y - 11), (x - 6, y + 5), (x + 6, y + 5)], fill=(230, 200, 60))
    circle(d, (90, 64), 2.4, outline=BONE, width=3)
    # passes through the caldera wall
    for x0, y0, name in M['passes']:
        x, y = p((x0, y0))
        d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(240, 120, 30))
    # bridges, pods, casks, wells
    for bx, by, name in M['bridges']:
        x, y = p((bx, by))
        d.rectangle((x - 6, y - 6, x + 6, y + 6), fill=(190, 180, 168))
    for px_, py_ in M['pods']:
        x, y = p((px_, py_))
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(250, 150, 40))
    for code, fx, fy in M['fonts']:
        x, y = p((fx, fy))
        d.polygon([(x, y - 7), (x - 6, y + 4), (x + 6, y + 4)], fill=(190, 60, 150))
    # dungeon mouths
    for code, name, size, dx, dy, _ in M['dungeons']:
        if code in ('D10', 'D13'):
            continue
        x, y = p((dx, dy))
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(20, 10, 14), outline=(240, 120, 30), width=3)
    if labelled:
        for key, name, pts in M['areas']:
            lx = sum(q[0] for q in pts) / len(pts)
            ly = max(q[1] for q in pts) + 2
            x, y = p((lx, ly))
            d.text((x, y), name, fill=(255, 255, 255), anchor='mm')
        for name, x0, y0, _ in M['pois']:
            x, y = p((x0, y0))
            d.text((x + 8, y - 12), name, fill=(255, 230, 160))
        for code, name, size, dx, dy, _ in M['dungeons']:
            x, y = p((dx, dy))
            d.text((x + 8, y + 4), f'{code} {name}', fill=(255, 160, 120))
        for kind, name, pts in M['edges']:
            cx_ = sum(q[0] for q in pts) / len(pts)
            cy_ = sum(q[1] for q in pts) / len(pts)
            x, y = p((cx_, cy_))
            d.text((x, y), name, fill=(255, 255, 255), anchor='mm')
        x, y = p((74, 116))
        d.text((x, y), 'Ruins of the Eaten', fill=(150, 210, 255), anchor='mm')
        a, b = design.WALK
        d.rectangle(p((a, a)) + p((b, b)), outline=(255, 255, 255))
    return img


if __name__ == '__main__':
    render(False).save(HERE / 'layout_render.png')
    render(True).save(HERE / 'layout_labelled.png')
    print('wrote', HERE / 'layout_render.png', HERE / 'layout_labelled.png')
