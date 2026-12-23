"""bend_picture.py [out.png] [prefix]: frozen frames of scripts/froz.py (sprint .17 s, attack .80 s, death 1.40 s), forced LOD0 to LOD3 beside each other, front, side and back -> review/lod_bend_check.png and one sheet per clip in work/bend/"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; out = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'review/lod_bend_check.png'; pre = sys.argv[2] if len(sys.argv) > 2 else 'fz'; F = ImageFont.truetype('DejaVuSans.ttf', 22)
C = {'sprint': [('front', (1060, 330, 1360, 820)), ('side', (700, 330, 1000, 820)), ('back', (240, 330, 540, 820))], 'attack': [('front', (1090, 370, 1440, 870)), ('side', (750, 370, 1100, 870)), ('back', (270, 370, 620, 870))],
     'death': [('feet first', (980, 440, 1360, 680)), ('side', (560, 450, 1000, 680)), ('head first', (230, 440, 610, 710))]}
rows = []
for t, v in C.items():
    here = []
    for n, b in v:
        w = 600; h = round(w * (b[3] - b[1]) / (b[2] - b[0])); r = Image.new('RGB', (4 * w + 12, h + 4))
        for l in range(4): im = Image.open(P / f'review/ingame/{pre}_{t}_L{l}/01-close.png').convert('RGB').crop(b).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f'{t}, {n}, LOD{l}', font=F, fill='yellow', stroke_width=2, stroke_fill='black'); r.paste(im, (l * (w + 4), 0))
        here.append(r)
    s = Image.new('RGB', (here[0].width, sum(x.height for x in here))); y = 0
    for x in here: s.paste(x, (0, y)); y += x.height
    s.save(P / f'work/bend/{pre}_{t}.png'); rows.append(s)
s = Image.new('RGB', (rows[0].width, sum(x.height for x in rows))); y = 0
for x in rows: s.paste(x, (0, y)); y += x.height
s.save(out); print(out, s.size)
