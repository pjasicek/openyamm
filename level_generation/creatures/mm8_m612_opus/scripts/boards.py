"""boards.py [clips|trace|heights ...]: strips of every clip, path of the hands and claws beside the installed model, joint heights -> review/stopB/clay"""
import sys
from strip import *
from oldglb import Glb
from PIL import ImageFont
def plot(series, title, box, res=560, hit=None, equal=True):
    """series: (Nx2, colour, mark frames) -> one white panel; box = x0, x1, y0, y1"""
    im = Image.new('RGB', (res, res), 'white'); d = ImageDraw.Draw(im); x0, x1, y0, y1 = box; m = 34; sx, sy = (res - 2 * m) / (x1 - x0), (res - 2 * m) / (y1 - y0); sx, sy = (min(sx, sy),) * 2 if equal else (sx, sy); q = lambda v: (m + (v[0] - x0) * sx, res - m - (v[1] - y0) * sy); st = .5 if equal else 2.
    for g in np.arange(np.ceil(y0 / st) * st, y1 + .01, st): d.line([q((x0, g)), q((x1, g))], fill=(222, 222, 222)); d.text((3, q((x0, g))[1] - 6), f'{g:.1f}', fill=(110, 110, 110))
    st = .5 if equal else 5
    for g in np.arange(np.ceil(x0 / st) * st, x1 + .01, st): d.line([q((g, y0)), q((g, y1))], fill=(222, 222, 222)); d.text((q((g, y0))[0] - 8, res - 28), f'{g:g}', fill=(110, 110, 110))
    if not equal and hit is not None: d.line([q((hit, y0)), q((hit, y1))], fill=(0, 0, 0))
    for v, col in series:
        w = [q(a) for a in v]; d.line(w, fill=col, width=2)
        if equal:
            for i, a in enumerate(w): d.ellipse([a[0] - 2.5, a[1] - 2.5, a[0] + 2.5, a[1] + 2.5], fill=col); d.text((a[0] + 4, a[1] - 5), str(i), fill=(60, 60, 60)) if i % 3 == 0 and i < 32 else None
            a = w[hit]; d.ellipse([a[0] - 9, a[1] - 9, a[0] + 9, a[1] + 9], outline=(0, 0, 0), width=3)
    d.text((m, 8), title, fill=(0, 0, 0)); return np.asarray(im) / 255.
r = Rig(); o = np.load(P / 'work/clips.npz'); S = P / 'review/stopB/clay'; do = sys.argv[1:] or ['clips', 'trace', 'heights']; OLD = '/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models/mm8_m612.glb'
CL = {'Standing': range(0, 60, 8), 'Walking': range(0, 24, 3), 'Walk2': range(0, 28, 4), 'Running': range(0, 22, 3), 'Hit': range(0, 24, 3), 'Death': [0, 3, 6, 9, 12, 15, 18, 39], 'Dead': [0], 'Fidget': range(0, 46, 6), 'Attack': range(0, 54, 7), 'Cast': range(0, 54, 7)}
if 'clips' in do:
    for c, fr in CL.items():
        R, p = o[c + '|R'], o[c + '|p']; far = c in ('Death', 'Dead'); at = (0, .45, .72) if far else (0, 0, .86)
        strip(r, R, p[:, 0], [k for k in fr if k < len(R)], S / f'4_{c}.png', [(0, 6), (-40, 6), (-90, 6)] + ([(150, 25)] if far else []), 8 if len(list(fr)) > 1 else 4, size=2.7 if far else 2.0, res=400, wh=1. if far else .9, at=at, label=c + ' ')
    R, p = o['Attack|R'], o['Attack|p']; strip(r, R, p[:, 0], range(12, 28), S / '4_Attack_blow_from_the_victims_eyes.png', [(0, 2)], 8, size=2.0, res=460, wh=.9, label='')
    strip(r, R, p[:, 0], range(12, 28), S / '4_Attack_blow_side_and_above.png', [(-90, 2), (0, 80)], 8, size=2.3, res=460, wh=.9, label=''); R, p = o['Cast|R'], o['Cast|p']; strip(r, R, p[:, 0], range(14, 30), S / '4_Cast_throw_from_the_victims_eyes.png', [(0, 2)], 8, size=2.0, res=460, wh=.9, label='')
if 'trace' in do:
    G = Glb(OLD)
    for c, hit in (('Attack', 22), ('Cast', 24)):
        R, p = o[c + '|R'], o[c + '|p']; X = r.skin(R, p); tip = {q: X[:, np.isin(r.part, [i for i, n in enumerate(r.PN) if n.startswith('Claw3') and n[-1] == q])] for q in 'LR'}; far = {q: x[:, np.linalg.norm(x[0] - p[0, r.ix[f'B_{q}_Hand']], axis=1).argmax()] for q, x in tip.items()}
        n = len(R); J = [G.verts(c, k / 30)[2] for k in range(54)]; ol = {q: np.array([j[f'B_{q}_Hand'] for j in J]) for q in 'LR'} if 'B_L_Hand' in J[0] else {}; k0 = 1.7041 / 1.7049
        sets = [('new: tip of the middle claw', far, hit), ('new: wrist', {q: p[:, r.ix[f'B_{q}_Hand']] for q in 'LR'}, hit)] + ([('installed: wrist', {q: v * k0 for q, v in ol.items()}, 31 if c == 'Attack' else 30)] if ol else [])
        C = []; col = {'R': (205, 25, 45), 'L': (40, 90, 215)}
        for lab, d, h in sets:
            for i, j, s1, s2, tt, bx in ((0, 2, 1, 1, 'seen by the victim', (-1.1, 1.1, 0, 2.2)), (1, 2, -1, 1, 'side, victim to the right', (-.9, 1.3, 0, 2.2)), (0, 1, 1, -1, 'above, victim at the bottom', (-1.1, 1.1, -1.3, .9))): C.append(plot([(np.stack([d[q][:, i] * s1, d[q][:, j] * (1 if j == 1 else s2)], 1), col[q]) for q in 'LR'], f'{lab}, {tt} (red = his right, ring = hit)', bx, hit=h))
            v = {q: np.linalg.norm(np.diff(d[q], axis=0), axis=1) * 30 for q in 'LR'}; C.append(plot([(np.stack([np.arange(1, len(v[q]) + 1), v[q]], 1), col[q]) for q in 'LR'], f'{lab}, speed m/s by frame, line = hit', (0, 54, 0, 10), hit=h, equal=False))
        rast.sheet(C, 4, S / f'4_{c}_paths.png')
if 'heights' in do:
    R, p = o['Standing|R'], o['Standing|p']; X = r.skin(R[:1], p[:1])[0]; print('Standing top', X[:, 2].max().round(4), 'low', X[:, 2].min().round(4)); print({k: (p[0, r.ix[k], 2] / 1.7041 * 220).round(1) for k in ('B_L_Forearm', 'B_R_Forearm', 'B_L_Hand', 'B_R_Hand', 'B_L_Calf', 'B_R_Calf', 'B_L_Foot', 'B_R_Foot', 'B_L_UpperArm')}, 'px over the floor (220 px = figure)')
    for q in 'LR': m = np.isin(r.part, [i for i, n in enumerate(r.PN) if n.startswith('Claw') and n[-1] == q]); print(q, 'lowest claw px', (X[m, 2].min() / 1.7041 * 220).round(1))
