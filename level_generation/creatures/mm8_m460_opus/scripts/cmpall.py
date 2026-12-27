"""review/B_compare.png: sprite | old (first STOP B) | new at equal height of the body (hair to hem), front, three-quarter and side; written after the lead's cmpall.py. cmpall.py"""
from pathlib import Path; from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[1] / 'review'; s = Image.open(R / 'lead_native/m460_stand.png').convert('RGB'); H = 1100
def model(f, k, top, wide=(.80, .66)): im = Image.open(R / f).convert('RGB'); w = im.width // 5; px = w / 2.10; y = lambda z: w / 2 - (z - .96) * px; im = im.crop((w * k + round(w / 2 - wide[0] * px), round(y(top + .13)), w * k + round(w / 2 + wide[1] * px), round(y(.015)))); h = round(H * (top + .115) / (top - .015)); return im.resize((round(im.width * h / im.height), h), 3)
tiles = []
for k, box in ((0, (50, 0, 668, 1137)), (1, (860, 0, 1296, 1137)), (2, (1522, 0, 2068, 1137))):
    q = s.crop(box); tiles += [(q.resize((round(q.width * H / q.height), H), 0), 'sprite'), (model('stopB1_turnaround.png', k, 1.770), 'old'), (model('B_turnaround.png', k, 1.811), 'new')]
o = Image.new('RGB', (sum(i.width + 12 for i, _ in tiles), H + 130), (90, 95, 105)); x = 0; d = ImageDraw.Draw(o)
for im, n in tiles: o.paste(im, (x, o.height - im.height - 4)); d.text((x + 10, 8), n, fill=(255, 255, 255), font_size=36); x += im.width + 12
o.save(R / 'B_compare.png'); print(R / 'B_compare.png', o.size)
