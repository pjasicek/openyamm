"""The six corrections of STOP C1, before and now, from review/claude/fixes/F75..F80 -> review/claude/stopC2/six_corrections.png."""
from PIL import Image, ImageDraw; from pathlib import Path; from boards import font
F = Path(__file__).resolve().parents[1] / 'review/claude'; T = {75: '1  skirt over the front knee: Attack 14, 21, Hit 9, Jog 8', 76: '2  left inner elbow: Attack 19, 23 from inside and in front', 77: '3a  corpse, right side', 78: '3b  corpse, collar', 79: '4  boots in the skirt: Death 18, corpse, Jog 15', 80: '5  cuffs: stand, grip, Hit 8'}; R = []
for n, t in T.items():
    a, b = (Image.open(F / f'fixes/F{n}_{k}.jpg').convert('RGB') for k in ('before', 'after')); r = Image.new('RGB', (1832 * 2 + 40, 486), (24, 24, 24)); r.paste(a, (0, 34)); r.paste(b, (1872, 34)); d = ImageDraw.Draw(r); d.text((8, 6), t + '     BEFORE (STOP C1)', fill='white', font=font(20)); d.text((1880, 6), 'NOW', fill='white', font=font(20)); R.append(r)
o = Image.new('RGB', (R[0].width, 486 * len(R))); [o.paste(r, (0, 486 * i)) for i, r in enumerate(R)]; o.save(F / 'stopC2/six_corrections.png'); print(o.size)
