"""The review pictures of STOP A (own renderer, back faces left out as in the game): stop_a.py [turn,head,hands,attack,path,gaits,other,death,size,look] -> review/a_*.png."""
from film import *
from motion import IX
from shapes import Skin, unit
from PIL import Image, ImageDraw
import preview
OUTD = P / 'review'; c = dict(np.load(P / 'work/clips.npz')); BG = (90, 96, 104); BLOW = .77
def pic(path, box_h, h, w):
    """A master cut to its figure, box_h of its height, on the same grey."""
    im = Image.open(path).convert('RGBA'); a = np.asarray(im)[..., 3]
    if a.min() > 250: q = np.asarray(im)[..., :3].astype(int); a = 255 * (np.abs(q - q[4, 4]).sum(-1) > 60)
    ys, xs = np.nonzero(a > 40); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); k = min(h * box_h / im.height, w / im.width); im = im.resize((round(im.width * k), round(im.height * k)), 3); o = Image.new('RGBA', (w, h), (*BG, 255)); x, y = (w - im.width) // 2, round((h - im.height) * .5); o.paste(im, (x, y), im); return np.asarray(o.convert('RGB')) / 255.
def label(rows, names, path):
    im = Image.fromarray((np.clip(np.vstack([np.hstack(x) for x in rows]), 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); y = 0
    for x, n in zip(rows, names): d.text((8, y + 6), n, fill=(255, 255, 255)); y += x[0].shape[0]
    im.save(path); print('PICTURE', path, im.size)
def scenes(): import gear; K = Skin(); G = gear.Dressed(K); return K, preview.scene(K, G, True)
def turn():
    K, hi = scenes(); w, h = 760, 1100; lo = full(c, 'stand', 0); az = (0, 90, 180, -45); d = lambda s, a, cx=0: fast.draw(s[0], s[1], s[2], a, 0, (0, 0, .91), 1.98, h, 2)[:, (h - w) // 2:(h + w) // 2]
    label([[pic(P / 'references_hd' / (n + '.png'), .93, h, w) for n in ('01_front', '03_left', '02_back', '00_three_quarter')], [d(hi, a) for a in az], [d(lo, a) for a in az]], ['masters (the raw sprite wins)', 'detailed mesh, bind pose', 'game mesh LOD0, standing pose'], OUTD / 'a_turn.png')
def head():
    K, hi = scenes(); H_ = 760; m = .34; e = K.eye; rows = [[]]
    for p, ex, ey, px in (('00_front', 627, 622, 2965), ('01_three_quarter', 700, 572, 2700), ('02_profile', 800, 628, 3272)):
        im = Image.open(P / 'references_head' / (p + '.png')).convert('RGBA'); bg = Image.new('RGBA', im.size, (*BG, 255)); im = Image.alpha_composite(bg, im).convert('RGB'); h = m * px; o = Image.new('RGB', (int(h), int(h)), BG); o.paste(im, (-int(ex - h / 2), -int(ey - h * .52))); rows[0].append(np.asarray(o.resize((H_, H_), 3)) / 255.)
    lo = (V, F, col)
    for s in (hi, lo): rows.append([fast.draw(s[0], s[1], s[2], a, 0, np.array([0, -.060, e[2] - .012]), m, H_, 2) for a in (0, -44, -90)])
    rows.append([fast.draw(*hi[:3], 0, 0, np.array([0, -.08, e[2] - .02]), .15, H_, 2), fast.draw(V, F, col, 0, 0, np.array([0, -.08, e[2] - .02]), .15, H_, 2), fast.draw(V, F, col, -44, 0, np.array([0, -.08, e[2] - .02]), .15, H_, 2)]); label(rows, ['head masters', 'detailed mesh', 'game mesh', 'eyes and mouth: detailed, game, game'], OUTD / 'a_head.png')
def hands():
    b = int(np.abs(c['attack|t'] - BLOW).argmin()); rows, nm = [], []
    for k, f, h in (('stand', 0, 'L'), ('stand', 0, 'R'), ('attack', 14, 'R'), ('attack', b, 'R'), ('attack', b, 'L')): x = full(c, k, f); rows.append([fast.draw(*x, a, e, tuple(c[k + '|p'][f][IX[f'B_{h}_Finger2']]), .26, 520, 2) for a, e in (((90, 5), (40, 5), (0, 5), (140, 5), (180, 5), (0, 80)) if h == 'L' else ((-90, 5), (-40, 5), (0, 5), (90, 5), (180, 5), (0, 80)))]); nm.append(f'{k}, frame {f}, {"left" if h == "L" else "right"} hand')
    label(rows, nm, OUTD / 'a_hands.png')
def strip(k, fr, az, path, px=None, size=2.25, el=5, dy=0.):
    X = [full(c, k, f) for f in fr]; px = px or 4200 // len(fr); label([[fast.draw(*x, a, el, (c[k + '|p'][0][0][0], c[k + '|p'][0][0][1] - dy, .95), size, px, 2) for x in X] for a in az], [f'{k} {float(c[k + "|t"][-1]):.2f} s, azimuth {a}, frames {fr}' for a in az], path)
def attack():
    b = int(np.abs(c['attack|t'] - BLOW).argmin()); strip('attack', [0, 4, 7, 10, 13, 16, 19, b - 2, b - 1, b, b + 1, b + 2, 28, 33, 38, 45], (0, 90, -90, -45), OUTD / 'a_attack.png', px=300, size=2.7, dy=.30)
def path():
    """One dot a frame: blade tip, right and left hand; from the front and from her left, and the tip's speed."""
    t = c['attack|t']; n = len(t); tip, L_, R_ = [], [], []
    for f in range(n): g, M = sword_frame(c, 'attack', f); tip.append(g + M @ TIP); L_.append(c['attack|p'][f][IX['B_L_Hand']]); R_.append(g)
    A = [np.array(x) for x in (tip, R_, L_)]; b = int(np.abs(t - BLOW).argmin()); sp = np.r_[0, np.linalg.norm(np.diff(A[0], axis=0), axis=1) / (t[1] - t[0])]; im = Image.new('RGB', (2700, 1000), BG); d = ImageDraw.Draw(im); C3 = ((255, 220, 120), (255, 140, 140), (120, 200, 255)); v, ff, cl = full(c, 'attack', b)
    for i, a in enumerate((0, 90)):
        size, at = 2.7, np.array([0, -.35, 1.05]); im.paste(Image.fromarray((fast.draw(v, ff, cl, a, 0, at, size, 900, 2) * 255).astype('u1')), (900 * i, 60)); r_, u, _ = fast.view_axes(a, 0); px = lambda q: (900 * i + 450 + (q - at) @ r_ * 900 / size, 60 + 450 - (q - at) @ u * 900 / size)
        for Q, k in zip(A, C3): xy = [px(q) for q in Q]; d.line(xy, fill=k, width=2); [d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=k) for x, y in xy]; x, y = xy[b]; d.ellipse((x - 11, y - 11, x + 11, y + 11), outline=(255, 255, 255), width=3); [d.text((xy[j][0] + 6, xy[j][1] - 6), str(j), fill=(255, 255, 255)) for j in range(0, n, 4)] if Q is A[0] else None
        d.text((900 * i + 10, 10), ('front' if a == 0 else 'from her left') + f': blade tip yellow, right hand red, left hand blue; ring = blow, frame {b}, {t[b]:.2f} s', fill=(255, 255, 255))
    X = lambda s: 1860 + s / t[-1] * 780; Y = lambda q: 900 - q * 55; d.line([(X(0), Y(0)), (X(t[-1]), Y(0))], fill=(200, 200, 200)); d.line([(X(s), Y(q)) for s, q in zip(t, sp)], fill=C3[0], width=3); d.line([(X(t[b]), Y(0)), (X(t[b]), Y(12))], fill=(255, 255, 255)); d.text((1860, 10), f'speed of the blade tip, m/s: highest {sp.max():.1f} at {t[sp.argmax()]:.2f} s', fill=(255, 255, 255)); [d.text((1835, Y(q) - 6), str(q), fill=(255, 255, 255)) for q in (0, 4, 8, 12)]; im.save(OUTD / 'a_path.png'); print('PICTURE', OUTD / 'a_path.png')
def gaits():
    rows, nm = [], []
    for k in ('walk', 'run', 'sprint'):
        n = len(c[k + '|t']); fr = [round(i * (n - 1) / 9) for i in range(9)]; X = [full(c, k, f) for f in fr]
        for a in (90, 0, 180): rows.append([fast.draw(*x, a, 3, (0, c[k + '|p'][0][0][1], .92), 2.1, 440, 2) for x in X]); nm.append(f'{k}, azimuth {a}, frames {fr}')
    label(rows, nm, OUTD / 'a_gaits.png')
def other(): strip('hit', list(range(0, 25, 3)), (0, 90), OUTD / 'a_hit.png'); strip('fidget', list(range(0, 97, 10)), (0, -45), OUTD / 'a_fidget.png'); strip('stand', [0, 30, 60, 90], (0, 90, 180), OUTD / 'a_stand.png', px=700, size=1.95)
def death(): strip('death', [0, 5, 9, 13, 16, 19, 22, 24, 26, 28, 31, 35, 40, 48], (90, 0, -60), OUTD / 'a_death.png', size=2.7); x = full(c, 'dead', 0); at = tuple((x[0][:len(V)].min(0) + x[0][:len(V)].max(0)) / 2); fast.save([[fast.draw(*x, a, e, at, 2.1, 900, 2) for a, e in ((0, 85), (0, 30), (-90, 25), (150, 30))]], OUTD / 'a_dead.png')
def look():
    """Head turned to the limits of the live rows."""
    import look as LK; rows, nm = [], []; b = int(np.abs(c['attack|t'] - BLOW).argmin())
    for k, f in (('stand', 0), ('walk', 6), ('attack', 14), ('attack', b), ('fidget', 50)):
        for az in (-20, 180):
            row = []
            for y, p in ((-60, 0), (60, 0), (-60, -35), (60, -35), (-60, 35), (60, 35)): r1, x1 = LK.turned(c[k + '|R'][f], c[k + '|p'][f], y, p); v = pose(r1, x1); row.append(fast.draw(np.vstack([v, sword_at(*sword_frame(c, k, f))]), np.vstack([F, SF + len(v)]), np.vstack([col, SC]), az, 10, tuple(x1[IX['B_Neck']] + [0, 0, .05]), .62, 420, 2))
            rows.append(row); nm.append(f'{k}, frame {f}: yaw -60, +60, then with pitch up, then down')
    label(rows, nm, OUTD / 'a_headturn.png')
def size():
    """Outline at 200 and 96 px beside the native frame."""
    x = full(c, 'stand', 0); n = next(iter(sorted((P / 'work').glob('native_stand.png'))), None); rows = []
    for px in (200, 96):
        row = []
        for q in (['native'] if n else []) + ['model', 'outline']:
            if q == 'native': i = Image.open(n).convert('RGBA'); a = np.asarray(i)[..., 3]; ys, xs = np.nonzero(a > 40); i = i.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); i = i.resize((round(i.width * px / i.height), px), 3); o = Image.new('RGBA', (px * 2, px), (*BG, 255)); o.paste(i, ((px * 2 - i.width) // 2, 0), i); im = np.asarray(o.convert('RGB')) / 255.
            else: g = fast.draw(*x, 0, 0, (0, 0, .90), 1.86, px, 3); im = np.tile(np.array(BG) / 255., (px, px * 2, 1)); g = np.where((np.abs(g - np.array(BG) / 255.).sum(-1) > .06)[..., None], .05, .9) if q == 'outline' else g; im[:, px // 2:px // 2 + px] = g
            row.append(np.kron(im, np.ones((4, 4, 1))))
        rows.append(np.hstack(row))
    w = max(r.shape[1] for r in rows); Image.fromarray((np.vstack([np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=.35) for r in rows]) * 255).astype('u1')).save(OUTD / 'a_size.png'); print('PICTURE', OUTD / 'a_size.png')
if __name__ == '__main__':
    from multiprocessing import Process
    ps = [Process(target=globals()[k]) for k in (sys.argv[1].split(',') if len(sys.argv) > 1 else 'turn,head,hands,attack,path,gaits,other,death,size,look'.split(','))]; sys.argv = sys.argv[:1]; [q.start() for q in ps]; [q.join() for q in ps]; sys.exit(any(q.exitcode for q in ps))
