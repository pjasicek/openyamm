"""The review pictures of STOP A2: stop_a2.py [head2,figure,gear2,fall] -> review/a2_*.png. Own renderer, back faces left out as in the game (leaves show both sides)."""
import sys
from stop_a import *
import headgear
def game_normals(v):
    """Normals of the game mesh as it will have them: smooth, the line between the lips even, leaves soft."""
    n = fast.vnormals(v, F); i = np.load(P / 'work/low.npz')['lip']; n[i] = unit(gaussian_filter1d(n[i], 2., axis=0, mode='nearest')); return n
def bind():
    """Game mesh in the bind pose with the hem cut in and the leaves from both sides."""
    K = Skin(); n = game_normals(V); lf = PTS == 'twigs'; n[lf] = headgear.bush_normals(K, V[lf]); v = np.vstack([V, V[CA] * (1 - CT) + V[CB] * CT, V[LV]]); return K, (v, FS, CS, np.vstack([n, unit(n[CA] * (1 - CT) + n[CB] * CT), n[LV]]))
def on_grey(path, box, size):
    im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, (*BG, 255)); return np.asarray(Image.alpha_composite(bg, im).convert('RGB').crop(box).resize(size, 3)) / 255.
def head2():
    K, lo = bind(); hi = preview.scene(K, True); rows = [[], []]; H_ = 760; m = .34; e = K.J['eye.L'][0]
    for p, ex, ey, px in (('01_front', 658, 606, 2528), ('00_three_quarter', 640, 612, 2528), ('02_profile', 800, 627, 2381), ('03_back', 627, 612, 2528)): h = m * px; rows[0].append(on_grey(M / 'references_head' / (p + '.png'), (int(ex - h / 2), int(ey - h * .52), int(ex + h / 2), int(ey + h * .48)), (H_, H_)))
    z = Image.open(P / 'review/inputs/lead_sprite_zoom.png').convert('RGB'); rows[1] = [np.asarray(z.crop((600 * i + 2, 0, 600 * i + 598, 596)).resize((H_, H_), 3)) / 255. for i in range(4)]
    for s, l in ((hi, .0013), (lo, .0013)): g = add(*s[:4], eyes(K, lift=l)); rows.append([fast.draw(g[0], g[1], g[2], a, 0, np.array([0, {0: -.075, -38: -.075, -90: -.045, 180: -.02}[a], e[2] + .012]), m, H_, 2, N=g[3]) for a in (0, -38, -90, 180)])
    label(rows, ['head masters', 'native sprite, enlarged', 'detailed mesh', 'game mesh, LOD0'], OUTD / 'a2_head.png')
def figure():
    rows = [[], [], []]; x = full(c, 'stand', 0); K = Skin(); hi = preview.scene(K, True); az = (0, -45, -90, 180); S = 5; w, h = 640, 190 * S; mpp = 1.83 / 183      # metres a sprite pixel
    top = x[0][:, 2].max()
    for i, a in zip((0, 1, 2, 4), az):
        im = Image.open(M / f'references_native/m218aa{i}.png').convert('RGBA'); q = np.asarray(im)[..., 3]; ys, xs = np.nonzero(q > 40); k = ys.max() - ys.min() + 1; cx = (xs[ys < ys.min() + 60].min() + xs[ys < ys.min() + 60].max()) // 2; f = 185 * S / k; o = Image.new('RGBA', (w, h), (*BG, 255)); j = im.crop((0, ys.min(), 256, ys.max() + 1)); j = j.resize((round(256 * f), round(k * f)), 0); o.alpha_composite(j, (max(0, round(w / 2 - cx * f)), 2 * S), (max(0, round(cx * f - w / 2)), 0)); rows[0].append(np.asarray(o.convert('RGB')) / 255.)
        size = top / 185 * 190; at = (0, 0, top + 2 / 185 * top - size / 2); rows[1].append(fast.draw(*x, a, 0, at, size, h, 2)[:, (h - w) // 2:(h + w) // 2]); size_ = hi[0][:, 2].max() / 185 * 190; rows[2].append(fast.draw(hi[0], hi[1], hi[2], a, 0, (0, 0, size_ * 188 / 190 - size_ / 2), size_, h, 2, N=hi[3])[:, (h - w) // 2:(h + w) // 2])
    label(rows, ['native sprite, whole pixels', 'game mesh, first frame of the stand, same height', 'detailed mesh, bind pose'], OUTD / 'a2_figure.png')
def gear2():
    K, lo = bind(); hi = preview.scene(K, True); x = full(c, 'stand', 0); shots = ((180, 5, (.03, .09, 1.36), .48), (130, 5, (.03, .09, 1.36), .48), (0, 0, (.06, -.05, 1.42), .34), (-70, 0, (-.15, 0, 1.0), .34), (-25, 0, (-.08, -.05, 1.0), .40)); d = lambda s, q: fast.draw(s[0], s[1], s[2], q[0], q[1], q[2], q[3], 640, 2, **({'N': s[3]} if len(s) > 3 else {}))
    label([[d(hi, q) for q in shots], [d(lo, q) for q in shots], [d(x, q) for q in shots]], ['detailed mesh', 'game mesh, bind pose', 'game mesh, stand'], OUTD / 'a2_gear.png')
def fall():
    fr = [11, 13, 15, 17, 19, 21, 23, 26, 30, 45]; X = [full(c, 'death', f) for f in fr]; at = [tuple(c['death|p'][f][0] + [0, -.1, .05]) for f in fr]; label([[fast.draw(*x, a, e, p, s, 460, 2) for x, p in zip(X, at)] for a, e, s in ((0, -8, 1.2), (0, 12, 1.2), (90, 4, 1.5))], [f'Death, frames {fr}: low front camera', 'front, a little above', 'from his left'], OUTD / 'a2_fall.png')
if __name__ == '__main__':
    from multiprocessing import Process
    ps = [Process(target=globals()[k]) for k in (sys.argv[1].split(',') if len(sys.argv) > 1 else 'head2,figure,gear2,fall'.split(','))]; [q.start() for q in ps]; [q.join() for q in ps]; sys.exit(any(q.exitcode for q in ps))
