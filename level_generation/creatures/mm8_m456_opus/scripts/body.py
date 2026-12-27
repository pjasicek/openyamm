"""Step 1a: the man under the clothes: MakeHuman base body with his build and face, posed like the masters, hands open and relaxed. Writes work/body.npz (v, f, W, bone names) and work/body_joints.json."""
from mh import *
T = json.loads((P / 'scripts/shape.json').read_text()); FT = json.loads((P / 'scripts/face_targets.json').read_text()); z = np.load(W / 'neutral.npz'); V = z['v'].copy()
for n, w in {**T['targets'], **FT['targets']}.items(): V += w * both(n, len(V))
h = Human(V, z['f'])
for s, k in (('.L', 1), ('.R', -1)):
    ua, fa, lg = (math.radians(T['pose'][x]) for x in ('upper', 'lower', 'leg'))
    h.aim('upperarm01' + s, 'lowerarm01' + s, (k * math.sin(ua), .02, -math.cos(ua))); h.aim('lowerarm01' + s, 'wrist' + s, (k * math.sin(fa), -.16, -math.cos(fa)))
    h.aim('upperleg01' + s, 'lowerleg01' + s, (k * math.sin(lg), -.02, -math.cos(lg))); h.aim('lowerleg01' + s, 'foot' + s, (k * math.sin(lg * .8), .045, -math.cos(lg * .8))); h.aim('wrist' + s, 'finger3-1' + s, (k * math.sin(fa * .9), -.14, -math.cos(fa * .9)))
    w = h.head('wrist' + s); K = {f: h.head(f'finger{f}-1' + s) for f in range(2, 6)}; al = unit(np.mean(list(K.values()), 0) - w); ax = K[2] - K[5]; ax = unit(ax - al * (ax @ al)); pn = np.cross(al, ax); th = h.tail('finger1-3' + s); pn *= np.sign(pn @ (th - w)) or 1; sg = 1 if np.cross(ax, al) @ pn > 0 else -1
    for f, c in {2: (10, 12, 8), 3: (14, 14, 9), 4: (18, 16, 10), 5: (20, 18, 10)}.items():
        for j, d in zip((1, 2, 3), c): h.turn(f'finger{f}-{j}' + s, rot(ax, math.radians(d * sg)))
X = h.skin()[:NB]; F = z['f'][(z['f'] < NB).all(1)]; W_ = h.W[:NB]; J = {n: [h.head(n), h.tail(n)] for n in h.names}; lo = X[:, 2].min(); K = (T['crown'] - T['sole']) / (X[:, 2].max() - lo); f = lambda a: np.array([a[0] * K, a[1] * K, (a[2] - lo) * K + T['sole']]); X = np.c_[X[:, :2] * K, (X[:, 2] - lo) * K + T['sole']]; H = FT['head']; c = np.array(H['centre'])
def sink(q):                                               # the head sits low between the shoulders and is pushed forward; the chin goes with it, only the neck gets shorter
    x, y, z = q.T; e = z + .085 * ss(-.078, -.108, y) * ss(1.432, 1.458, z); return q + np.outer(ss(1.418, 1.530, e) * (np.abs(x) < .13), [0, -.030, -.038])
def head_(q): q = np.reshape(q, (-1, 3)).astype(float); t = (ss(c[2] - .005, c[2] + .05, q[:, 2]) * (np.abs(q[:, 0]) < .13))[:, None]; return sink(q + t * ((H['scale'] - 1) * (q - c) + [0, 0, H['shift']]))
X = head_(X); J = {n: [head_(f(a))[0].tolist(), head_(f(b))[0].tolist()] for n, (a, b) in J.items()}; (W / 'body_joints.json').write_text(json.dumps(J)); np.savez_compressed(W / 'body.npz', v=X, f=F, w=W_, names=np.array(h.names)); print('BODY', X.min(0).round(3), X.max(0).round(3), 'scale', round(K, 3))
for n in ('head', 'neck01', 'eye.L', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-1.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'toe2-1.L', 'spine05', 'spine04', 'spine02'): print(n, np.round(J[n][0], 3))
if '--pic' in sys.argv:
    import shot; m = [(X, F, 'body')]; shot.save(shot.hcat([shot.small(shot.view(m, shot.DIR[d], h=1800)) for d in ('front', 'left', 'back')]), W / 'tmp/body.png'); e = J['eye.L'][0]; shot.save(shot.hcat([shot.small(shot.view(m, shot.DIR[d], center=(0, -.05, e[2] - .02), wide=.26, h=1600)) for d in ('front', 'q', 'left')]), W / 'tmp/body_head.png')
