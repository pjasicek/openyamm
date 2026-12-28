"""boards_e.py [1 2 3 4 5 game]: the boards of STOP E, one per must-fix point of review pass 2 (before = work/stopC2_state, now, sprite) and one game board."""
import os, sys; os.environ['OLDSTATE'] = 'stopC2_state'; TODO = sys.argv[1:] or list('12345') + ['game']; sys.argv = ['x']
import numpy as np, glob; from posedpics import *
R = P / 'review/claude/stopE'; NAT = Image.open(P / 'review/lead_native/misc.png').convert('RGB')
def lab_(a, t): im = Image.fromarray(np.asarray(a)).convert('RGB'); d = ImageDraw.Draw(im); d.text((10, 8), t, fill=(255, 255, 255), font=font(30), stroke_width=3, stroke_fill=(0, 0, 0)); return np.asarray(im)
def rows(rs, name):
    w = max(r.shape[1] for r in rs); Image.fromarray(np.vstack([np.pad(r, ((0, 8), (0, w - r.shape[1]), (0, 0)), constant_values=70) for r in rs])).save(R / name); print(R / name)
def cell(row, col, h): q = NAT.crop((288 * col, 532 * row, 288 * col + 288, 532 * row + 532)); return np.asarray(q.resize((round(288 * h / 532), h), 0))
def strip(A, t, items, h): return np.hstack([lab_(small(view(A.ms(A.M(r)[i]), d, center=c(A, A.M(r)[i]) if callable(c) else c, wide=w, h=2 * h, ao=4)), f'{t}  {r} {i}') for r, i, d, c, w in items])
if '1' in TODO:
    it = [('Death', f, (0, -1, .05), (0, -.2, .9), 1.9) for f in (5, 9, 12, 16, 20, 24, 28)]; rows([strip(OLD, 'STOP C2', it, 520), strip(NEW, 'now', it, 520), np.hstack([lab_(cell(0, c, 520), 'sprite ' + n) for c, n in enumerate(('dea', 'deb', 'dec', 'ded', 'dee', 'def'))])], 'point1_death.png')
if '2' in TODO:
    def quarter(A, t):
        o = []; g = A.g; ani = 'Attack'
        for f in (2.5, 4.5, 5.5, 7.5, 8.5, 34.5):
            t_, h = g.world(ani, at=np.array([f / 30.])); m = np.stack([h[n] for n in A.ids], 1).copy(); m[:, :, :3, :3] = C @ m[:, :, :3, :3] @ C.T; m[:, :, :3, 3] = m[:, :, :3, 3] @ C.T * 1000; m = m[0]; o.append(lab_(small(view(A.ms(m), (-1, -.35, .15), center=m[A.ids.index('B_R_Hand'), :3, 3] * .001, wide=.42, h=1040, ao=4)), f'{t}  Attack {f}'))
        return np.hstack(o)
    rows([quarter(OLD, 'STOP C2'), quarter(NEW, 'now')], 'point2_club_between_keys.png')
if '3' in TODO:
    it = [('Hit', f, d, at('Head', (0, -.02, -.02)), .55) for f in (2, 5, 8) for d in ((0, -1, .05), (-1, -.25, .05))]; rows([strip(OLD, 'STOP C2', it, 480), strip(NEW, 'now', it, 480), np.hstack([lab_(cell(1, c, 480), 'sprite wi' + 'abcde'[c - 3]) for c in range(3, 8)])], 'point3_chin.png')
if '4' in TODO:
    it = [('Standing', 0, (0, -1, .03), at('R_Hand', (0, 0, -.03)), .34), ('Standing', 0, (0, -1, .03), at('L_Hand', (0, 0, -.03)), .34), ('Standing', 0, (-1, -.3, .05), at('R_Hand', (0, 0, -.03)), .34), ('Standing', 0, (0, -1, .03), (0, 0, .9), 1.86)]
    s = Image.open(R / 'game/origday/01-close.png').convert('RGB'); s1 = np.asarray(s.crop((670, 600, 990, 860)).resize((640, 520), 0)); rows([strip(OLD, 'STOP C2', it, 520), strip(NEW, 'now', it, 520), lab_(s1, 'sprite in the game')], 'point4_wrists_palms.png')
if '5' in TODO:
    b = P / 'review/claude'; o = []
    for run, y in (('tomb', 0), ('day', 0)): o.append(np.hstack([lab_(np.asarray(Image.open(q).convert('RGB').crop((250, 200, 1350, 900))), t) for q, t in ((R / f'game/orig{run}/01-close.png', f'sprite, {run}'), (b / f'stopC2/game/{run}/01-close.png', f'STOP C2, {run}'), (R / f'game/{run}/01-close.png', f'now, {run}'))]))
    rows(o, 'point5_colours.png')
if 'game' in TODO:
    g = lambda r, k: np.asarray(Image.open(R / f'game/{r}/clip_{k:02d}.png').convert('RGB').crop((250, 180, 1350, 800)).resize((880, 496)))
    F = lambda r, f, box: np.asarray(Image.open(glob.glob(str(R / f'game/{r}/{f}*.png'))[0]).convert('RGB').crop(box).resize((880, 496)))
    a = [int(x) for x in os.environ.get('BLOW', '8 9 12').split()]
    rows([np.hstack([lab_(F('day', '01', (150, 100, 1450, 833)), 'Standing'), lab_(F('behind', '01', (150, 100, 1450, 833)), 'behind'), lab_(F('corpse', '01', (150, 250, 1450, 750)), 'corpse')])] + [np.hstack([lab_(g(r, k), f'{r} {k}') for k in ks]) for r, ks in (('attack', a), ('hit', (4, 6, 8)), ('death', (4, 6, 12)), ('jog', (2, 5, 8)))], 'game_board.png')
