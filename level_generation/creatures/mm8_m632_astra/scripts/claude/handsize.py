"""Size of the hands against the sprite: the part of the hand one sees outside the bracer, width x height in mm and the root of its area, native views 0, 1, 2 beside the same views of the model.
handsize.py [picture]. Boxes in native pixels (x0 y0 x1 y1), one pixel is 8.44 mm; rim, bracer, wood and background inside a box do not count."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import view
from native import sprite
from PIL import Image
PX = 1400.6 / 166
BOX = {('L', 'sa0'): (125, 93, 147, 113), ('L', 'sa1'): (124, 92, 141, 113), ('L', 'sa2'): (61, 92, 75, 113), ('L', 'aa0'): (125, 82, 145, 103), ('L', 'aa1'): (90, 82, 108, 103), ('R', 'sa2'): (8, 101, 26, 120), ('R', 'aa2'): (47, 78, 65, 99)}
def native(k):
    s = np.asarray(sprite(k[1], 0)).astype(int); x0, y0, x1, y1 = BOX[k]; q = s[y0:y1, x0:x1]; r, g, b, al = np.moveaxis(q, 2, 0); lum = q[..., :3].max(2)
    rim = (np.abs(r - g) < 26) & (np.abs(g - b) < 34) & (lum > 70); wood = (g > .72 * r) & (r > 80) & ~rim; green = g > r + 8; violet = (b > r + 8) & (lum > 24); m = (al > 0) & ~rim & ~green & ~wood & ~violet
    from scipy import ndimage
    l, n = ndimage.label(m); m = l == 1 + np.argmax(ndimage.sum(m, l, range(1, n + 1))) if n else m; return m, q
def ext(m, px): y, x = np.nonzero(m); return np.array([np.ptp(x) + 1, np.ptp(y) + 1, np.sqrt(m.sum())]) * px
if __name__ == '__main__':
    nm = N[F[:, 0]]; ph = 'Standing'; v = skin_pose(pose('Standing', 0)); w = skin_pose(pose('Walking', 0)); tiles = []; ratio = {'L': [], 'R': []}
    for k in BOX:
        nat, q = native(k); az = (0, -45, -90)[int(k[1][2])]; x = v if k[1][0] == 's' else w; keep = ~np.isin(nm, 'Apron Scales Mantle Hauberk Belt BeltStud Beard Strand Tip LegL LegR'.split()); c = x[N == 'Palm' + k[0]].mean(0)
        y = np.c_[x[:, 0], -x[:, 1], x[:, 2]]; im, tri = view(y, F[keep][:, ::-1], az=az, at=(c[0], -c[1], c[2]), size=360, res=720, ss=1, buffers=True)[:2]; m = np.zeros_like(tri, bool); ok = tri >= 0; m[ok] = nm[keep][tri[ok]] == 'Palm' + k[0]
        a_, b_ = ext(nat, PX), ext(m, .5); ratio[k[0]].append(b_[2] / a_[2]); print(k, 'native %d x %d, root of area %d' % tuple(a_), '| model %d x %d, %d' % tuple(b_), '| ratio %.2f %.2f %.2f' % tuple(b_ / a_)); n_ = Image.fromarray(np.where(nat[..., None], q[..., :3], 90).astype('u1')); n_ = n_.resize((round(n_.width * PX * 1.5), round(n_.height * PX * 1.5)), 0); t = Image.new('RGB', (400, 640), (60, 60, 60)); t.paste(n_, (20, 10)); g = np.where(m[..., None], [150, 80, 60], np.where(ok[..., None], [90, 110, 90], 60)).astype('u1'); g = Image.fromarray(g).resize((540, 540)).crop((70, 110, 470, 430)); t.paste(g, (0, 315)); tiles.append(t)
    print({k: 'mean of the root areas %.3f' % np.mean(x) for k, x in ratio.items()})
    if len(sys.argv) > 1: o = Image.new('RGB', (400 * len(tiles), 640)); [o.paste(t, (400 * i, 0)) for i, t in enumerate(tiles)]; o.save(sys.argv[1])
