"""far_dark.py [tiers=0,1,2] [maps=<maps dir of LOD0>] [far=<folder like work/reduce>]: how bright the holes are on both sides of each switch, at the size of the switch: the places where LOD0 shows a lining or the dark of the skull (at least half of the pixel), mean brightness (sRGB, brightest channel) of the level above and of the level.
Aim: within 15 %. Also the share of the figure below 16 and 32 per level."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import far_view as V; from far_view import *; import raster
o = dict(a.split('=', 1) for a in sys.argv[1:]); PX = {1: 550, 2: 220, 3: 88}; V.M = Path(o.get('maps', P / 'work/maps')); V.O = Path(o.get('far', P / 'work/reduce')); POSES = [('Standing', 0, 0, 0), ('Standing', 0, 35, -5), ('Standing', 40, 200, 5), ('Jog', 5, 90, 0), ('Attack', 13, 30, 5), ('Attack', 19, 60, 5), ('Hit', 11, 330, 5), ('Death', 14, 0, 10), ('Death', 20, 30, 10), ('Death', 22, 30, 20), ('Death', 24, 0, 20), ('Dead', 0, 40, 25), ('Dead', 0, 0, 20)]
G_ = {'hood and mouth wall': ('Throat', 'CoifIn'), 'skirt': ('SkirtIn', 'Leg.shin'), 'sleeve and cuff': ('SleeveIn', 'CuffIn', 'Plug.cuff'), 'armhole and plate': ('WingIn', 'Niche', 'Strap', 'Under.', 'Tier.shelf', 'Core', 'NeckPad', 'BeltIn', 'Fill.wing')}
def masks():
    """per group LOD0's meshes with a white texture where the group is, black elsewhere"""
    r = {}
    for g in [*G_, 'sockets, nose, jaw']:
        ms = []
        for x in level(0, 0):
            if x['w'] is None: continue
            lab = np.array([str(a) for a in x['lab']]); on = np.zeros(len(lab), bool)
            if g in G_: on = np.any([np.char.startswith(lab, s) for s in G_[g]], 0); parts = ((on, None),)
            else: on = np.char.startswith(lab, 'Skull') | np.char.startswith(lab, 'Jaw'); parts = ((on, 'dark'),)
            for s, t in ((on, parts[0][1]), (~on, 'black')):
                if s.any(): ms.append(dict(x, f=x['f'][s], n=x['n'][s], uv=x['uv'][s], tex=(DARK if t == 'dark' else BLACK if t == 'black' else WHITE)))
        r[g] = ms
    return r
WHITE, BLACK = ([np.ones((1, 1, 3), 'f4')], None), ([np.zeros((1, 1, 3), 'f4')], None); h = np.asarray(Image.open(P / 'work/before_dark/maps/m270_head_basecolor.png').convert('RGB'), 'f4').max(2); DARK = (mips(np.repeat((h < 48)[..., None], 3, 2).astype('f4')), None)
K = masks(); tot = {}
for t in [int(x) for x in o.get('tiers', '0,1,2').split(',')]:
    for l in (1, 2, 3):
        V._T.clear(); acc = {g: [0, 0, 0.] for g in K}; share = np.zeros((2, 2)); np_ = 0; worst = []
        up, dn = level(l - 1, t), level(l, t)
        for k, f, az, el in POSES:
            R, p = at(k, float(f)); c = centre(p, k == 'Dead'); n = int(round(2.05 * PX[l] / 1.9)); I = []
            for j, m in enumerate((up, dn)):
                z = []; a = enc(np.clip(picture(m, [pose(x, R, p) for x in m], az, el, c, 2.05, n, 4, z=z)[0], 0, 1)).max(2) * 255; I.append(a); fig = z[0].reshape(n, 4, n, 4).max((1, 3)) < 1e8; share[j] += [np.sum(a[fig] < 16), np.sum(a[fig] < 32)]; np_ += fig.sum() / 2
            for g, m in K.items():
                w = picture(m, [pose(x, R, p) for x in m], az, el, c, 2.05, n, 4, bg=(0, 0, 0))[0].max(2); wl = [dict(x, tex=WHITE) for x in m]; full = np.maximum(picture(wl, [pose(x, R, p) for x in wl], az, el, c, 2.05, n, 4, bg=(0, 0, 0))[0].max(2), 1e-4); s = w / full > .5; s &= full > .01
                if s.sum() >= (12, 6, 3)[l - 1]: q = I[0][s].mean(), I[1][s].mean(); acc[g][0] += q[0] * s.sum(); acc[g][1] += q[1] * s.sum(); acc[g][2] += s.sum(); worst.append((abs(q[1] / q[0] - 1), g, f'{k} f{f} from {az}', int(s.sum()), round(q[0]), round(q[1])))
        print(f'tier {"ABC"[t]} LOD{l - 1} -> LOD{l} ({PX[l]} px): ' + '; '.join(f'{g} {a / n_:.0f} -> {b / n_:.0f} ({(b / a - 1) * 100:+.0f} %)' for g, (a, b, n_) in acc.items() if n_), '| figure below 16 / 32:', ' -> '.join(f'{x[0] / np_ * 100:.1f} / {x[1] / np_ * 100:.1f} %' for x in share)); print('     largest:', '; '.join(f'{g} {w} {n_} px {a} -> {b}' for _, g, w, n_, a, b in sorted(worst, reverse=True)[:5]), flush=True)
