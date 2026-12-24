"""belly_sheets.py: review/D_*.png from the shots of belly_game.sh: D_close (sprite, new, installed), D_lods, D_tiers, D_distance."""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; R = P / 'review/ingame'; H = 640
def lab(im, t): d = ImageDraw.Draw(im); d.rectangle((0, 0, 9 + 7 * len(t), 18), fill=(0, 0, 0)); d.text((4, 3), t, fill=(255, 255, 255)); return im
def shot(r, i, box=(640, 470, 1000, 770)): f = sorted((R / r).glob('*.png'))[i]; im = Image.open(f).convert('RGB').crop(box); return im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
def rows(rs, name): w = max(sum(i.width for i in r) for r in rs); s = Image.new('RGB', (w, H * len(rs))); [[s.paste(im, (sum(q.width for q in r[:k]), H * j)) for k, im in enumerate(r)] for j, r in enumerate(rs)]; s.save(P / f'review/{name}.png'); print(name, s.size)
nat = Image.open(P / 'review/inputs/zoom_trunk.png').convert('RGB'); nat = nat.resize((int(nat.width * H / nat.height), H), Image.LANCZOS)
view = ('front', 'three-quarter, turned 45', 'three-quarter, turned -45')
rows([[lab(nat, 'sprite')], [lab(shot('belly_c', i), 'new, ' + view[i]) for i in range(3)], [lab(shot('bellyold_c', i), 'installed, ' + view[i]) for i in range(3)]], 'D_close')
rows([[lab(shot(f'belly_{l}', i), f'new LOD{l}, ' + view[i]) for i in range(3)] for l in (1, 2, 3)] + [[lab(shot(f'bellyold_{l}', i), f'installed LOD{l}, ' + view[i]) for i in range(3)] for l in (2, 3)], 'D_lods')
rows([[lab(shot('belly_cf', i, (520, 330, 1080, 900)), 'new, tier ' + 'abc'[i]) for i in range(3)]], 'D_tiers')
rows([[lab(shot(r, k, (0, 200, 1600, 900) if k < 2 else (450, 330, 1150, 640)), t + ('close', 'near', 'mid, cut out')[k]) for k in range(3)] for r, t in (('belly_f', 'new front, '), ('belly_r', 'new turned 45, '), ('belly_l', 'new turned -45, '), ('bellyold_f', 'installed front, '))], 'D_distance')
