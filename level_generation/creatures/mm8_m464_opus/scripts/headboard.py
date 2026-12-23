"""headboard.py <run> <old run> <out.png>: the one picture for the lead, all from the game with the HUD off: heads front and three-quarter, normal play distance, LOD2 and LOD3 forced and enlarged; new model beside the installed one."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1] / 'review/ingame'; run, old, out = sys.argv[1:4]; S = 480; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26); W = 6 * S
def shot(r, n): f = [x for x in sorted((P / r).glob('*.png')) if x.stem[3:] == n]; assert f, (r, n); return Image.open(f[0]).convert('RGB')
def cut(im, b, w, h): return im.crop([int(b[0] * im.width), int(b[1] * im.height), int(b[2] * im.width), int(b[3] * im.height)]).resize((w, h), Image.LANCZOS)
HEAD = (.40, .29, .58, .61); H34 = (.40, .29, .58, .61); rows = []
def strip(cells, label):
    h = max(c.height for c in cells); im = Image.new('RGB', (W, h + 34), (24, 24, 24)); x = 0
    for c in cells: im.paste(c, (x, 34)); x += c.width
    d = ImageDraw.Draw(im)
    for x, t in label: d.text((x + 6, 2), t, font=F, fill=(255, 255, 255))
    rows.append(im)
strip([cut(shot(r, f'head_{k}'), HEAD, S, S) for r in (f'{run}_near', old) for k in 'abc'], [(0, 'NEW  A, B, C: front, eye level'), (3 * S, 'INSTALLED  A, B, C')])
strip([cut(shot(r, f'head34_{k}'), H34, S, S) for r in (f'{run}_near', old) for k in 'abc'], [(0, 'NEW  three-quarter'), (3 * S, 'INSTALLED')])
strip([cut(shot(r, 'play'), (.28, .36, .70, .80), 3 * S, int(3 * S * .44 * 9 / .42 / 16)) for r in (f'{run}_near', old)], [(0, 'NEW  normal play distance (C, B, A)'), (3 * S, 'INSTALLED')])
strip([cut(shot(f'{run}_near{l}', f'head_{k}'), HEAD, S, S) for l in (2, 3) for k in 'abc'], [(0, 'NEW  LOD2 forced, enlarged'), (3 * S, 'NEW  LOD3 forced, enlarged')])
strip([cut(shot(f'{run}_near{l}', f'head34_{k}'), H34, S, S) for l in (2, 3) for k in 'abc'], [(0, 'NEW  LOD2, three-quarter'), (3 * S, 'NEW  LOD3, three-quarter')])
strip([cut(shot(f'{run}_near{l}', 'all'), (.10, .12, .90, 1.), 3 * S, int(3 * S * .88 * 9 / .80 / 16)) for l in (2, 3)], [(0, 'NEW  LOD2 forced, whole figures'), (3 * S, 'NEW  LOD3 forced, whole figures')])
o = Image.new('RGB', (W, sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(out); print(out, o.size)
