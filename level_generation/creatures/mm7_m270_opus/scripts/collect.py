"""Films and stills for the review: collect.py -> review/stopA (copies of the sheets, the auditions one under the other)."""
import shutil; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; A = P / 'review/stopA'; F = P / 'work/film'
for a, b in ((F / 'blow/front/Attack_0.png', '04_blow_every_frame_front.png'), (F / 'blow/quarter/Attack_35.png', '04_blow_every_frame_quarter.png'), (F / 'blow/side/Attack_270.png', '04_blow_every_frame_side.png'), (P / 'work/tmp/corner.png', '08_look_limits.png'), (P / 'work/tmp/shape1.png', '01_stand_large.png')): shutil.copyfile(a, A / b)
for c in ('Walking', 'Jog', 'Hit', 'Fidget'):
    for v, s in (('front', 0), ('quarter', 35), ('side', 270)): shutil.copyfile(F / f'own/{v}/{c}_{s}.png', A / f'06_{c}_{v}.png')
for v, s in (('front', 0), ('quarter', 35), ('side', 270)): shutil.copyfile(F / f'fall/{v}/Death_{s}.png', A / f'06_Death_{v}.png')
q = [(n, Image.open(F / f'aud/front/{n}_0.png').convert('RGB')) for n in ('A_sweep', 'B_raise', 'C_push', 'D_throw', 'Attack')]; w = max(i.width for _, i in q); o = Image.new('RGB', (w, sum(i.height + 26 for _, i in q))); d = ImageDraw.Draw(o); y = 0
for n, i in q: d.text((6, y + 6), n + (' (own gesture, chosen)' if n == 'Attack' else ''), fill=(255, 255, 0)); o.paste(i, (0, y + 26)); y += i.height + 26
o.save(A / '07_auditions_front.png'); print(*sorted(p.name for p in A.iterdir()), sep='\n')
