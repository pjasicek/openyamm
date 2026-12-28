"""tx_views.py [set ...]: the renders that are painted over: work/paint/<set>_<view>.png, 1254 px, game mesh with the baked normals and occlusion, one flat colour per material."""
from tx_sets import *
FLAT = np.array([[.36, .12, .10], [.62, .54, .40], [.20, .05, .05], [.47, .48, .42], [.70, .62, .46], [.37, .32, .20], [.58, .52, .40], [.12, .05, .04], [.70, .62, .42], [.82, .80, .70]])
_S = {}
def sheet(n):
    if n not in _S:
        size = dict(Body=4096, Head=2048, Club=2048)[n]; s = Sheet(n, size); b = np.load(F2 / f'bake_{n}.npz'); T, B = s.frame(); nw = unit(T * b['nrm'][:, :1] + B * b['nrm'][:, 1:2] + s.n * b['nrm'][:, 2:]); _S[n] = (size, s.image(nw.astype('f4')), s.image(b['mat']), s.image(b['ao']), np.load(F2 / f'uv_{n}.npz'))
    return _S[n]
def render(name, view=None):
    S = SETS[name]; m = mesh(S['sheet']); size, NM, MT, AO, u = sheet(S['sheet']); item = items_of(S, m); L_, span = layout(S, m, item); f = m['f'].astype(int); inv = np.full(len(f), -1); inv[u['fid']] = np.arange(len(u['fid'])); AA = 2; N_ = SIZE * AA; PT.mkdir(exist_ok=True)
    for vn, V in L_.items():
        im = np.full((N_, N_, 3), (.235, .30, .42)); p = np.zeros((len(f), 3, 3)); fr = np.flatnonzero(item >= 0)
        for i in range(len(S['items'])): k = np.flatnonzero(item == i); q = pixels(S, V, span, i, m['v'][f[k]].reshape(-1, 3)).reshape(-1, 3, 3); q[:, :, :2] *= AA; p[k] = q
        ids, bc, z = raster(p[fr].reshape(-1, 3), np.arange(3 * len(fr)).reshape(-1, 3), N_); y, x = np.nonzero(ids >= 0); t = fr[ids[y, x]]; b = bc[y, x]; ok = inv[t] >= 0; uv = np.einsum('ij,ijk->ik', b, u['uv'][inv[t]]) * size; c = np.clip(uv.astype(int), 0, size - 1); n = NM[c[:, 1], c[:, 0]].astype(float); mt = MT[c[:, 1], c[:, 0]]; ao = AO[c[:, 1], c[:, 0]]
        Rm = np.stack([a['R'] for a in S['items']])[item[t]]; n = np.einsum('ijk,ik->ij', Rm, n) @ V['B']; key = np.maximum(0, n @ unit(np.array([-.45, .62, -.65]))); fill = np.maximum(0, n @ unit(np.array([.75, .1, -.55]))); li = (.34 + .72 * key + .22 * fill) * (.35 + .65 * ao); im[y, x] = FLAT[mt] ** 2.2 * li[:, None]; im[ids < 0] = np.array([.235, .30, .42]) ** 2.2
        im = im.reshape(SIZE, AA, SIZE, AA, 3).mean((1, 3)); Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(PT / f'{name}_{vn}.png')
    print(name, len(L_), 'views', round(SIZE / span / 1000, 2), 'px per mm', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or SETS: render(n)
    a = [x for n in (sys.argv[1:] or SETS) for x in (PT / f'{n}_{v}.png' for v in SETS[n]['views'])]; c = 8; r = -(-len(a) // c); im = Image.new('RGB', (c * 300, r * 300)); [im.paste(Image.open(x).resize((300, 300), Image.LANCZOS), (i % c * 300, i // c * 300)) for i, x in enumerate(a)]; im.save(PT / 'all_inputs.jpg', quality=90); print(len(a), 'pictures')
