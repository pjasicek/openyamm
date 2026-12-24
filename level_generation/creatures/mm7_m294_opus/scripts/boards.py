"""The pictures for STOP A -> review/stopA/. boards.py [turn head hands traj strips small arms]"""
import sys
from PIL import Image, ImageDraw
from geo import *
import rt
from rast import portrait
import os; O = P / os.environ.get('OUT', 'review/stopA'); O.mkdir(parents=True, exist_ok=True); C = P.parent / 'mm7_m294_claude'; which = sys.argv[1:] or ['turn', 'head', 'hands', 'traj', 'strips', 'small', 'arms']; r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); F = r.g['f']; KN = r.g['parts'][r.g['part'][F[:, 0]]]; col = r.g['col'][r.g['part']].copy(); PAINT = tint(None, kinds=KN, cloth=True)
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1')
def lab(im, t): im = im if isinstance(im, Image.Image) else Image.fromarray(im); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 235, 140)); return np.asarray(im)
CL = np.full((len(r.V), 3), .60) * [1, .985, .96]
CLAYC = {'Hair': (.80, .80, .82), 'Locks': (.80, .80, .82), 'Cape': (.36, .35, .37), 'Capelet': (.40, .39, .41), 'Leggings': (.34, .33, .35), 'Boot': (.38, .37, .39), 'Heel': (.30, .29, .31), 'Strap': (.25, .25, .26), 'Nails': (.35, .22, .34)}
for k, v in CLAYC.items(): col[[str(x).split('.')[0] == k for x in r.g['parts'][r.g['part']]]] = v
def fig(clip, f): return r.skin(d[clip + '|R'][f:f + 1], d[clip + '|p'][f:f + 1])[0]
def master(f):
    im = Image.open(f).convert('RGB'); a = np.asarray(im).astype(int); bg = a[4:12, 4:12].reshape(-1, 3).mean(0); m = np.abs(a - bg).sum(-1) > 60; y = np.nonzero(m.sum(1) > 6)[0]; x = np.nonzero(m.sum(0) > 6)[0]; return im, (x[0], y[0], x[-1], y[-1])
