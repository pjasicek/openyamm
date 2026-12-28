"""gaps.py <level> <shape.npz> <out.png> <Clip:frame> ...: LOD0 and the level in false colours from the two worst sides, red where one looks through the level and not through LOD0"""
import sys; lv, f, out, *Q = sys.argv[1:]; sys.argv[1:] = ['1']; import shape as S; from src import *; from PIL import Image
m = dict(np.load(f)); g0, g1 = S.gid(FN), S.gid(m['lab']); st = S.MM[int(lv)] / 2000; pal = np.array([(140, 180, 220), (70, 150, 70), (150, 75, 45), (90, 60, 40), (225, 205, 150), (120, 90, 70), (255, 255, 255)]); rows = []
for q in Q:
    c, fr = q.split(':'); x0, x1 = (np.ascontiguousarray(S.posed(a, b, [(c, int(fr))])[0]) for a, b in ((V, W), (m['v'], m['w']))); o = []
    for d in S.VIEWS:
        p = np.r_[x0, x1] @ d.reshape(3, 3)[1:].T; lo = np.ascontiguousarray(p.min(0) - st); w, h = (np.ptp(p, axis=0) / st + 4).astype(int); a0 = g0[S.idmap(x0, np.ascontiguousarray(FC, np.int32), d, st, lo, w, h)].reshape(h, w); a1 = g1[S.idmap(x1, np.ascontiguousarray(m['f'], np.int32), d, st, lo, w, h)].reshape(h, w); k = S.core(a0 >= 0, 4) & (a1 < 0); i1 = pal[a1].copy(); i1[k] = (255, 0, 0); o.append((int(k.sum()), np.concatenate([pal[a0], i1], 1)[::-1].astype('u1')))
    for n, i in sorted(o, key=lambda z: -z[0])[:2]: p = Image.fromarray(i); p.thumbnail((950, 760)); rows.append(p)
W_ = max(p.width for p in rows) * 2 + 8; o = Image.new('RGB', (W_, sum(max(a.height for a in rows[i:i + 2]) for i in range(0, len(rows), 2)))); y = 0
for i in range(0, len(rows), 2): [o.paste(p, (j * (W_ // 2), y)) for j, p in enumerate(rows[i:i + 2])]; y += max(p.height for p in rows[i:i + 2])
o.save(out)
