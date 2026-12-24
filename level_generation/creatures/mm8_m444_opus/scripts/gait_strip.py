"""gait_strip.py <run> <out.png> <first> <count> <cols> [x0,y0,x1,y1]: consecutive pictures of an `ingame.py --gait` run as one sheet, with the time of each from its file date."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; run, out, a, n, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); box = tuple(int(x) for x in sys.argv[6].split(',')) if len(sys.argv) > 6 else None
F = sorted((P / 'review/ingame' / run).glob('*.png'), key=lambda f: int(f.stem.split('_')[-1]))[a:a + n]; t0 = F[0].stat().st_mtime; im = []; ft = ImageFont.load_default(22)
for f in F: x = Image.open(f).convert('RGB'); x = x.crop(box) if box else x; ImageDraw.Draw(x).text((8, 6), f'{f.stem.split('_')[-1]}  {f.stat().st_mtime - t0:.2f} s', fill='white', font=ft); im.append(x)
w, h = im[0].size; o = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [o.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; o.save(out); print('WROTE', out, o.size)
