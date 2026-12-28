"""thickness.py <out.png>: limbs of the game mesh against the native standing sprite, front and side at equal height. Widths are horizontal runs of the outline in % of the body height, read at the same height on both."""
from strip import *
from scipy import ndimage
S_ = Image.open(P / 'review/lead_native/stand.png').convert('RGB'); A = np.asarray(S_).astype(int); bg = A[A.shape[0] // 2, 2]; mk = np.abs(A - bg).sum(2) > 18; mk[:int(A.shape[0] * .022)] &= False
lab, n = ndimage.label(ndimage.binary_closing(mk, iterations=2)); ob = 0; big = np.bincount(lab.ravel()); lab = np.where(big[lab] > 400, lab, 0); ob = [(o, i + 1) for i, o in enumerate(ndimage.find_objects(lab)) if o[0].stop - o[0].start > .8 * A.shape[0]]; ob.sort(key=lambda t: t[0][1].start); H = 1000
def norm(m, im):
    r = np.flatnonzero(m.any(1)); c = np.flatnonzero(m.any(0)); y0, y1, x0, x1 = r[0], r[-1] + 1, c[0], c[-1] + 1; w = round((x1 - x0) * H / (y1 - y0)); f = lambda a, q: np.asarray(Image.fromarray(a[y0:y1, x0:x1]).resize((w, H), q)); return f(m.astype('u1') * 255, 0) > 127, f(im.astype('u1'), 1)
t, M, Sw = mats(G('', P / 'export/mm7_m438.glb'), 'Standing'); ms = posed(M[0], Sw[0]); K_ = {}; pics = []
for name, k, az in (('front', 0, 0), ('side', 2, -90), ('back', 4, 180)):
    o, i = ob[k]; z_ = (lab == i)[o]; h_, _ = ndimage.label(~z_); c_ = np.bincount(h_.ravel()); z_ = z_ | ((c_[h_] < 150) & (h_ > 0)); sm, si = norm(z_, A[o]); im = np.asarray(one(ms, az, 0, (0, 0, 880), 1900, 1000, 900)).astype(int); m = np.abs(im - im[2, 2]).sum(2) > 24; l2, _ = ndimage.label(m); m = l2 == np.bincount(l2[m]).argmax(); mm, mi = norm(m, im); K_[name] = (sm, mm); pics += [si, mi]
    ov = np.full((H, max(sm.shape[1], mm.shape[1]) + 200, 3), 40, 'u1'); cx = lambda q: int(np.flatnonzero(q[130:170].any(0)).mean()); a = 100 + max(cx(sm), cx(mm))
    for q, col in ((sm, 0), (mm, 1)): x = a - cx(q); x0 = max(0, x); s = q[:, x0 - x:x0 - x + ov.shape[1] - x0]; ov[:, x0:x0 + s.shape[1], col][s] = 210
    pics.append(ov)
def across(m, a, b):
    """Outline width through the middle of a-b, square to it (points in the picture, x from the figure's own trunk axis)."""
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]]); w = []
    for t in np.linspace(.25, .75, 9):
        p = a + (b - a) * t; s_ = np.arange(-160, 160.5, .5); q = p + s_[:, None] * n; ix = np.round(q).astype(int); ok = (ix >= 0).all(1) & (ix[:, 0] < m.shape[1]) & (ix[:, 1] < m.shape[0]); h = np.zeros(len(s_), bool); h[ok] = m[ix[ok, 1], ix[ok, 0]]; c = 320
        if not h[c]: c = c + min(np.flatnonzero(h) - c, key=abs) if h.any() else c
        i = c
        while i > 0 and h[i]: i -= 1
        j = c
        while j < len(h) - 1 and h[j]: j += 1
        w.append((j - i) * .5)
    return np.median(w)
if __name__ == '__main__' and len(sys.argv) > 2:
    import json; L_ = json.load(open(sys.argv[2])); print('limb                      sprite  model  difference   (0.1 % of the height)')
    for name, view, sa, sb, ma, mb in L_: x, y = across(K_[view][0], sa, sb), across(K_[view][1], ma, mb); print(f'{name:18s} {view:6s} {x:6.0f} {y:6.0f} {100 * (y / x - 1):+6.0f} %')

W_ = sum(p.shape[1] + 8 for p in pics); im = Image.new('RGB', (W_, H), (60, 66, 74)); x = 0
for p in pics: im.paste(Image.fromarray(p), (x, 0)); x += p.shape[1] + 8
im.save(sys.argv[1]); print(im.size)

x = 0; g = Image.new('RGB', (W_, H), (60, 66, 74)); d = ImageDraw.Draw(g)
for k, p in enumerate(pics):
    if k % 3 == 2: continue
    q = Image.fromarray(p); e = ImageDraw.Draw(q); [e.line([(0, y), (q.width, y)], fill=(255, 255, 0) if y % 100 == 0 else (120, 120, 60)) for y in range(0, 1000, 50)]; [e.line([(v, 0), (v, 1000)], fill=(0, 255, 255) if v % 100 == 0 else (50, 110, 110)) for v in range(0, q.width, 50)]; g.paste(q, (x, 0)); x += q.width + 8
g.crop((0, 0, x, H)).save(sys.argv[1].replace('.png', '_grid.png'))
