"""Gold test beside the installed model at the same places -> review/stopA/8_gold_test.png; sprite on the left for the colour."""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; H = 560; rows = []
def shot(d, t): i = Image.open(I / d / '01-close.png').convert('RGB'); i = i.crop((0, 90, i.width, i.height)); i = i.resize((round(i.width * H / i.height), H), 1); ImageDraw.Draw(i).text((6, 4), t, fill=(255, 255, 0)); return i
def spr(k): a = Image.open(P / f'review/lead_native/raw/m254sa{k}_a.png').convert('RGBA'); a = a.crop(a.getbbox()); s = (H - 20) / a.height; a = a.resize((round(a.width * s), H - 20), 0); i = Image.new('RGB', (a.width + 20, H), (104, 104, 104)); i.paste(a, (10, 10), a); return i
T = {'noon': 'noon', 'shade': 'against the evening sun', 'dark': 'dungeon'}
for k, v in T.items(): rows.append([spr({'noon': 0, 'shade': 1, 'dark': 2}[k]), shot('gold_' + k, f'new, {v}: left to right 22 %, 50 %, 38 % metal'), shot('old_' + k, f'installed model, {v}')])
rows.append([spr(4), shot('gold_back', 'new, noon, from behind')]); w = max(sum(i.width + 6 for i in r) for r in rows); b = Image.new('RGB', (w, len(rows) * (H + 6)), (50, 50, 50))
for y, r in enumerate(rows):
    x = 0
    for i in r: b.paste(i, (x, y * (H + 6))); x += i.width + 6
b.save(P / 'review/stopA/8_gold_test.png'); print(b.size)
