"""Compose clip_sheet.py tiles: compose_sheet.py <tiles dir>"""
import sys, json
from PIL import Image, ImageDraw
m = json.load(open(sys.argv[1] + '/meta.json'))
s = Image.new('RGB', (m['W'] * m['cols'], m['H'] * m['rows']))
for r, c, p, lab in m['tiles']:
    im = Image.open(p).convert('RGB'); ImageDraw.Draw(im).text((4, 4), lab, fill=(255, 255, 0)); s.paste(im, (c * m['W'], r * m['H']))
s.save(m['out']); print(m['out'])
