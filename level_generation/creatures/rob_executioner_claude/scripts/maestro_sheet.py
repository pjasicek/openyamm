#!/usr/bin/env python3
"""Review sheet beside Maestro: a row of viewer shots above a row of native Maestro frames (nearest-neighbour upscale,
same height, on the viewer's grey), each pair labelled. A shot may be cropped to a box (x0,y0,x1,y1 in the shot's
pixels) and a frame to a box too, or to the top fraction of its alpha box with @top<f> (the head). Args: <out png> <label>=<shot png>[@box]=<frame png>[@box] ..."""
import sys
from PIL import Image, ImageDraw
OUT = sys.argv[1]; pairs = []
for spec in sys.argv[2:]:
    label, shot, frame = spec.split('=')
    def load(p):
        if '@top' in p:                               # the top fraction of the frame's alpha box (the head)
            path, fr = p.split('@top'); im = Image.open(path).convert('RGBA'); b = im.getbbox()
            return im.crop((b[0], b[1], b[2], b[1] + round((b[3] - b[1]) * float(fr))))
        if '@' in p:
            path, box = p.split('@'); im = Image.open(path).convert('RGBA'); return im.crop(tuple(int(v) for v in box.split(',')))
        return Image.open(p).convert('RGBA')
    pairs.append((label, load(shot), load(frame)))
H = 520; GREY = (88, 90, 94, 255)
cols = []
for label, s, f in pairs:
    s = s.resize((round(s.size[0] * H / s.size[1]), H), Image.LANCZOS)
    fb = f.getbbox() or (0, 0, f.size[0], f.size[1]); f = f.crop(fb)
    k = (H - 40) / f.size[1]
    f2 = f.resize((max(1, round(f.size[0] * k)), H - 40), Image.NEAREST)
    w = max(s.size[0], f2.size[0] + 40)
    col = Image.new('RGBA', (w, 2 * H + 30), GREY)
    col.paste(s, ((w - s.size[0]) // 2, 0), s)
    col.paste(f2, ((w - f2.size[0]) // 2, H + 30 + 20), f2)
    d = ImageDraw.Draw(col); d.rectangle((0, H, w, H + 28), fill=(20, 20, 20, 255)); d.text((6, H + 8), label, fill=(255, 255, 255, 255))
    cols.append(col)
W = sum(c.size[0] for c in cols) + 8 * (len(cols) - 1)
sheet = Image.new('RGBA', (W, cols[0].size[1]), (30, 30, 30, 255)); x = 0
for c in cols:
    sheet.paste(c, (x, 0)); x += c.size[0] + 8
sheet.convert('RGB').save(OUT); print('SHEET', OUT, sheet.size)
