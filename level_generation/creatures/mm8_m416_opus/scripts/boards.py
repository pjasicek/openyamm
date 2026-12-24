"""The pictures for STOP A -> review/stopA2/. boards.py [turn head hands attack film traj hitdeath gaits sil]"""
import sys
from PIL import Image, ImageDraw
from geo import *
import rast, normals, attach
from paint import paint
from anim import r, ix
O = P / 'review/stopA2'; which = sys.argv[1:] or ['turn', 'head', 'hands', 'attack', 'film', 'traj', 'hitdeath', 'gaits', 'sil']; d = np.load(P / 'work/clips.npz'); I_, F_, COL = paint(r.g)
def u8(a): return (np.clip(a, 0, 1) * 255).astype('u1')
def lab(im, t): im = Image.fromarray(im) if isinstance(im, np.ndarray) else im; ImageDraw.Draw(im).text((8, 6), t, fill=(255, 235, 140)); return np.asarray(im)
def stack(rows, f): w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows])).save(O / f); print(O / f)
def posed(c, fr): R, p = d[c + '|R'][fr], d[c + '|p'][fr]; return attach.carried(r, r.skin(R, p), R, p, d[c + '|bolt'][fr], d[c + '|pull'][fr])[:, I_], p
def master(f, k, W, H, z):
    """a master scaled so that her height fits, feet on the same line"""
    im = Image.open(P / f'references_hd/{f}.png').convert('RGB'); a = np.asarray(im).astype(int); bg = a[4:12, 4:12].reshape(-1, 3).mean(0); m = np.abs(a - bg).sum(-1) > 60; y = np.nonzero(m.sum(1) > 6)[0]; x = np.nonzero(m.sum(0) > 6)[0]; s = 1.719 * k / (y[-1] - y[0]); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); o = Image.new('RGB', (W, H), im.getpixel((3, 3))); o.paste(im, (W // 2 - round((x[0] + x[-1]) / 2 * s), round(H / 2 + z * k - y[-1] * s))); return lab(o, 'master ' + f[3:])
if 'turn' in which:
    H, W, z, S = 1000, 640, .86, 1.85; k = H / S; rows = [np.concatenate([master(f, k, W, H, z) for f in ('01_front', '00_three_quarter', '03_left', '02_back')], 1)]
    nat = Image.open(P / 'review/native_stand.png').convert('RGB'); X, p = posed('Standing', np.array([0])); at = (p[0, 0, 0], p[0, 0, 1], z)
    rows.append(np.concatenate([lab(u8(rast.view(X[0], F_, COL, a, 4 if t else 0, at, S, H, wh=W / H, cull=True)), 'game mesh LOD0 in the stand, flat clay, no normal map') for a, t in ((0, 0), (-35, 1), (90, 0), (180, 0))], 1)); h_ = nat.height // 5; nat = [np.asarray(nat.crop((0, i * h_, nat.width, (i + 1) * h_)).resize((round(nat.width * 700 / h_), 700), Image.LANCZOS)) for i in range(5)]; rows.append(lab(np.concatenate(nat, 1), 'native stand')); stack(rows, '1_turnaround.png')
if 'head' in which:
    R = 760; LO = Mesh.load(P / 'work/low.npz'); HI = Mesh(); [HI.p.update(Mesh.load(P / f'work/{x}.npz').p) for x in ('garments', 'suit', 'head', 'headgear')]; S = json.loads((P / 'scripts/face.json').read_text()); at = (0, -.05, S['z0'] - (490 - 556) * S['k']); sz = 700 * S['k']; rows = []
    def ma(n, b): i = Image.open(P / f'references_head/{n}.png').convert('RGBA'); return lab(Image.alpha_composite(Image.new('RGBA', i.size, (110, 110, 110, 255)), i).convert('RGB').crop(b).resize((R, R), Image.LANCZOS), 'master ' + n)
    rows.append(np.concatenate([ma('front', (290, 140, 990, 840)), ma('three_quarter', (270, 140, 970, 840)), ma('left', (180, 140, 880, 840))], 1))
    for m, t in ((HI, 'detailed mesh'), (LO, 'game mesh LOD0, clay')):
        nm = [n for n in m.p if n.split('.')[0] in ('Skin', 'Head', 'Vest', 'Collar', 'Lapel', 'Placket', 'Bandanna', 'ScarfKnot', 'ScarfTail', 'Hair', 'Temple', 'White', 'Iris', 'Pupil', 'Eye', 'Arm', 'Button')]; n = normals.mesh(m, nm); v = np.vstack([m.p[x][0] for x in nm]); of = np.cumsum([0] + [len(m.p[x][0]) for x in nm]); f = np.vstack([tri(np.asarray(m.p[x][1]) if isinstance(m.p[x][1], np.ndarray) else m.p[x][1]) + o_ for x, o_ in zip(nm, of)]); c = np.vstack([np.tile(np.asarray(m.p[x][2], float), (len(m.p[x][0]), 1)) for x in nm])
        if m is LO:
            o = 0; pt = []
            for i, x in enumerate(nm): pt.append(np.full(len(m.p[x][0]), i))
            idx, f, c = paint(dict(v=v, f=np.asarray(f), part=np.concatenate(pt), parts=np.array(nm), col=np.array([m.p[x][2] for x in nm]))); v, n = v[idx], n[idx]
        rows.append(np.concatenate([lab(u8(rast.portrait(v, f, c[np.asarray(f)[:, 0]], az, el, at, sz, R, None, n=n)), t) for az, el in ((0, 0), (-38, 3), (90, 0))], 1))
    stack(rows, '2_head.png')
if 'hands' in which:
    R = 620; rows = []
    for c, fr, b, vs, t in (('Standing', 0, 'B_R_Finger31', ((-70, 10), (20, 0), (110, 15), (-160, 10)), 'right hand on the handle, stand'), ('Attack', 14, 'B_L_Finger31', ((60, -20), (0, -10), (120, 0), (30, -60)), 'left hand on the fore-stock, one frame before the shot'), ('Standing', 0, 'B_L_Finger31', ((90, 0), (0, 0), (180, 0), (-90, 5)), 'left hand, stand')):
        X, p = posed(c, np.array([fr])); rows.append(np.concatenate([lab(u8(rast.view(X[0], F_, COL, az, el, p[0, ix[b]], .30, R, cull=True)), t) for az, el in vs], 1))
    stack(rows, '3_hands.png')
def strip(c, fr, az, el, S, res, t='', follow=None, walk=False, wh=.8):
    X, p = posed(c, fr); out = []
    for i, f in enumerate(fr): at = p[i, ix[follow]] if follow else np.r_[p[i, 0, :2] if walk else d[c + '|p'][0, 0, :2], .86]; out.append(lab(u8(rast.view(X[i], F_, COL, az, el, at, S, res, wh=wh, cull=True)), f'{t or c} {f}' if i == 0 else str(f)))
    return np.concatenate(out, 1)
def native(f, w): im = Image.open(P / f'review/native_{f}.png').convert('RGB'); return lab(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS), 'native')
if 'attack' in which: fr = np.array([0, 4, 8, 11, 15, 16, 19, 23, 26, 30, 36]); a = strip('Attack', fr, -35, 5, 2.1, 330); stack([native('attack', a.shape[1]), a, strip('Attack', fr, 90, 0, 2.1, 330), strip('Attack', fr, 0, 0, 2.1, 330)], '4_attack.png')
if 'film' in which: fr = np.arange(6, 22); stack([strip('Attack', fr, 60, -15, .55, 300, 'left hand, frame', 'B_L_Hand', wh=.8), strip('Attack', fr, 0, 50, .55, 300, 'left hand from above', 'B_L_Hand', wh=.8), strip('Attack', fr, -70, 10, .55, 300, 'right hand', 'B_R_Hand', wh=.8)], '4b_attack_hands.png')
if 'hitdeath' in which: fr = np.linspace(0, 24, 9).round().astype(int); g = np.array([0, 4, 8, 12, 16, 21, 27, 34, 51]); a = strip('Hit', fr, -35, 5, 2.1, 330); stack([native('hit', 900), a, strip('Hit', fr, 90, 0, 2.1, 330), native('death', a.shape[1]), strip('Death', g, -35, 12, 2.6, 330, wh=.8), strip('Death', g, 90, 0, 2.6, 330), strip('Dead', np.array([0]), 0, 80, 2.2, 700, wh=1)], '6_hit_death.png')
if 'gaits' in which:
    rows = [native('walk', 2400)]
    for c in ('Walk2', 'Walking', 'Jog2', 'Sprint'):
        fr = np.linspace(0, len(d[c + '|R']) - 1, 9).round().astype(int); rows += [strip(c, fr, 90, 0, 2.0, 340, walk=True), strip(c, fr, 0, 0, 2.0, 340, walk=True)]
    rows += [strip('Fidget', np.linspace(0, 90, 9).round().astype(int), -20, 5, 2.0, 340), native('fidget', 900)]; stack(rows, '7_walk_run_fidget.png')
if 'sil' in which:
    X, p = posed('Standing', np.array([0])); Y, q = posed('Attack', np.array([15])); rows = []
    for h in (200, 96): rows.append(np.concatenate([np.pad(u8(rast.view(Z[0], F_, COL * k, a, 0, (w[0, 0, 0], w[0, 0, 1], .9), 1.95, h, wh=1., cull=True)), ((0, 200 - h), (0, 200 - h), (0, 0))) for k in (0, 1) for Z, w in ((X, p), (Y, q)) for a in (0, -45, 90)], 1))
    stack(rows, '8_silhouettes.png')
if 'traj' in which:
    from scipy.ndimage import map_coordinates; rows = []
    for c in ('Attack', 'Hit', 'Fidget'):
        p = d[c + '|p']; n = len(p); at = np.array([p[0, 0, 0], p[0, 0, 1] - .1, .98]); S, H = 2.1, 900; k = H / S; sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; f0 = 15 if c == 'Attack' else int(sp['L'].argmax()) + 1; X = posed(c, np.array([f0]))[0][0]; cells = []; f7 = {s: p[:, ix[f'B_{s}_Finger31']] for s in 'LR'}; f7['F'] = p[:, ix['B_R_Foot']]; f7['H'] = p[:, ix['B_Head']]
        for az, nm in ((0, 'front'), (90, 'her left side')):
            im = Image.fromarray(u8(rast.view(X, F_, COL * .45 + .25, az, 0, at, S, H, wh=1.0))); g = ImageDraw.Draw(im); q = lambda a: (H / 2 + ((a[0] - at[0]) if az == 0 else (a[1] - at[1])) * k, H / 2 - (a[2] - at[2]) * k)
            for s, cl in (('R', (255, 110, 90)), ('L', (110, 170, 255)), ('F', (120, 230, 130)), ('H', (240, 220, 110))):
                h = f7[s]; g.line([q(a) for a in h], fill=cl, width=3)
                for f in range(n): x, y = q(h[f]); e = 3 if f != f0 else 8; g.ellipse([x - e, y - e, x + e, y + e], fill=cl if f != f0 else (255, 255, 90)); (f % (3 if n < 60 else 10) == 0) and s in 'LR' and g.text((x + 6, y - 6), str(f), fill=(255, 255, 255))
            cells.append(lab(im, f'{c} {nm}: right knuckles red, left blue, right ankle green, head yellow; body at frame {f0}'))
        im = Image.new('RGB', (900, H), (30, 33, 38)); g = ImageDraw.Draw(im); mx = max(v.max() for v in sp.values()) * 1.1
        for v in range(0, int(mx) + 1, 2 if mx > 5 else 1): y = H - 60 - (H - 140) * v / mx; g.line([(44, y), (870, y)], fill=(60, 64, 72)); g.text((20, y - 6), str(v), fill=(220, 220, 220))
        for i in range(0, n, 5 if n < 60 else 10): x = 50 + 820 * i / n; g.line([(x, H - 60), (x, H - 54)], fill=(200, 200, 200)); g.text((x - 5, H - 50), str(i), fill=(220, 220, 220))
        for s, cl in (('R', (255, 110, 90)), ('L', (110, 170, 255))): g.line([(50 + 820 * (i + .5) / n, H - 60 - (H - 140) * v / mx) for i, v in enumerate(sp[s])], fill=cl, width=3)
        cells.append(lab(im, f'{c}: hand speed m/s over frames, right red, left blue')); rows.append(np.concatenate(cells, 1))
    stack(rows, '5_trajectories.png')
