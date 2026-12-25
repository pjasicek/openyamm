"""Step 1c: game mesh of the head (skin with lids, eye patches): fills lv, lf, lm of the parts Skin, Eye.L, Eye.R. headlow.py [n=<triangles>] ; faces the clothes always hide are cut later (assemble.py)."""
from face_low import *
kv = dict(a.split('=') for a in sys.argv[1:] if '=' in a); d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); cg = cage()
def dens(c):
    c = np.array([abs(c[0]), c[1] - Y0, c[2] - EZ]); g = lambda p, r, k=(1, 1, 1): math.exp(-(np.linalg.norm((c - np.array(p)) * k) / r) ** 2)
    if c[1] < .080 and -.150 < c[2] < .045: return min(.95, .20 + max(.62 * g((.030, .02, 0), .024), .80 * g((.014, .012, .008), .013), .66 * g((.034, .022, .016), .017), .50 * g((.050, .040, -.018), .020), .42 * g((.046, .045, -.055), .024), .45 * g((.034, .035, -.100), .024), .75 * g((0, .012, -.060), .030, (.7, .5, 1)), .60 * g((0, .005, -.030), .024, (.8, .5, 1)), .35 * g((0, .018, -.100), .028, (.6, .5, 1)), .34 * g((.045, .05, -.03), .025)))
    if c[0] > .056 and -.065 < c[2] < .060 and .066 < c[1] < .150: return .66 if c[2] > .015 else .48                      # the ear
    return .04
cid, v, f, m, seam = simplify(cg, int(kv.get('n', 2300)), dens); v, f, m, EY = eyes(cid, v, f, m); s = load('Skin'); s.lv, s.lf, s.lm = v, pad(f), np.array(m, 'U12'); s.save(); np.savez(W / 'headlow.npz', cid=cid, seam=seam)
for k in 'LR': e = load('Eye.' + k); e.lv, e.lf, e.lm = np.array(EY[k][0]), pad(EY[k][1]), np.array(EY[k][2], 'U12'); e.save()
if '--pic' in sys.argv:
    import shot; ms = shot.parts(['Skin', 'Eye.L', 'Eye.R'], True); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.05, EZ - .02), wide=.24, h=1600)) for d in ('front', 'q', 'left')]), W / 'tmp/headlow.png')
