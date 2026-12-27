"""robe_strike.py: review/B_robe.png (sprite | old | new, render and game at LOD1) and review/B_strike_shoulder.png (textured, straight from the victim, frames 15 to 19; old above, new below). Needs work/tmp/p10/keep (old state) and the pictures of tv.sh in work/tmp/p10/shots."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp/p10'; H = 800
def lab(tiles, f):
    o = Image.new('RGB', (sum(i.width + 10 for i, _ in tiles), H + 50), (90, 95, 105)); x = 0; d = ImageDraw.Draw(o)
    for im, n in tiles: o.paste(im, (x, 50)); d.text((x + 8, 10), n, fill='white', font_size=26); x += im.width + 10
    o.save(f); print(f, o.size)
fit = lambda im, how=3: im.convert('RGB').resize((round(im.width * H / im.height), H), how)
s = Image.open(P / 'review/lead_native/robe_and_strike.png').convert('RGB').crop((0, 0, 412, 680)); o = Image.open(T / 'shots/old_robe.png'); n = Image.open(T / 'shots/new_robe.png')
g = lambda f: Image.open(f).convert('RGB').crop((985, 530, 1125, 715))
lab([(fit(s, 0), 'sprite'), (fit(o), 'old, render'), (fit(n), 'new, render'), (fit(g(P / 'review/ingame/c2_switch/02-switch_1.png'), 0), 'old, game LOD1'), (fit(g(P / 'review/ingame/w2_switch/02-switch_1.png'), 0), 'new, game LOD1')], P / 'review/B_robe.png')
a, b = (Image.open(T / f'shots/{k}_strike.png').convert('RGB') for k in ('old', 'new')); q = Image.new('RGB', (a.width, a.height * 2)); q.paste(a, (0, 0)); q.paste(b, (0, a.height)); d = ImageDraw.Draw(q); [d.text((12, 10 + a.height * i), k, fill='white', font_size=34) for i, k in enumerate(('old, frames 15, 16, 17 (hit), 18, 19', 'new'))]; q.save(P / 'review/B_strike_shoulder.png'); print(q.size)
