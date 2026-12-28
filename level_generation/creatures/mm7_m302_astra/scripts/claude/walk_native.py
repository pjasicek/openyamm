"""walk_native.py <glb> <out.jpg> [clip]: every side frame of the native walk against the best fitting key of our clip (soles on one line, best overlap over key and sideways place): front and back edge per height in mm, ours minus native"""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent / 'tex')]
from texren import *
from stop_b import outline
from PIL import Image
from scipy import ndimage
def frames(f, row):
    a = np.asarray(Image.open(P / 'review/lead_native' / f).convert('RGB')).astype(int); m = np.abs(a - [104, 104, 104]).max(2) > 12; m &= ~((a[..., 0] > 180) & (a[..., 1] > 180) & (a[..., 2] < 90)); g = np.abs(a - [104, 104, 104]).max(2) <= 12; y0, y1 = row; col = g[y0:y1].sum(0) > 0; l, n = ndimage.label(col); o = []
    for i in range(1, n + 1):
        x = np.where(l == i)[0]
        if len(x) < 80: continue
        s = a[y0:y1, x[0]:x[-1] + 1]; q = m[y0:y1, x[0]:x[-1] + 1].copy(); bl = (a[y0:y1, x[0]:x[-1] + 1].max(2) == 0) & True; q[:28, :90] = 0; lab, k = ndimage.label(q); 
        if not k: continue
        q = lab == 1 + np.argmax(ndimage.sum(q, lab, range(1, k + 1))); o.append((s, q))
    return o
if __name__ == '__main__':
    clip = sys.argv[3] if len(sys.argv) > 3 else 'Walking'; W0 = Image.open(P / 'review/lead_native/walk.png').size; fr = frames('walk.png', (484, 966)); hs = [150 * 3]                                              # native 2 stands 150 pixels high, walk.png shows them three times as large; print('frames', len(fr), 'stand heights px', hs)
    g = Tex(Path(sys.argv[1]), 'm302_b1', [(P / 'export/mm7_m302_club_p.glb', 'Sword')]); nc = Tex(Path(sys.argv[1]), 'm302_b1', []); hi = nc.pose(nc.at('Standing', 0))[0][0][:, 1].max(); mm = hi * 1000 / max(hs); H, w = 500, 520; mg = np.array([255., 0, 255]); T = np.arange(0, 1 if clip == 'Walking' else .7, 1 / 24); B = []
    for t in T: im = g.shot(clip, t, cam(-90, 0, (0, H / 2 * mm / 1000, 0), H * mm / 1000), (w, H), bg=mg, ss=1); B.append(np.abs(np.asarray(im.convert('RGB'), 'i4') - mg).max(2) > 6)
    acc = []; cells = []
    for s, q in fr:
        r = np.where(q.any(1))[0]; c = np.where(q.any(0))[0]; s, q = s[r[0]:r[-1] + 1, c[0]:c[-1] + 1], q[r[0]:r[-1] + 1, c[0]:c[-1] + 1]; A = np.zeros((H, w), bool); h_, w_ = q.shape; x0 = (w - w_) // 2; A[H - h_:, x0:x0 + w_] = q; best = (0,)
        for i, b in enumerate(B):
            lo = np.where(b.any(1))[0][-1]; b = np.roll(b, H - 1 - lo, 0)
            for d in range(-90, 91, 3): z = np.roll(b, d, 1); o = (A & z).sum() / (A | z).sum(); best = max(best, (o, i, d, H - 1 - lo), key=lambda e: e[0])
        o, i, d, e = best; b = np.roll(np.roll(B[i], e, 0), d, 1); v = []
        for pc in (91, 88, 85, 82, 79, 76, 73, 70, 67, 64): y = H - 1 - int(pc / 100 * max(hs)); xa, xb = np.where(A[y])[0], np.where(b[y])[0]; v.append((np.nan, np.nan) if not len(xa) or not len(xb) else ((xb.max() - xa.max()) * mm, (xb.min() - xa.min()) * mm))
        acc.append(v); print(f'overlap {100 * o:.0f} key t={T[i]:.2f} front', [int(x[0]) if x[0] == x[0] else None for x in v]); im = np.full((H, w, 3), 200, 'u1'); im[H - h_:, x0:x0 + w_][q] = s[q]; ed = b ^ ndimage.binary_erosion(b, iterations=2); im[ed] = (255, 40, 200); cells.append(label(Image.fromarray(im), f'native {len(cells)} / ours {T[i]:.2f} s {100 * o:.0f} %'))
    a = np.array(acc); print('height       ', [91, 88, 85, 82, 79, 76, 73, 70, 67, 64]); print('front median ', np.nanmedian(a[..., 0], 0).round().astype(int).tolist()); print('back median  ', np.nanmedian(a[..., 1], 0).round().astype(int).tolist()); sheet([cells[:4], cells[4:]], Path(sys.argv[2]))
