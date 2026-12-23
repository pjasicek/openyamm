"""game_sheet.py <run>: STOP B sheets from the game in review/stop_b/: compare.png (installed, new, mm7_m406 at the same place), near.png (new, full frame), look.png (heads close up), fight.png (installed above, new below)."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1] / 'review'; I = P / 'ingame'; O = P / 'stop_b'; n = sys.argv[1]; im = lambda r, f: Image.open(I / r / f).convert('RGB')
def stack(rows, out, cols=1):
    w, h = rows[0][1].size; s = Image.new('RGB', (w * cols, h * ((len(rows) + cols - 1) // cols))); d = ImageDraw.Draw(s)
    for k, (t, a) in enumerate(rows): s.paste(a, (k % cols * w, k // cols * h)); d.text((k % cols * w + 9, k // cols * h + 7), t, 'white', font_size=22)
    s.save(O / out); print(O / out, s.size)
stack([(t, im(r, '01-close.png').crop((150, 330, 1450, 900))) for t, r in (('installed', 'inst'), ('new', n), ('mm7_m406', 'm406'))], 'compare.png')
im(n, '02-near.png').save(O / 'near.png')
L = sorted(p.name for p in (I / f'{n}_look').glob('*.png')); stack([(f'{t} {x[:-4]}', im(r, x).crop((330, 430, 1290, 900))) for x in L[::3] for t, r in (('installed', 'inst_look'), ('new', f'{n}_look')) if (I / r / x).exists()], 'look.png', 2)
F = ['approach_04', 'approach_08', 'fight_02', 'fight_08', 'fight_16', 'death_02', 'death_05', 'death_10']; stack([(f'{t} {x}', im(r, x + '.png').resize((800, 450), 1)) for t, r in (('installed', 'inst_fight'), ('new', f'{n}_fight')) for x in F], 'fight.png', 4)