LIGHT = (.55, .75, .45)
if 'turn' in which:
    H, W = 1100, 640; sc = H / 1.80; cells = []; ht = r.V[:, 2].max()
    for f in ('01_front', '00_three_quarter', '03_left', '02_back'):
        im, b = master(C / f'references_hd/{f}.png'); k = ht * sc / (b[3] - b[1]); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); cx = round((b[0] + b[2]) / 2 * k); o = Image.new('RGB', (W, H), im.getpixel((3, 3))); o.paste(im, (W // 2 - cx, round((1.80 - ht) / 2 * sc) - round(b[1] * k))); cells.append(lab(o, 'master ' + f[3:]))
    rows = [np.concatenate(cells, 1)]; X = fig('Standing', 0)
    for V, t, pt in ((r.V, 'game mesh LOD0, modelled pose, preview colours', PAINT), (X, 'Standing', PAINT), (r.V, 'flat clay, no normal map', None)): rows.append(np.concatenate([lab(u8(view(V, F, col, a, 0, (0, .06 * (a == 90), ht / 2), 1.80, H, wh=W / H, cull=True, paint=pt, rest=r.V if pt else None, light=LIGHT)), t) for a in (0, 35 if '--flip' in sys.argv else -35, 90, 180)], 1))
    Image.fromarray(np.concatenate(rows)).save(O / '1_turnaround.png')
if 'head' in which:
    R = 860; rr = []; ref = C / 'references_hd'
    for f, b in (('front', None), ('tq', None), ('left', None)): rr.append(lab(Image.open(P / f'references_head/{f}.png').convert('RGB').resize((R, R), Image.LANCZOS), 'master ' + f))
    rows = [np.concatenate(rr, 1)]
    for pt, t in ((PAINT, 'game mesh LOD0, preview colours'), (None, 'flat clay')): rows.append(np.concatenate([lab(u8(portrait(r.V, F, col[F[:, 0]], a, 0, (0, -.02 if a != 90 else .0, 1.555), .34, R, paint=pt)), t) for a in (0, -38, 90)], 1))
    Image.fromarray(np.concatenate(rows)).save(O / '2_head.png')
if 'hands' in which:
    R = 760; X = fig('Standing', 0); G = fig('Cast', 9); B = fig('Cast', 22); rows = []; sel = np.isin([str(k).split('.')[0] for k in KN], ('Hand', 'Nails', 'Tunic'))
    for V, t in ((r.V, 'modelled'), (X, 'Standing'), (B, 'Cast, release')):
        cc_ = []
        for k in 'RL':
            i = [str(x) == 'Hand.' + k for x in r.g['parts'][r.g['part']]]; c = (V[i].min(0) + V[i].max(0)) / 2; s = 1 if k == 'L' else -1
            for az, el in ((s * 60, 10), (s * -110, 10)): cc_.append(lab(u8(view(V, F[sel], col, az, el, c, .27, R, cull=True)), f'{t}, {"right" if k == "R" else "left"} hand'))
        rows.append(np.concatenate(cc_, 1))
    Image.fromarray(np.concatenate(rows)).save(O / '3_hands.png')
if 'strips' in which:
    import subprocess
    for o, c, n, v, s in (('4_cast_strip', 'Cast', 14, 'front,left,tq', 2.3), ('5_gaits_strip', 'Walking,Jog', 11, 'front,left,back', 2.3), ('6_hit_death_strip', 'Hit,Death', 12, 'front,left', 2.6), ('7_stand_fidget_strip', 'Standing,Fidget', 10, 'front,left', 2.0)): subprocess.run([sys.executable, '-W', 'ignore', str(P / 'scripts/strip.py'), 'clips', f'review/stopA/{o}.png', c, f'n={n}', f'views={v}', 'res=330', f'size={s}', 'cull=1'], check=True)
if 'traj' in which:
    rows = []; ix = r.ix
    for c in ('Cast', 'Hit', 'Fidget'):
        R, p = d[c + '|R'], d[c + '|p']; n = len(R); at = np.array([p[0, 0, 0], p[0, 0, 1] - .1, .98]); S, H = 2.1, 900; k = H / S; sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; f0 = 22 if c == 'Cast' else int(sp['L'].argmax()) + 1; X = fig(c, f0); cells = []
        for az, nm in ((0, 'front'), (90, 'her left side')):
            im = Image.fromarray(u8(view(X, F, col, az, 0, at, S, H, wh=1.0, paint=PAINT, rest=r.V))); g = ImageDraw.Draw(im); q = lambda a: (H / 2 + ((a[0] - at[0]) if az == 0 else (a[1] - at[1])) * k, H / 2 - (a[2] - at[2]) * k)
            for s, cl in (('R', (255, 110, 90)), ('L', (110, 170, 255))):
                h = p[:, ix[f'B_{s}_Finger31']]; g.line([q(a) for a in h], fill=cl, width=3)
                for f in range(n): x, y = q(h[f]); e = 4 if f != f0 else 8; g.ellipse([x - e, y - e, x + e, y + e], fill=cl if f != f0 else (255, 255, 90)); (f % (2 if n < 60 else 8) == 0) and g.text((x + 6, y - 6), str(f), fill=(255, 255, 255))
            g.text((8, 6), f'{c} {nm}: knuckle path, red right hand, blue left; body at frame {f0}', fill=(255, 235, 140)); cells.append(np.asarray(im))
        im = Image.new('RGB', (900, H), (30, 33, 38)); g = ImageDraw.Draw(im); g.text((8, 6), f'{c}: hand speed m/s over frames', fill=(255, 235, 140)); mx = max(v.max() for v in sp.values()) * 1.1
        for s, cl in (('R', (255, 110, 90)), ('L', (110, 170, 255))): g.line([(50 + 820 * (i + .5) / n, H - 60 - (H - 140) * v / mx) for i, v in enumerate(sp[s])], fill=cl, width=3)
        for i in range(0, n, 5 if n < 60 else 10): x = 50 + 820 * i / n; g.line([(x, H - 60), (x, H - 54)], fill=(200, 200, 200)); g.text((x - 5, H - 50), str(i), fill=(220, 220, 220))
        for v in range(0, int(mx) + 1, 2 if mx > 5 else 1): y = H - 60 - (H - 140) * v / mx; g.line([(44, y), (870, y)], fill=(60, 64, 72)); g.text((20, y - 6), str(v), fill=(220, 220, 220))
        cells.append(np.asarray(im)); rows.append(np.concatenate(cells, 1))
    Image.fromarray(np.concatenate(rows)).save(O / '8_trajectories.png')
if 'arms' in which:                                             # raised arms, open armholes, head turned 60 degrees
    R = 760; cells = []
    for f, vs in ((14, ((0, 0), (90, 0), (180, 0), (-35, 40))), (22, ((0, 0), (90, 0), (180, 0), (-35, 30)))):
        X = fig('Cast', f); c = d['Cast|p'][f, r.ix['B_Spine1']]; cells.append(np.concatenate([lab(u8(view(X, F, col, a, e, c + [0, 0, .1], 1.0, R, cull=True, paint=PAINT, rest=r.V)), f'Cast {f}') for a, e in vs], 1))
    R0, p0 = d['Standing|R'][0].copy(), d['Standing|p'][:1]; row = []
    for ang in (-60, 60):
        Q = R0.copy(); 
        for j, k in (('B_Neck', .35), ('B_Head', 1.)): Q[r.ix[j]] = rt.rz(math.radians(ang) * k)[0] @ Q[r.ix[j]]
        root = p0[:, 0]; X = r.skin(Q[None], r.fk(Q[None], root))[0]; row += [lab(u8(view(X, F, col, a, 5, (0, .02, 1.42), .75, R, cull=True, paint=PAINT, rest=r.V)), f'head turned {ang}') for a in (0, 180 - 40 * np.sign(ang))]
    cells.append(np.concatenate(row, 1)); Image.fromarray(np.concatenate(cells)).save(O / '9_raised_arms_head_turn.png')
if 'small' in which:                                            # the outline at the size the game shows it
    row = []
    for px in (96, 200):
        for c, f, a in (('Standing', 0, 0), ('Standing', 0, 90), ('Walking', 7, 90), ('Jog', 4, 60), ('Cast', 13, 0), ('Cast', 22, 90)): X = fig(c, f); im = view(X, F, col, a, 0, (d[c + '|p'][f, 0, 0], d[c + '|p'][f, 0, 1] + .1, .86), 1.9, px, wh=1.0, cull=True, paint=PAINT, rest=r.V); b = view(X, F, (0, 0, 0), a, 0, (d[c + '|p'][f, 0, 0], d[c + '|p'][f, 0, 1] + .1, .86), 1.9, px, wh=1.0, bg=(.8, .8, .8), light=(0, 0, 0)); row.append(np.asarray(Image.fromarray(np.concatenate([u8(im), u8(b)])).resize((400, 800), Image.NEAREST)))
    n = len(row) // 2; Image.fromarray(np.concatenate([np.concatenate(row[:n], 1), np.concatenate(row[n:], 1)])).save(O / '10_small.png')
print('BOARDS', which)
