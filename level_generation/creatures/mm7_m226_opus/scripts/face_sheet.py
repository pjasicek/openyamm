"""Puts the pictures of face_sheet.sh and the head masters on one sheet, eyes level, at one scale."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; S = 900; ft = ImageFont.load_default(28); a = Image.open(T / 'fs_a.png').convert('RGB'); e = Image.open(T / 'fs_mouth.png').convert('RGB'); cut = lambda im, k: im.crop((k * S, 0, k * S + S, S))
def master(n, c, mm): im = Image.open(P / 'references_head' / n).convert('RGB'); h = 145 / mm; return im.crop((round(c[0] - h), round(c[1] - h), round(c[0] + h), round(c[1] + h))).resize((S, S), Image.LANCZOS)
C = [('front', cut(a, 0)), ('his right three-quarter', cut(a, 2)), ('profile', cut(a, 3)), ('eyes', Image.open(T / 'fs_eye.png').convert('RGB')), ('master', master('00_front.png', (656, 548), .288)), ('master', master('01_three_quarter.png', (700, 482), .262)), ('master', master('02_profile.png', (1098 - 105 / .29, 500), .29)), ('mouth', cut(e, 0)),
     ('his left three-quarter', cut(a, 1)), ('from below', cut(a, 4)), ('mouth, three-quarter', cut(e, 1))]
o = Image.new('RGB', (4 * S, 3 * S), (40, 44, 50)); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(C): x, y = i % 4 * S, i // 4 * S; o.paste(im, (x, y)); d.rectangle((x, y, x + 14 + d.textlength(t, ft), y + 40), fill=(20, 22, 26)); d.text((x + 8, y + 4), t, fill='white', font=ft)
o.save(sys.argv[1]); print(sys.argv[1], o.size)
