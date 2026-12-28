"""Films for the review: claude_film.py <export folder> <clip> <out prefix> [step] [views...]: every frame from several cameras with the path of the blade tip as a line (yellow before the hit, red dot at the hit)."""
import sys, os
from geo import *
import stage
from stage import *
from PIL import ImageDraw
CAM = {  # az, el, at, size, persp
 'front': (0, 0, (0, -.2, 1.0), 2.5, 0), 'eye': (0, 0, (0, -.25, 1.25), 2.0, 1.75), 'left': (90, 0, (0, -.35, 1.0), 2.5, 0),
 'right': (-90, 0, (0, -.35, 1.0), 2.5, 0), 'top': (0, 89, (0, -.45, 1.0), 2.5, 0), 'tq': (-35, 8, (0, -.2, 1.), 2.5, 0), 'back': (180, 0, (0, 0, 1.), 2.5, 0), 'wide': (-35, 12, (0, 0, .75), 3.4, 0), 'wider': (90, 6, (0, 0, .75), 3.4, 0)}
def project(p, az, el, at, size, res, wh, persp):
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r)
    q = np.asarray(p, float) - np.asarray(at, float); z = -(q @ d); s = res / size * (persp / np.maximum(persp + z, 1e-3) if persp else 1); W = int(res * wh); return np.stack([W / 2 + (q @ r) * s, res / 2 - (q @ u) * s], -1)
def shot(s, i, cam, res=330, wh=.95, trail=None, hit=None, ss_=1, victim=None):
    az, el, at, size, persp = CAM[cam]; body = s.pose(i); V, F, c = s.scene(i, body); im = photo(view(V, F, c, az, el, at, size, res, persp=persp, wh=wh, ss=ss_)); dr = ImageDraw.Draw(im)
    if trail is not None:
        q = project(trail, az, el, at, size, res, wh, persp); n = 1 + int(round(s.t[i] / s.t[-1] * (len(trail) - 1)))
        dr.line([tuple(x) for x in q], fill=(95, 100, 110), width=1); dr.line([tuple(x) for x in q[:n]], fill=(255, 215, 60), width=2)
        if hit is not None: x, y = q[hit]; dr.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(255, 60, 50), width=2)
    return im
def tips(s, clip, n=8):
    """blade tip in metres, n samples per key"""
    ts = np.linspace(0, s.t[-1], (len(s.t) - 1) * n + 1); return ts, np.array([C @ sample(s, t)('BladeTip')[:3, 3] for t in ts])
if __name__ == '__main__':
    D, clip, out = sys.argv[1:4]; step = int(sys.argv[4]) if len(sys.argv) > 4 else 1; views = sys.argv[5:] or ['front', 'eye', 'left', 'right', 'top']
    D = P / D; s = Stage(D / 'mm6_natf.glb', {'LeafShield': D / 'mm6_natf_shield_astra.glb', 'ForearmBlade': D / 'mm6_natf_blade_astra.glb'}); s.load(clip); ts = tr = hit = None
    if clip in ('Attack',): ts, tr = tips(s, clip); hit = int(round(.543 / s.t[-1] * (len(tr) - 1)))
    ids = list(range(0, len(s.t), step)); 
    for v in views: board([shot(s, i, v, trail=tr, hit=hit) for i in ids], 8, f'{out}_{v}.png', [f'{i}  {s.t[i]:.3f} s' for i in ids]); print(f'{out}_{v}.png')
