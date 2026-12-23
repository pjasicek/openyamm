"""bob_sheet.py <out.png> <label=stem> ... : the strips of bob_strip.py under one another; yellow lines at the highest and lowest place of the head joint, the travel in words"""
import json, sys; from PIL import Image, ImageDraw
rows = []
for view in ('front', 'side'):
    for a in sys.argv[2:]:
        l, s = a.split('=', 1); j = json.load(open(s + '.json')); im = Image.open(f'{s}_{view}.png').convert('RGB'); d = ImageDraw.Draw(im); z = [h[2] for h in j['head']]; x = [h[0] for h in j['head']]; W, H = j['size']
        for v in (min(z), max(z)): y = H / 2 - (v - j['centre']) * j['per_m']; d.line((0, y, im.width, y), fill=(255, 230, 60), width=1)
        for i in range(8):
            if view == 'front': u = i * W + W / 2 + x[i] * j['per_m']; d.line((u, 0, u, 22), fill=(255, 90, 60), width=2); d.line((i * W + W / 2, 0, i * W + W / 2, 12), fill=(0, 0, 0), width=1)
        d.text((8, H - 30), f'{l}, {view}', fill=(255, 255, 120), font_size=22, stroke_width=2, stroke_fill=(0, 0, 0)); rows.append(im)
o = Image.new('RGB', (rows[0].width, sum(r.height + 4 for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height + 4
o.save(sys.argv[1]); print(sys.argv[1], o.size)
