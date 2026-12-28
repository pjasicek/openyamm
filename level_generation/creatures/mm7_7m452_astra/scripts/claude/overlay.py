"""overlay.py <rig.npz> <bill.npz> <clips.npz> <out.png>: model in Standing 0 beside every native standing view at equal scale (crown to sole),
with the outline of the sprite drawn on the model. Prints nothing but the picture path."""
from kit import *
from PIL import Image, ImageDraw
a = sys.argv[1:]; body, bill, cl = Rig(a[0]), Rig(a[1]), clips(a[2]); r, p = [x[0] for x in cl['Standing']]; N = P.parent / 'mm7_7m452/native'
v, b = body.skin(r, p), bill.v @ r[bill.i['Sword']].T + p[bill.i['Sword']]; f = np.vstack([body.f, bill.f + len(v)]); col = np.vstack([colours(body), colours(bill)]); V = np.vstack([v, b]); H = 1150; cells = []
skin = np.isin(body.tag, ['Skin']); crown = V[body.f[skin].ravel(), 2].max()
def sprite(n):
    im = Image.open(N / f'{n}.png').convert('RGBA'); x = np.array(im); m = x[..., 3] > 0
    if m.all(): m = (x[..., :3] != x[0, 0, :3]).any(-1)
    ys, xs = np.nonzero(m); return x[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
if __name__ == '__main__':
    for n, az in [('7m452sa0', 0), ('7m452sa1', -45), ('7m452sa2', -90), ('7m452sa3', -135), ('7m452sa4', 180)]:
        x, m = sprite(n); green = (x[..., 1].astype(int) > x[..., 0] + 8) & (x[..., 1].astype(int) > x[..., 2] + 25) & m; top = np.nonzero(green.sum(1) > 4)[0][0]; h = len(x); k = crown / (h - top)      # metres per pixel
        size = 2.1; im = fast.draw(V, f, col, az, 0, [0, 0, size / 2 - .08], size, H, 1); pic = Image.fromarray((im * 255).astype('u1')); ppm = H / size; S = Image.fromarray(x).resize((int(x.shape[1] * k * ppm), int(h * k * ppm)), Image.NEAREST); M = np.array(Image.fromarray((m * 255).astype('u1')).resize(S.size, Image.BICUBIC)) > 127
        belt = (x[..., 0].astype(int) > x[..., 2] + 60) & (x[..., 1].astype(int) > x[..., 2] + 40) & m & ~green; rows = np.arange(h); foot = np.nonzero(m[int(h * .97):].any(0))[0]; q = body.tag
        fv = body.f[np.isin(q, ['Sole','SoleL','SoleR'])].ravel(); rr = fast.view_axes(az, 0)[0]; fx = (v[fv] @ rr); cx = (fx.min() + fx.max()) / 2; ox = int(H / 2 + cx * ppm - (foot.min() + foot.max() + 1) / 2 * k * ppm); oy = int(H - .08 * ppm - S.size[1]); base = Image.new('RGB', (H, H), (90, 90, 90)); base.paste(S, (ox, oy), Image.fromarray((M * 255).astype('u1')))
        e = np.zeros((H, H), bool); full = np.zeros((H, H), bool); yy, xx = np.nonzero(M); ok = (yy + oy >= 0) & (yy + oy < H) & (xx + ox >= 0) & (xx + ox < H); full[(yy + oy)[ok], (xx + ox)[ok]] = 1; e = full & ~(np.roll(full, 2, 0) & np.roll(full, -2, 0) & np.roll(full, 2, 1) & np.roll(full, -2, 1)); y = np.array(pic); y[e] = (255, 230, 0); cells.append(np.concatenate([np.array(base)[:, 200:950], y[:, 200:950]], 1))
    w = cells[0].shape[1]; sheet = np.zeros((2 * H, 3 * w, 3), 'u1')
    for i, c in enumerate(cells): sheet[(i // 3) * H:(i // 3 + 1) * H, (i % 3) * w:(i % 3 + 1) * w] = c
    Image.fromarray(sheet).resize((3 * w * 2 // 3, 2 * H * 2 // 3), Image.LANCZOS).save(a[3]); print('PICTURE', a[3], 'metres per pixel', round(k, 5))
