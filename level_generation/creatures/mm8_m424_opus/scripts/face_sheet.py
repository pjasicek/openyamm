"""Puts the pictures of face_sheet.sh and the head masters on one sheet."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; S = 1000; ft = ImageFont.load_default(30); a = Image.open(T / 'fs_a.png').convert('RGB')
def master(n, box): im = Image.open(P / 'references_head' / n).convert('RGB'); w, h = im.size; s = box[2] * w; return im.crop((round(box[0] * w - s / 2), round(box[1] * h - s / 2), round(box[0] * w + s / 2), round(box[1] * h + s / 2))).resize((S, S), Image.LANCZOS)
C = [('game mesh, front', a.crop((0, 0, S, S))), ('master, front', master('00_front.png', (.5, .47, .62))), ('game mesh, three-quarter (his left)', a.crop((S, 0, 2 * S, S))), ('master, three-quarter', master('01_three_quarter_v2.png', (.5, .47, .62))),
     ('game mesh, three-quarter (his right)', a.crop((2 * S, 0, 3 * S, S))), ('game mesh, from below', a.crop((3 * S, 0, 4 * S, S))), ('both eyes, front', Image.open(T / 'fs_eye.png').convert('RGB')), ('mouth and nostrils, front', Image.open(T / 'fs_mouth.png').convert('RGB'))]
C += [('his left eye', Image.open(T / 'fs_eye2.png').convert('RGB')), ('mouth and nostrils from below', Image.open(T / 'fs_mouth2.png').convert('RGB'))]
o = Image.new('RGB', (4 * S, 3 * S), (40, 44, 50)); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(C): x, y = i % 4 * S, i // 4 * S; o.paste(im, (x, y)); d.rectangle((x, y, x + 14 + d.textlength(t, ft), y + 44), fill=(20, 22, 26)); d.text((x + 8, y + 5), t, fill='white', font=ft)
o.save(P / 'review/face_sheet.png'); print(P / 'review/face_sheet.png', o.size)
