"""xor.py <char> <out.png> <level> <ref tag:lod> <tag:lod>...: outline differences against the reference, enlarged: red missing, blue extra; and the share of each"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
char, out, l, ref, *tags = sys.argv[1:]; l = int(l); D = Path(CH[char]['dir']) / 'work/reduce/film'; px, pd = {1: (550, 825), 2: (220, 330), 3: (88, 132)}[l]; V = CH[char]['views']; Z = {1: 1, 2: 3, 3: 6}[l]
def m(t, v): t, k = t.split(':'); a = np.asarray(Image.open(D / t / f'{v}_{pd if V[v][3] else px}_L{k}_m.png').convert('RGB')).astype(float); z = a.reshape(-1, 3); z = z[z.max(1) > 0]; return (np.abs(a - np.median(np.r_[z[:3000], z[-3000:]], 0)).max(2) > 12) & (a.max(2) > 0)
R = {v: m(ref, v) for v in V if not v[0] in 'bc'}; rows = []
for t in tags:
    r = []; s = []
    for v, a in R.items(): b = m(t, v); s.append((100 * (a & ~b).sum() / a.sum(), 100 * (b & ~a).sum() / a.sum())); q = np.full((*a.shape, 3), 20, 'u1'); q[a & b] = 110; q[a & ~b] = (255, 60, 50); q[b & ~a] = (70, 130, 255); u = np.argwhere(a | b); c = (u.min(0) + u.max(0)) // 2; h = int(px * .42); q = np.pad(q, ((h, h), (h, h), (0, 0))); q = q[c[0]:c[0] + 2 * h, c[1]:c[1] + 2 * h]; r.append(np.repeat(np.repeat(q, Z, 0), Z, 1))
    rows.append(np.hstack(r)); print(t, 'missing %.1f extra %.1f' % tuple(np.mean(s, 0)))
Image.fromarray(np.vstack(rows)).save(out)
