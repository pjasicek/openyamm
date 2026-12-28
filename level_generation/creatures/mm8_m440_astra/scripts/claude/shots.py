"""Clay shots of a skinned npz in any clip. shots.py <npz> <out.png> role:frac:az[:el] ... (frac of the clip 0..1) width=<mm> on=<bone> size=<w>x<h>"""
import sys
from posed import *
d = dict(np.load(sys.argv[1])); opt = dict(a.split('=') for a in sys.argv[3:] if '=' in a); jobs = [a.split(':') for a in sys.argv[3:] if '=' not in a]
w, h = (int(q) for q in opt.get('size', '420x460').split('x')); W = float(opt.get('width', 1900)); f = d['f']; f = np.vstack([f[:, :3], f[:, [2, 3, 0]]]) if f.shape[1] == 4 else f; ims = []
frgb = None
if 'mat' in d and float(opt.get('col', .45)) >= 0:
    from tint import colours; mx = float(opt.get('col', .45)); frgb = colours(d['mat'], mx)
for job in jobs:
    role, u, az = job[0], job[1], float(job[2]); el = float(job[3]) if len(job) > 3 else 0; p, r = clip(role); i = int(u[1:]) if u[0] == 'f' else int(round(float(u) * (len(p) - 1))); v = pose(d, role, i); cv, cf = club(role, i); nr = None
    if 'n' in d: nr = fit.turned(d['n'], d['j'], d['w'], r[i]); nr = np.vstack([nr, normals(cv, cf)[0]]) if opt.get('club', '1') == '1' else nr
    c = p[i][J.index(opt['on'])] * 1000 if 'on' in opt else A([0, 750, 100.]); c = c + A([float(x) for x in opt.get('off', '0,0,0').split(',')]); cb = opt.get('club', '1') == '1'
    im = draw(np.vstack([v, cv]) if cb else v, np.vstack([f, cf + len(v)]) if cb else f, az, c, W, (w, h), elev=el, frgb=None if frgb is None else np.vstack([frgb, np.tile([.5, .46, .42], (len(cf), 1))]) if cb else frgb, persp=float(opt.get('persp', 0)), nrm=nr); ImageDraw.Draw(im).text((6, 4), ' '.join(job), fill=(255, 240, 160)); ims.append(im)
n = int(opt.get('cols', 6)); s = Image.new('RGB', (w * min(n, len(ims)), h * ((len(ims) + n - 1) // n)))
for i, im in enumerate(ims): s.paste(im, (w * (i % n), h * (i // n)))
s.save(sys.argv[2])
