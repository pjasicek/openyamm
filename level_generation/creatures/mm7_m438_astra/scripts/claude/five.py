"""five.py <out.jpg>: native standing sprite (upper row) and game mesh (lower row), five views at equal height."""
from strip import *
from scipy import ndimage
S_ = Image.open(P / 'review/lead_native/stand.png').convert('RGB'); A = np.asarray(S_).astype(int); bg = A[A.shape[0] // 2, 2]; m = np.abs(A - bg).sum(2) > 18; m[:20] = False; l, n = ndimage.label(ndimage.binary_closing(m, iterations=2)); ob = sorted([o for o in ndimage.find_objects(l) if o[0].stop - o[0].start > .8 * A.shape[0]], key=lambda o: o[1].start)
t, M, Sw = mats(G('', P / 'export/mm7_m438.glb'), 'Standing'); ms = posed(M[0], Sw[0]); H = 860; W_ = 620; im = Image.new('RGB', (W_ * 5, 2 * (H + 20)), (96, 104, 112)); print(len(ob), 'sprite views')
for i, (o, az) in enumerate(zip(ob, (0, -45, -90, -135, 180))):
    c = S_.crop((o[1].start, o[0].start, o[1].stop, o[0].stop)); c = c.resize((round(c.width * H / c.height), H), 3); im.paste(c, (W_ * i + (W_ - c.width) // 2, 10)); q = one(ms, az, 0, (0, 0, 880), 1900, 1000, 900); a = np.asarray(q).astype(int); k = np.abs(a - a[2, 2]).sum(2) > 24; l2, _ = ndimage.label(k); k = l2 == np.bincount(l2[k]).argmax(); y = np.flatnonzero(k.any(1)); x = np.flatnonzero(k.any(0)); q = q.crop((x[0], y[0], x[-1] + 1, y[-1] + 1)); q = q.resize((round(q.width * H / q.height), H), 1); im.paste(q, (W_ * i + (W_ - q.width) // 2, H + 30))
im.save(sys.argv[1], quality=90)
