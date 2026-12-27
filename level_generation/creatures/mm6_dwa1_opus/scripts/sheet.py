"""STOP pictures put together: turnaround beside the master, head, silhouettes at 96 and 200 px beside the native frame. python3 sheet.py (after c_sheet.sh's renders)."""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review'; T = P / 'work/tmp'
def row(ims, h): ims = [i.convert('RGB').resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; o = Image.new('RGB', (sum(i.width for i in ims), h)); x = 0; [(o.paste(i, (sum(j.width for j in ims[:k]), 0))) for k, i in enumerate(ims)]; return o
row([Image.open(P / 'references_hd/00_three_quarter.png')] + [Image.open(T / f'turn_{v}.png') for v in ('tqr', 'front', 'left', 'back', 'tq')], 900).save(R / 'a_turn.png')
sil = []
for v in ('tq', 'front', 'left'):
    i = Image.open(T / f'turn_{v}.png').convert('L'); bg = i.getpixel((3, 3))
    for h in (200, 96): s = Image.open(T / f'turn_{v}.png').convert('RGB').resize((round(i.width * h / i.height), h), Image.LANCZOS); m = s.point(lambda x: x); px = m.load(); b = px[2, 2]; [px.__setitem__((x, y), (0, 0, 0) if max(abs(px[x, y][c] - b[c]) for c in range(3)) > 9 else (225, 225, 225)) for x in range(m.width) for y in range(m.height)]; c = Image.new('RGB', (m.width, 200), (225, 225, 225)); c.paste(m, (0, 200 - h)); sil += [c]
o = Image.new('RGB', (sum(i.width for i in sil), 200)); x = 0
for i in sil: o.paste(i, (x, 0)); x += i.width
o.resize((o.width * 2, 400), Image.NEAREST).save(R / 'a_silhouette.png')
