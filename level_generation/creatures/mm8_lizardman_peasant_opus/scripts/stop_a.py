"""Lays the STOP A pictures out: masters over clay (detailed, game mesh); heads; hands."""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; T, R = P / 'work/stop_a', P / 'review'; I = lambda p: Image.open(p).convert('RGB')
hi, lo = I(T / 'high.png'), I(T / 'low.png'); h = hi.height; n = 4; w = hi.width // n; row = Image.new('RGB', (hi.width, h), (90, 90, 90))
for i, f in enumerate(('01_front', '03_left', '02_back', '00_three_quarter')): m = I(P / f'references_hd/{f}_clean.png'); m.thumbnail((w, h)); row.paste(m, (i * w + (w - m.width) // 2, (h - m.height) // 2))
o = Image.new('RGB', (hi.width, 3 * h)); [o.paste(x, (0, k * h)) for k, x in enumerate((row, hi, lo))]; o.save(R / 'a1_turnaround.png')
for name, fs in (('a2_head', ('high_head', 'low_head')), ('a3_hands', ('hand_L', 'hand_R'))): q = [I(T / f'{f}.png') for f in fs]; o = Image.new('RGB', (q[0].width, sum(x.height for x in q))); y = 0; [(o.paste(x, (0, sum(z.height for z in q[:k])))) for k, x in enumerate(q)]; o.save(R / f'{name}.png')
print('wrote a1 a2 a3')
