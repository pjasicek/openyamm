"""installed_sheets.py: old model above, installed model below -> review/installed/*.png"""
import os
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review/ingame'; O = P / 'review/installed'; O.mkdir(parents=True, exist_ok=True)
def g(a, f, c=None, s=None): i = Image.open(R / a / f).convert('RGB'); i = i.crop(c) if c else i; return i.resize(s, 3) if s else i
def sheet(im, cols, name): w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(O / f'{name}.png'); print(O / f'{name}.png', s.size)
ls = lambda a, k: sorted(x for x in os.listdir(R / a) if x.startswith(k) and x.endswith('.png'))
sheet([g(a, '01-close.png', (0, 200, 1600, 900)) for a in ('in_old', 'in_new')], 1, 'old_new_close'); sheet([g(a, '02-near.png') for a in ('in_old', 'in_new')], 1, 'old_new_near')
sheet([g(a, f'0{k + 4}-face_{k + 1}.png', (450, 150, 1150, 850)) for a in ('in_old', 'in_new') for k in range(3)], 3, 'old_new_faces'); sheet([g(a, x, None, (800, 450)) for a in ('in_oldcorpse', 'in_corpse') for x in ('01-front.png', '02-behind.png')], 2, 'old_new_dead')
sheet([g(a, x, (300, 150, 1300, 900), (600, 450)) for a in ('in_oldfight', 'in_fight') for x in ls(a, 'death')[:2] + ls(a, 'approach')[4:12:4] + ls(a, 'fight')[:24:6]], 4, 'old_new_fight')
