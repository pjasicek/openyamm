"""The pictures of STOP A2: stop_a2.py [head,turn,arm,grip] -> review/a2_*.png. Head: master, detailed mesh and game mesh in three views, and at play distance; turnaround beside the sprite;
the arm at its highest; the right hand round the grip."""
from stop_a import *
import clay_paint, dress, gear, headgear
def hi_scene():
    """Detailed mesh in the bind pose with the marks of the face."""
    K = Skin(); G = gear.Dressed(K); X, F_, C_, D = preview.scene(K, G, True); k = list(D); cnt = np.array([D[q] for q in k]); part = np.repeat(np.array(k), cnt); v, f, cl, n = clay_paint.painted(PAINT, X, F_, C_, part == 'eyes', times=2, skin=part == 'head'); f = f.view(fast.Faces); f.N = n; return K, (v, f, cl)
def masters(K, m, H_):
    o_ = []
    for p, ex, ey, px in (('00_front', 627, 622, 2965), ('01_three_quarter', 700, 572, 2700), ('02_profile', 800, 628, 3272)):
        im = Image.open(P / 'references_head' / (p + '.png')).convert('RGBA'); im = Image.alpha_composite(Image.new('RGBA', im.size, (*BG, 255)), im).convert('RGB'); h = m * px; o = Image.new('RGB', (int(h), int(h)), BG); o.paste(im, (-int(ex - h / 2), -int(ey - h * .50))); o_.append(np.asarray(o.resize((H_, H_), 3)) / 255.)
    return o_
def head():
    K, hi = hi_scene(); lo = FACE(V); g = lo[1].view(fast.Faces); g.N = lo[3]; lo = (lo[0], g, lo[2]); e = K.eye; H_ = 760; m = .34; at = np.array([0, -.060, e[2]]); rows = [masters(K, m, H_)]
    for s in (hi, lo): rows.append([fast.draw(*s, a, 0, at, m, H_, 2) for a in (0, -46, -90)])
    q = np.array([0, -.08, e[2] - .030]); rows.append([fast.draw(*hi, 0, 0, q, .13, H_, 2), fast.draw(*lo, 0, 0, q, .13, H_, 2), fast.draw(*lo, -46, 0, q, .13, H_, 2)]); label(rows, ['head masters', 'detailed mesh (brows, lips and irises are marks for the picture)', 'game mesh LOD0', 'near: detailed, game, game'], OUTD / 'a2_head.png')
    far = []                                               # play distance: she is 200, 130 and 96 pixels tall; shown four times enlarged
    for px in (200, 130, 96):
        x = full(c, 'stand', 0); far.append([np.kron(fast.draw(*x, a, 5, (c['stand|p'][0][0][0], c['stand|p'][0][0][1], 1.42), .62, round(px * .62 / 1.75), 3), np.ones((8, 8, 1))) for a in (0, -45, -90, 180)])
    w = max(sum(i.shape[1] for i in r_) for r_ in far); im = np.vstack([np.pad(np.hstack(r_), ((0, 6), (0, w - sum(i.shape[1] for i in r_)), (0, 0)), constant_values=.3) for r_ in far]); Image.fromarray((im * 255).astype('u1')).save(OUTD / 'a2_head_far.png'); print('PICTURE', OUTD / 'a2_head_far.png', im.shape[1::-1])
def native(path, w, h, box=.93):
    im = Image.open(path).convert('RGBA'); a = np.asarray(im)[..., 3]; ys, xs = np.nonzero(a > 40); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); k = h * box / im.height; im = im.resize((round(im.width * k), round(im.height * k)), 0); o = Image.new('RGBA', (w, h), (*BG, 255)); o.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im); return np.asarray(o.convert('RGB')) / 255.
def turn():
    K, hi = hi_scene(); w, h = 620, 1000; lo = full(c, 'stand', 0); az = (0, -45, -90, -135, 180); d = lambda s, a, x=0, y=0: fast.draw(s[0], s[1], s[2], a, 0, (x, y, .91), 1.98, h, 2)[:, (h - w) // 2:(h + w) // 2]; p0 = c['stand|p'][0][0]; L = [P / f'work/native_stand_{i}.png' for i in range(5)]; L = [q if q.exists() else None for q in L]
    rows = [[native(q, w, h) if q else np.full((h, w, 3), .35) for q in L]] if any(L) else []; label(rows + [[d(lo, a, p0[0], p0[1]) for a in az], [d(hi, a) for a in az]], (['original sprite'] if rows else []) + ['game mesh LOD0, standing pose', 'detailed mesh, bind pose'], OUTD / 'a2_turn.png')
def arm():
    """Frame of the attack in which the right hand is highest."""
    z = np.array([c['attack|p'][f][IX['B_R_Hand']][2] for f in range(len(c['attack|t']))]); f = int(z.argmax()); x = full(c, 'attack', f); p0 = c['attack|p'][f][IX['B_Spine2']]; label([[fast.draw(*x, a, 3, tuple(p0 + [0, 0, .16]), 1.15, 760, 2) for a in (0, -60, 60, 180)], [fast.draw(*x, a, e, tuple(p0 + [-.10, 0, .14]), .52, 760, 2) for a, e in ((0, 0), (-70, 5), (-140, 10), (180, 0))]], [f'attack, frame {f}: right arm at its highest, front, right, left, back', 'shoulder, strap, plate and scabbard close'], OUTD / 'a2_arm.png')
def grip_():
    rows, nm = [], []; b = int(np.abs(c['attack|t'] - BLOW).argmin())
    for k, f in (('stand', 0), ('attack', 14), ('attack', b)): x = full(c, k, f); rows.append([fast.draw(*x, a, e, tuple(c[k + '|p'][f][IX['B_R_Finger2']]), .20, 560, 2) for a, e in ((-90, 5), (0, 5), (90, 5), (135, 15), (180, 5))]); nm.append(f'{k}, frame {f}: right hand')
    x = full(c, 'stand', 0); rows.append([fast.draw(*x, a, 5, tuple(c['stand|p'][0][IX['B_L_Finger2']]), .20, 560, 2) for a in (90, 40, 0, -90, 180)]); nm.append('stand: the empty left hand'); label(rows, nm, OUTD / 'a2_grip.png')
if __name__ == '__main__':
    for k in (sys.argv[1] if len(sys.argv) > 1 else 'head,turn,arm,grip').split(','): dict(head=head, turn=turn, arm=arm, grip=grip_)[k]()
