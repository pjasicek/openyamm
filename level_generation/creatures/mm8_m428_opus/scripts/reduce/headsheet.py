"""headsheet.py <char> <out.png> <x0,y0,x1,y1 of the crop in a big picture, from its middle> <label=tag:level> ...: heads from film/head_<tag> (big) and film/heads_<tag> (at the shown size, ringed by nothing), front, side, back."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
char, out, box, *cols = sys.argv[1:]; D = Path(CH[char]['dir']) / 'work/reduce/film'; b = [int(x) for x in box.split(',')]; w, h = b[2] - b[0], b[3] - b[1]; V = (('sf', 'front'), ('ss', 'side'), ('sb', 'back')); small = [-34, -50, 34, 34]; z = 3; sw, sh = small[2] - small[0], small[3] - small[1]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
o = Image.new('RGB', (len(cols) * (w + 6), 3 * (h + 26) + 2 * (sh * z + 30)), (20, 20, 22)); d = ImageDraw.Draw(o)
def cut(t, v, px, l, q): i = Image.open(D / t / f'{v}_{px}_L{l}.png'); m = (i.width // 2, i.height // 2); return i.crop((m[0] + q[0], m[1] + q[1], m[0] + q[2], m[1] + q[3]))
for i, c in enumerate(cols):
    lab, t = c.split('='); t, l = t.split(':'); x = i * (w + 6)
    for r, (v, n) in enumerate(V): y = r * (h + 26); d.text((x + 4, y + 2), f'{lab}, {n}', fill='white', font=F); o.paste(cut('head_' + t, v, 1440, l, b), (x, y + 26))
    y = 3 * (h + 26); d.text((x + 4, y + 2), 'at 550 px (1x and 3x)', fill='white', font=F); xx = x
    for v, _ in V: k = cut('heads_' + t, v, 550, l, small); o.paste(k, (xx, y + 28)); xx += sw + 4
    xx = x
    for v, _ in V[:2]: k = cut('heads_' + t, v, 550, l, small); o.paste(k.resize((sw * z, sh * z), 1), (xx, y + 34 + sh)); xx += sw * z + 4
o.save(out); print(o.size)
