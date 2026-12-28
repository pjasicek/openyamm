"""Claude round, head step 3: game mesh of the head from the base mesh's own loops: fills lv, lf, lm of the parts Skin, Eye.L, Eye.R. headlow.py [n=<triangles of the whole cage>] [--pic]
Faces under the cap and inside the collar are cut here."""
from face_low import *
kv = dict(a.split('=') for a in sys.argv[1:] if '=' in a); d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); cg = cage()
def dens(c):
    c = np.array([abs(c[0]), c[1] - Y0, c[2] - EZ]); g = lambda p, r, k=(1, 1, 1): math.exp(-(np.linalg.norm((c - np.array(p)) * k) / r) ** 2)
    if c[2] < -.245 or c[2] > .062: return .0
    if c[1] < .085 and -.175 < c[2] < .045: return min(.95, .24 + max(.62 * g((.032, .02, 0), .026), .75 * g((0, .012, -.077), .030, (.7, .5, 1)), .60 * g((0, .005, -.038), .026, (.8, .5, 1)), .42 * g((0, .018, -.122), .034, (.5, .5, 1)), .36 * g((.048, .05, -.045), .030), .46 * g((.042, .03, -.112), .026, (1, .5, 1)), .55 * g((.034, .016, -.127), .013, (1, .5, 1))))
    if c[0] > .070 and -.065 < c[2] < .030 and .090 < c[1] < .165: return .40                      # the ear
    if c[1] > .150 and -.160 < c[2] < -.070 and abs(c[0]) < .075: return .34      # the rolls of the nape
    return .15 if c[2] > -.21 else .06
cid, v, f, m, seam = simplify(cg, int(kv.get('n', 3040)), dens); v, f, m, EY = eyes(cid, v, f, m); f = pad(f); vz = v[:, 2]; T3 = f[:, :3]; far = np.linalg.norm(v[T3].mean(1)[:, :2], axis=1)
keep = ~(vz[T3] < 1.394).all(1) & ~(vz[T3] > 1.708).all(1); f = f[keep]; m = np.array(m, 'U12')[keep]; used = np.unique(f[f >= 0]); ix = np.full(len(v) + 1, -1); ix[used] = np.arange(len(used)); sk = load('Skin'); sk.lv, sk.lf, sk.lm = v[used], np.where(f >= 0, ix[f], -1), m
t = Tree(sk.v, sk.f); q, i, dd = t.near(sk.lv); print('game skin off the detailed skin, mm: mean', (1000 * dd.mean()).round(2), 'p95', (1000 * np.percentile(dd, 95)).round(2), 'max', (1000 * dd.max()).round(2)); sk.save(); np.savez(W / 'headlow.npz', cid=cid, seam=seam)
for k in 'LR': e = load('Eye.' + k); e.lv, e.lf, e.lm = np.array(EY[k][0]), pad(EY[k][1]), np.array(EY[k][2], 'U12'); e.save()
print('GAME HEAD: skin', len(tris(sk.lf)[0]), 'eyes', sum(len(tris(load('Eye.' + k).lf)[0]) for k in 'LR'))
if '--pic' in sys.argv:
    import shot; ms = shot.parts(['Skin', 'Eye.L', 'Eye.R'], True); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.035, EZ - .055), wide=.33, h=1500, flat=fl)) for d, fl in (('front', 0), ('front', 1), ('q', 0), ('left', 1))]), W / 'tmp/headlow.png')
