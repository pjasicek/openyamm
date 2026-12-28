"""Native sprites enlarged (raw pixels, no smoothing): other walk views, tiers, and pixel grids for picking landmarks. -> review/stop0/."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm6_ske/native'; V = P.parent / 'mm6_ske/native_variants'; O = P / 'review/stop0'; G = (96, 100, 106)
def cell(f, k, box=None, gamma=1.):
    i = Image.open(f).convert('RGBA'); i = i.crop(box or i.getbbox()); a = np.asarray(i, float); a[..., :3] = 255 * (a[..., :3] / 255) ** (1 / gamma); i = Image.fromarray(a.astype('u1')).resize((int(i.width * k), int(i.height * k)), Image.NEAREST); o = Image.new('RGB', i.size, G); o.paste(i, (0, 0), i); return o
def row(cs, h=None, pad=6):
    H = max(c.height for c in cs); o = Image.new('RGB', (sum(c.width + pad for c in cs), H), (30, 30, 30)); x = 0
    for c in cs: o.paste(c, (x, H - c.height)); x += c.width + pad
    return o
def stack(rs, f): o = Image.new('RGB', (max(r.width for r in rs), sum(r.height + 6 for r in rs)), (30, 30, 30)); y = 0; [o.paste(r, (0, sum(q.height + 6 for q in rs[:i]))) for i, r in enumerate(rs)]; o.save(O / f); print(O / f, o.size)
stack([row([cell(N / f'skewa{c}{v}.png', 2) for c in 'abcdef']) for v in (1, 3, 4)], 'native_walk_other_views.png')
stack([row([cell(V / f'{n}_{t}.png', 3) for t in (816, 817, 818) for n in ('skesta0', 'skesta2')])], 'native_tiers.png')
stack([row([cell(V / f'skesta{v}_{t}.png', 9, b) for v, b in ((0, (120, 42, 180, 102)), (1, (128, 34, 190, 94)), (2, (130, 34, 190, 94)))]) for t in (816, 817, 818)], 'native_heads_tiers.png')
def grid(n, k, box, f):
    c = cell(N / f'{n}.png', k, box); d = ImageDraw.Draw(c)
    for x in range(box[0], box[2], 10): d.line([((x - box[0]) * k, 0), ((x - box[0]) * k, c.height)], (70, 160, 220) if x % 50 else (240, 200, 60)); d.text(((x - box[0]) * k + 2, 1), str(x), (255, 255, 0))
    for y in range(box[1], box[3], 10): d.line([(0, (y - box[1]) * k), (c.width, (y - box[1]) * k)], (70, 160, 220) if y % 50 else (240, 200, 60)); d.text((1, (y - box[1]) * k + 1), str(y), (255, 255, 0))
    c.save(P / 'work/tmp' / f); print(P / 'work/tmp' / f, c.size)
for n, b in (('skesta0', (40, 40, 220, 180)), ('skesta2', (100, 35, 230, 180))): grid(n, 11, b, f'grid_{n}_up.png')
for n, b in (('skesta0', (90, 160, 215, 320)), ('skesta2', (100, 160, 230, 320))): grid(n, 11, b, f'grid_{n}_low.png')
grid('skesta4', 8, (90, 40, 256, 200), 'grid_skesta4_up.png')
def bb(n): b = Image.open(N / f'{n}.png').convert('RGBA').getbbox(); return (b[0] // 10 * 10, b[1] // 10 * 10, min(b[2] + 4, 305), min(b[3] + 2, 320))
for n in ('skewaa2', 'skewad2', 'skeatb0', 'skeatc0', 'skeate0'): grid(n, 6, bb(n), f'grid_{n}.png')
