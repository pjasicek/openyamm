"""The review pictures of STOP A (own renderer, back faces left out as in the game): stop_a.py [turn,head,hands,attack,path,gaits,other,death,size] -> review/a_*.png."""
from film import *
from motion import IX
from shapes import Skin, unit
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d
import preview
M = P.parent / 'mm7_m218_claude'; OUTD = P / 'review'; c = dict(np.load(P / 'work/clips.npz')); BG = (90, 96, 104)
def pic(path, box_h, h, w):
    """A master cut to its figure, box_h of its height, on the same grey."""
    im = Image.open(path).convert('RGBA'); a = np.asarray(im)[..., 3]; ys, xs = np.nonzero(a > 40); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); k = h * box_h / im.height; im = im.resize((round(im.width * k), round(im.height * k)), 3); o = Image.new('RGBA', (w, h), (*BG, 255)); x, y = (w - im.width) // 2, round(h * (1 - box_h) * .5); o.paste(im, (x, y), im); return np.asarray(o.convert('RGB')) / 255.
def eyes(K, at=(0, 0), lift=.0003):
    """Iris and pupil as thin caps on the ball, for the pictures only."""
    out = []
    for s in ('.L', '.R'):
        e = K.J['eye' + s][0]; f = unit(np.array([at[0], -1., at[1]])); i = (np.abs(V[:, 0] - e[0]) < .02) & np.isin(np.arange(len(V)), np.unique(F[r['eye'] == 1])); rad = np.sort(np.linalg.norm(V[i] - e, axis=1))[:4].mean(); a = unit(np.cross(f, [0, 0, 1.])); b = np.cross(a, f)
        for ri, cl, up in ((.0060, (.10, .26, .08), lift), (.0027, (.01, .01, .01), lift + .0002)):
            n = 28; t = np.arange(n) * 2 * np.pi / n; ring = lambda q: e + unit(f + (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b) * q / rad) * (rad + up); v = np.vstack([ring(ri), ring(ri * .5), e + f * (rad + up)]); g = [[k, (k + 1) % n, n + (k + 1) % n] for k in range(n)] + [[k, n + (k + 1) % n, n + k] for k in range(n)] + [[n + k, n + (k + 1) % n, 2 * n] for k in range(n)]; g = np.array(g); q = v[g[0]]; g = g if np.cross(q[1] - q[0], q[2] - q[0]) @ f > 0 else g[:, ::-1]; out.append((v, g, np.tile(cl, (len(g), 1))))
    return out
def add(v, f, cl, N, ex):
    for a, b, d in ex: f = np.vstack([f, b + len(v)]); v = np.vstack([v, a]); cl = np.vstack([cl, d]); N = np.vstack([N, np.repeat(unit(np.array([0, -1., .1]))[None], len(a), 0)])
    return v, f, cl, N
