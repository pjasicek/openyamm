"""boards.py <folder>: the still pictures of STOP A2. Model in grey (game mesh, Standing 0), native bitmaps and restored x2 frames at the same height (crown to sole)."""
import sys, json
from pathlib import Path
OUT = Path(sys.argv[1]); W = Path(__file__).resolve().parents[2] / 'work/claude'; sys.argv = ['x', str(W / 'rig.npz'), str(W / 'bill.npz'), str(W / 'clips.npz'), 'x']
import overlay as O
from kit import *
from PIL import Image, ImageDraw, ImageFont
ft = ImageFont.load_default(26); G = np.full((len(O.f), 3), .56); OUT.mkdir(parents=True, exist_ok=True); N = P.parent / 'mm7_7m452'; MF = json.loads((N / 'manifest.json').read_text())
VIEWS = [('7m452sa0', 0, 'front'), ('7m452sa1', -45, 'right three-quarter'), ('7m452sa2', -90, 'his right side'), ('7m452sa3', -135, 'back three-quarter'), ('7m452sa4', 180, 'back')]
def native(n): x, m = O.sprite(n); return np.dstack([x[..., :3], m * 255]).astype('u1')
def restored(n):
    q = MF['frames'][n]; a = Image.open(N / MF['pages'][q['page']]['base']) if 'page' in q else Image.open(N / 'atlas/base_0.png'); k = next(v for kk, v in q.items() if kk == 'atlas_xywh'); im = np.array(a.crop((k[0], k[1], k[0] + k[2], k[1] + k[3])).convert('RGBA')); ys, xs = np.nonzero(im[..., 3] > 127); return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def scale(x):
    g = (x[..., 1].astype(int) > x[..., 0] + 8) & (x[..., 1].astype(int) > x[..., 2] + 25) & (x[..., 3] > 0); top = np.nonzero(g.sum(1) > 4 * len(x) / 210)[0][0]; return O.crown / (len(x) - top)
def cell(x, wide, high, ppm, foot, how, z0=0., k=None):
    """sprite on a cell whose floor is `foot` px above the lower edge, middle of the feet in the middle"""
    k = k or scale(x); s = Image.fromarray(x).resize((round(x.shape[1] * k * ppm), round(len(x) * k * ppm)), how); f = np.nonzero(x[int(len(x) * .97):, :, 3].any(0))[0]; o = Image.new('RGB', (wide, high), (90, 90, 90)); o.paste(s, (round(wide / 2 - (f.min() + f.max() + 1) / 2 * k * ppm), round(high - foot - s.size[1] + z0 * ppm)), s); return o
def grey(az, wide, high, ppm, foot, z0=0., colour=False, nobill=False):
    S = max(wide, high); size = S / ppm; fv = O.body.f[np.isin(O.body.tag, ['SoleL', 'SoleR'])].ravel(); rr = fast.view_axes(az, 0)[0]; fx = O.v[fv] @ rr; at = rr * (fx.min() + fx.max()) / 2; at = np.array([at[0], at[1], z0 + size / 2 - (foot + (S - high) / 2) / ppm]); n = len(O.body.f) if nobill else len(O.f); im = (fast.draw(O.V, O.f[:n], O.col[:n] if colour else G[:n], az, 0, list(at), size, S, 2) * 255).astype('u1'); a, b = (S - high) // 2, (S - wide) // 2; return Image.fromarray(im[a:a + high, b:b + wide])
def sheet(rows, name, labels=()):
    w = sum(c.size[0] for c in rows[0]); h = sum(r[0].size[1] for r in rows); o = Image.new('RGB', (w, h)); y = 0
    for i, r in enumerate(rows):
        x = 0
        for c in r: o.paste(c, (x, y)); x += c.size[0]
        if i < len(labels): ImageDraw.Draw(o).text((12, y + 10), labels[i], fill=(255, 235, 90), font=ft)
        y += r[0].size[1]
    o.save(OUT / name); print('PICTURE', OUT / name, o.size)
if __name__ == '__main__':
    ppm = 440; wide, high, foot = 700, 900, 40; ts = [f'{t}' for t in ('native bitmap', 'restored x2 frame', 'model, game mesh (LOD0) in grey', 'the same in plain colours')]
    sheet([[cell(native(n), wide, high, ppm, foot, Image.NEAREST) for n, a, l in VIEWS], [cell(restored(n), wide, high, ppm, foot, Image.LANCZOS, k=scale(native(n)) * len(native(n)) / len(restored(n))) for n, a, l in VIEWS], [grey(a, wide, high, ppm, foot) for n, a, l in VIEWS], [grey(a, wide, high, ppm, foot, colour=True) for n, a, l in VIEWS]], 'five_views.png', ts)
    # muscles: the upper body, twice as large, front and back
    ppm = 1000; wide, high = 900, 1050; z = .72; sheet([[cell(native('7m452sa0'), wide, high, ppm, 0, Image.NEAREST, z), grey(0, wide, high, ppm, 0, z)], [cell(native('7m452sa4'), wide, high, ppm, 0, Image.NEAREST, z), grey(180, wide, high, ppm, 0, z)]], 'muscles_front_back.png', ['front: native bitmap, model at the same size', 'back'])
