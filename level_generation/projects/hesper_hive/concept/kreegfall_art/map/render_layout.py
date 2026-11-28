#!/usr/bin/env python3
"""Render Kreegfall's layout from concept/two_maps/design.py as the composition reference for the atlas painting.

Writes layout_render.png (no text, attached to the Codex brief) and layout_labelled.png (with names, for review).
Image covers cells 12-148 of the 160-cell grid; north is up (design y grows south, as in the Studio sketches).

    python3 render_layout.py
"""
import importlib.util
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('design', HERE.parents[1] / 'two_maps' / 'design.py')
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
M = design.MAP

PX = 1024
O = 12.0                                 # crop: cells 12..148 (the walkable square plus a band of rim)
K = PX / (design.GRID - 2 * O)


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


def render(labelled):
    img = Image.new('RGB', (PX, PX), (34, 26, 30))
    d = ImageDraw.Draw(img)
    # regions (walkable), extended into the rim by the edges drawn after
    tint = {'ash': (66, 60, 62), 'creep': (96, 34, 42)}
    for region in M['regions']:
        poly(d, region['poly'], fill=tint[region['tint']])
    # rim continuations of the four edges
    poly(d, [(0, 126), (160, 124), (160, 160), (0, 160)], fill=(214, 96, 26))                 # Ember Sea
    poly(d, [(0, 0), (27.5, 0), (28, 108), (23.5, 110), (22, 127), (0, 128)], fill=(18, 16, 24))                      # Glass Wall
    poly(d, [(0, 0), (160, 0), (160, 22), (120, 27.5), (27.5, 27.5), (0, 27.5)], fill=(62, 28, 48))  # Creep Ridge
    poly(d, [(132.5, 36), (160, 34), (160, 160), (131, 160), (131, 124)], fill=(8, 6, 8))    # the Rift
    # the Brimstone Gap: a canyon cut through to the corner
    poly(d, [(128, 24), (136, 18), (160, 6), (160, 18), (138, 32), (131, 33)], fill=(120, 104, 40))
    for kind, name, pts in M['edges']:
        col = {'sea': (232, 112, 30), 'cliff': (24, 20, 30), 'rift': (6, 4, 6)}[kind]
        if name == 'The Creep Ridge':
            col = (70, 30, 54)
        poly(d, pts, fill=col)
    # lava glow at the rift floor and the sea shore
    line(d, [(134, 40), (134.5, 124)], (180, 60, 20), 3)
    # ichor mere
    for pts in M['ichor']:
        poly(d, pts, fill=(140, 30, 86))
    # areas
    area_col = {'mesa': (96, 88, 96), 'camp': (78, 52, 52), 'glass': (26, 22, 34), 'strike': (74, 62, 58),
                'ridge': (70, 62, 66), 'hall': (70, 40, 74), 'rib': (110, 44, 50), 'clutch': (120, 40, 44),
                'gapfort': (52, 40, 50)}
    for key, name, pts in M['areas']:
        poly(d, pts, fill=area_col[key])
    # lava rivers and roads
    for pts in M['lava']:
        line(d, pts, (240, 120, 30), 9)
    for pts in M['roads']:
        line(d, pts, (150, 140, 138), 4)
    # landmark glyphs
    # Gate Mesa: a raised table with the pale Ancient ring on it
    x, y = p((33, 120))
    d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(230, 226, 214), width=5)
    # Fallen Pod crater
    for key, name, cx, cy, r in M['circles']:
        x, y = p((cx, cy))
        R = r * K
        d.ellipse((x - R, y - R, x + R, y + R), fill=(40, 30, 30), outline=(110, 90, 80), width=4)
        d.ellipse((x - R * 0.5, y - R * 0.35, x + R * 0.5, y + R * 0.35), fill=(190, 70, 30))
    # Ashgate: a ring wall of bone tusks with domes and the crucible chimney
    cx, cy = (75, 94)
    for i in range(36):
        a = i / 36 * 2 * math.pi
        x, y = p((cx + 11.5 * math.cos(a), cy + 10.5 * math.sin(a)))
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(226, 214, 184))
    for dx, dy in ((-5, -4), (5, -5), (-4, 5), (6, 4)):
        x, y = p((cx + dx, cy + dy))
        d.ellipse((x - 11, y - 8, x + 11, y + 8), fill=(150, 40, 44), outline=(226, 214, 184), width=2)
    for key, (x, y) in (('d01', (70, 90)), ('d02', (83, 98))):
        x, y = p((x, y))
        d.rectangle((x - 6, y - 6, x + 6, y + 6), fill=(30, 20, 30), outline=(240, 120, 30), width=2)
    x, y = p((77, 91))
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(170, 40, 110))       # Well of Fury
    # Strike Field craters
    for cx, cy, r in ((102, 110, 2.2), (110, 116, 3), (118, 110, 2.4), (106, 120, 1.8), (121, 118, 2)):
        x, y = p((cx, cy))
        R = r * K
        d.ellipse((x - R, y - R, x + R, y + R), fill=(36, 28, 28), outline=(200, 90, 30), width=2)
    # Glassfall: black glass spikes
    for i in range(70):
        gx = 30 + (i * 37 % 19)
        gy = 58 + (i * 53 % 30)
        x, y = p((gx, gy))
        d.polygon([(x, y - 9), (x - 3, y + 3), (x + 3, y + 3)], fill=(60, 54, 80))
    # the Derelict: a pale hull lying over the rift lip
    poly(d, [(115, 90), (128, 88), (136, 91), (128, 95), (115, 94)], fill=(196, 196, 200))
    # Hall of Sins: an L of a temple
    poly(d, [(73, 60), (89, 60), (89, 66), (79, 66), (79, 73), (73, 73)], fill=(110, 60, 118), outline=(226, 214, 184))
    x, y = p((81, 66))
    d.polygon([(x, y - 14), (x - 7, y + 4), (x + 7, y + 4)], fill=(226, 214, 184))
    # Rib Forest: arcs of ribs
    for i in range(22):
        rx = 31 + (i * 41 % 26)
        ry = 31 + (i * 29 % 16)
        x, y = p((rx, ry))
        d.arc((x - 10, y - 10, x + 10, y + 10), 200, 340, fill=(226, 214, 184), width=3)
    x, y = p((44, 36))
    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(60, 10, 20), outline=(200, 80, 90), width=3)  # the Gullet
    # Leviathan fossil: a spine with ribs and the skull at the east end
    line(d, M['fossil'], (226, 214, 184), 7)
    for t in range(1, 30):
        f = t / 30
        seg = 0 if f < 0.5 else 1
        a, b = M['fossil'][seg], M['fossil'][seg + 1]
        g = f * 2 - seg
        x, y = (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g)
        line(d, [(x, y - 3), (x + 0.6, y + 3.5)], (210, 198, 170), 3)
    x, y = p((98, 31))
    d.ellipse((x - 18, y - 13, x + 18, y + 13), fill=(226, 214, 184))
    d.ellipse((x - 6, y - 5, x + 2, y + 3), fill=(30, 20, 20))
    # Clutch Fields: egg pods
    for i in range(80):
        ex = 104 + (i * 37 % 25)
        ey = 41 + (i * 53 % 17)
        x, y = p((ex, ey))
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(220, 90, 70))
    # Gap fort: walls across the canyon
    poly(d, [(122, 28), (132, 28), (132, 36), (122, 36)], outline=(226, 214, 184), width=4)
    for cx, cy in ((122, 28), (132, 28), (132, 36), (122, 36)):
        x, y = p((cx, cy))
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(80, 40, 70), outline=(226, 214, 184), width=2)
    # bridges, spawning pods, wells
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
        if code in ('D01', 'D02'):
            continue
        x, y = p((dx, dy))
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(20, 10, 14), outline=(240, 120, 30), width=3)
    # Creep beacon and pylon
    for bx, by in ((106, 66), (31, 96)):
        x, y = p((bx, by))
        d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(210, 230, 240), width=3)
    if labelled:
        for key, name, pts in M['areas']:
            lx, ly = design.LABEL_AT.get(key, (sum(q[0] for q in pts) / len(pts), max(q[1] for q in pts) + 2))
            x, y = p((lx, ly))
            d.text((x, y), name, fill=(255, 255, 255), anchor='mm')
        for name, x0, y0, _ in M['pois']:
            x, y = p((x0, y0))
            d.text((x + 8, y - 12), name, fill=(255, 230, 160))
        for kind, name, pts in M['edges']:
            cx = sum(q[0] for q in pts) / len(pts)
            cy = sum(q[1] for q in pts) / len(pts)
            x, y = p((cx, cy))
            d.text((x, y), name, fill=(255, 255, 255), anchor='mm')
        # walkable square
        a, b = design.WALK
        d.rectangle(p((a, a)) + p((b, b)), outline=(255, 255, 255))
    return img


if __name__ == '__main__':
    render(False).save(HERE / 'layout_render.png')
    render(True).save(HERE / 'layout_labelled.png')
    print('wrote', HERE / 'layout_render.png', HERE / 'layout_labelled.png')