def label(rows, names, path):
    im = Image.fromarray((np.clip(np.vstack([np.hstack(x) for x in rows]), 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); y = 0
    for x, n in zip(rows, names): d.text((8, y + 6), n, fill=(255, 255, 255)); y += x[0].shape[0]
    im.save(path); print('PICTURE', path, im.size)
def turn():
    K = Skin(); hi, lo = preview.scene(K, True), preview.scene(K, False); w, h = 640, 1000; az = (0, 90, 180, -45); d = lambda s, a: fast.draw(s[0], s[1], s[2], a, 0, (0, 0, .91), 1.94, h, 2, N=s[3])[:, (h - w) // 2:(h + w) // 2]
    label([[pic(M / 'references_hd' / (n + '.png'), .955, h, w) for n in ('01_front', '03_left', '02_back', '00_three_quarter')], [d(hi, a) for a in az], [d(lo, a) for a in az]], ['masters (the sprite wins: short hair, headband, short loincloth, no pouch)', 'detailed mesh', 'game mesh, LOD0'], OUTD / 'a_turn.png')
def head():
    K = Skin(); rows = [[]]; H_ = 760; m = .30; e = K.J['eye.L'][0]
    for p, ex, ey, px in (('01_front', 658, 606, 2528), ('00_three_quarter', 640, 612, 2528), ('02_profile', 800, 627, 2381)):
        im = Image.open(M / 'references_head' / (p + '.png')).convert('RGBA'); bg = Image.new('RGBA', im.size, (*BG, 255)); im = Image.alpha_composite(bg, im).convert('RGB'); h = m * px; rows[0].append(np.asarray(im.crop((int(ex - h / 2), int(ey - h * .42), int(ex + h / 2), int(ey + h * .58))).resize((H_, H_), 3)) / 255.)
    for s in (preview.scene(K, True), None):
        if s is None: n = fast.vnormals(V, F); i = np.load(P / 'work/low.npz')['lip']; n[i] = unit(gaussian_filter1d(n[i], 2., axis=0, mode='nearest')); g = add(V, F, col, n, eyes(K, lift=.0013))
        else: g = add(*s[:4], eyes(K))
        rows.append([fast.draw(g[0], g[1], g[2], a, 0, np.array([0, -.075 if a > -80 else -.062, e[2] - .024]), m, H_, 2, **({} if g[3] is None else dict(N=g[3]))) for a in (0, -38, -90)])
    label(rows, ['head masters', 'detailed mesh', 'game mesh'], OUTD / 'a_head.png')
def follow(k, fr, j, az, sz, px, el=8): X = [full(c, k, f) for f in fr]; return [[fast.draw(*x, a, el, tuple(c[k + '|p'][f][IX['B_' + j]]), sz, px, 2) for f, x in zip(fr, X)] for a in az]
def hands():
    rows, nm = [], []
    for k, f, h in (('stand', 0, 'L'), ('stand', 0, 'R'), ('attack', 12, 'R'), ('attack', 23, 'L'), ('attack', 23, 'R')): x = full(c, k, f); rows.append([fast.draw(*x, a, 5, tuple(c[k + '|p'][f][IX[f'B_{h}_Finger2']]), .24, 520, 2) for a in ((90, 40, 0, 140, 180) if h == 'L' else (-90, -40, 0, -140, 180))]); nm.append(f'{k}, frame {f}, {"left" if h == "L" else "right"} hand')
    label(rows, nm, OUTD / 'a_hands.png')
def strip(k, fr, az, path, px=None, size=2.25, el=5):
    X = [full(c, k, f) for f in fr]; px = px or 4200 // len(fr); label([[fast.draw(*x, a, el, (c[k + '|p'][0][0][0], c[k + '|p'][0][0][1] - (.25 if k == 'attack' else 0), .90), size, px, 2) for x in X] for a in az], [f'{k} {float(c[k + "|t"][-1]):.2f} s, azimuth {a}, frames {fr}' for a in az], path)
def attack():
    strip('attack', [0, 3, 5, 7, 9, 12, 15, 18, 20, 21, 22, 23, 24, 26, 30, 34, 38, 42], (0, 90, -90), OUTD / 'a_attack.png', px=300, size=2.5)
    fr = [18, 19, 20, 21, 22, 23, 24, 26]; label(follow('attack', fr, 'L_Hand', (0, 90), .45, 520) + follow('attack', fr, 'R_Hand', (0, -90), .45, 520), ['left hand, front', 'left hand, from his left', 'right hand, front', 'right hand, from his right'], OUTD / 'a_attack_hands.png')
def path():
    """One dot a frame: blade tip, left and right hand; from the front and from his left, and the tip's speed."""
    t = c['attack|t']; n = len(t); tip, L_, R_ = [], [], []
    for f in range(n): G, D = spear_frame(c, 'attack', f); tip.append(G + D @ [0, 0, .905 - HOLD]); L_.append(c['attack|p'][f][IX['B_L_Hand']]); R_.append(c['attack|p'][f][IX['B_R_Hand']])
    A = [np.array(x) for x in (tip, L_, R_)]; b = int(A[0][:, 1].argmin()); sp = np.r_[0, np.linalg.norm(np.diff(A[0], axis=0), axis=1) / (t[1] - t[0])]; im = Image.new('RGB', (2700, 1000), BG); d = ImageDraw.Draw(im); C3 = ((255, 220, 120), (120, 200, 255), (255, 140, 140)); v, ff, cl = full(c, 'attack', b)
    for i, a in enumerate((0, 90)):
        size, at = 2.9, np.array([0, -.35, .95]); im.paste(Image.fromarray((fast.draw(v, ff, cl, a, 0, at, size, 900, 2) * 255).astype('u1')), (900 * i, 60)); r_, u, _ = fast.view_axes(a, 0); px = lambda q: (900 * i + 450 + (q - at) @ r_ * 900 / size, 60 + 450 - (q - at) @ u * 900 / size)
        for Q, k in zip(A, C3): xy = [px(q) for q in Q]; d.line(xy, fill=k, width=2); [d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=k) for x, y in xy]; x, y = xy[b]; d.ellipse((x - 11, y - 11, x + 11, y + 11), outline=(255, 255, 255), width=3); [d.text((xy[j][0] + 6, xy[j][1] - 6), str(j), fill=(255, 255, 255)) for j in range(0, n, 4)] if Q is A[0] else None
        d.text((900 * i + 10, 10), ('front' if a == 0 else 'from his left') + f': blade tip yellow, left hand blue, right hand red; ring = blow, frame {b}, {t[b]:.2f} s', fill=(255, 255, 255))
    X = lambda s: 1860 + s / t[-1] * 780; Y = lambda q: 900 - q * 60; d.line([(X(0), Y(0)), (X(t[-1]), Y(0))], fill=(200, 200, 200)); d.line([(X(s), Y(q)) for s, q in zip(t, sp)], fill=C3[0], width=3); d.line([(X(t[b]), Y(0)), (X(t[b]), Y(12))], fill=(255, 255, 255)); d.text((1860, 10), f'speed of the blade tip, m/s: highest {sp.max():.1f} at {t[sp.argmax()]:.2f} s', fill=(255, 255, 255)); [d.text((1835, Y(q) - 6), str(q), fill=(255, 255, 255)) for q in (0, 4, 8, 12)]; im.save(OUTD / 'a_path.png'); print('PICTURE', OUTD / 'a_path.png', 'speed near the blow', sp[b - 5:b + 3].round(1))
def gaits():
    rows, nm = [], []
    for k in ('walk', 'run', 'sprint'):
        n = len(c[k + '|t']); fr = [round(i * (n - 1) / 9) for i in range(9)]; X = [full(c, k, f) for f in fr]
        for a in (90, 0): rows.append([fast.draw(*x, a, 3, (0, c[k + '|p'][0][0][1], .92), 2.1, 440, 2) for x in X]); nm.append(f'{k}, azimuth {a}, frames {fr}')
    label(rows, nm, OUTD / 'a_gaits.png')
def other(): strip('hit', list(range(0, 28, 3)), (0, 90), OUTD / 'a_hit.png'); strip('fidget', list(range(0, 91, 9)), (0, -45), OUTD / 'a_fidget.png'); strip('stand', [0, 30, 60, 90], (0, 90, 180), OUTD / 'a_stand.png', px=700, size=1.95)
def death(): strip('death', [0, 4, 8, 11, 13, 15, 17, 19, 21, 23, 26, 30, 36, 45], (90, 0, -35), OUTD / 'a_death.png', size=2.6); x = full(c, 'dead', 0); fast.save([[fast.draw(*x, a, e, tuple(c['dead|p'][0][0] + [0, .1, 0]), 2.4, 900, 2) for a, e in ((0, 85), (90, 25), (-50, 25))]], OUTD / 'a_dead.png')
def size():
    """Outline at 96 and 200 px beside the native frame."""
    x = full(c, 'stand', 0); n = Image.open(M / 'references_native/m218aa0.png').convert('RGBA'); a = np.asarray(n)[..., 3]; ys, xs = np.nonzero(a > 40); n = n.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); rows = []
    for px in (200, 96):
        row = []
        for q in ('native', 'model', 'outline'):
            if q == 'native': i = n.resize((round(n.width * px / n.height), px), 3); o = Image.new('RGBA', (px * 2, px), (*BG, 255)); o.paste(i, ((px * 2 - i.width) // 2, 0), i); im = np.asarray(o.convert('RGB')) / 255.
            else: g = fast.draw(*x, 0, 0, (0, 0, .906), 1.815, px, 3); im = np.tile(np.array(BG) / 255., (px, px * 2, 1)); g = np.where((np.abs(g - np.array(BG) / 255.).sum(-1) > .06)[..., None], .05, .9) if q == 'outline' else g; im[:, px // 2:px // 2 + px] = g
            row.append(np.kron(im, np.ones((4 if px == 200 else 4, 4, 1))))
        o = np.hstack(row); rows.append(np.pad(o, ((0, 0), (0, 4800 - o.shape[1]), (0, 0)), constant_values=.35))
    Image.fromarray((np.vstack(rows) * 255).astype('u1')).save(OUTD / 'a_size.png'); print('PICTURE', OUTD / 'a_size.png')
if __name__ == '__main__':
    from multiprocessing import Process
    ps = [Process(target=globals()[k]) for k in (sys.argv[1].split(',') if len(sys.argv) > 1 else 'turn,head,hands,attack,path,gaits,other,death,size'.split(','))]; [q.start() for q in ps]; [q.join() for q in ps]; sys.exit(any(q.exitcode for q in ps))
