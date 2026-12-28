"""deathfilm.py: film and strip of Death (and the corpse) for STOP A2, drawn from the exported GLB."""
from importlib import util; from pathlib import Path
src = Path(__file__).with_name('films_claude.py').read_text().split('V6 =')[0]; exec(compile(src, str(Path(__file__).with_name('films_claude.py')), 'exec'))
D_ = matrices('Death'); n = len(D_); A_ = [(-90, 'his right side'), (0, 'front'), (-35, 'three-quarter'), (145, 'from behind')]; F = []
for i, m in enumerate(D_):
    w = scene(m); o = Image.new('RGB', (1680, 840 // 2))
    for k, (z, t) in enumerate(A_): im = pic(draw(w, z, res=420, at=(0, -.45, .75), size=2.3)); ImageDraw.Draw(im).text((6, 5), f'{t}  {i}', font=font(17), fill='wheat'); o.paste(im, (k * 420, 0))
    F.append(o)
movie(F, OUT / 'death_four_views.mp4', (list(range(n)) + [n - 1] * 12) * 2 + [i for i in range(40) for _ in range(4)])
sheet([[F[i].crop((0, 0, 420, 420)) for i in r] for r in ((0, 4, 8, 11, 14), (17, 20, 23, 26, 29), (31, 33, 35, 40, 60))], OUT / 'death_strip.jpg')
