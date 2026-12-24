"""farface.py [out.png] [clip:frame]: head and chest of LOD0 to LOD3 enlarged: top row texture (tier B, soft light), bottom row part ids. Columns: LOD0..3 front, then LOD0..3 from 35 degrees."""
import sys; import numpy as np, fast; from PIL import Image; from pose import Fig
P = fast.H_.parent; G = Fig(); a = sys.argv[1:]; out = a[0] if a else str(P / 'review/farface.png'); clip, fr = (a[1].split(':') if len(a) > 1 else ('Standing', '0')); fr = int(fr); R = 480; W = .46
A = G.c[clip + '|R'][fr] @ G.B.transpose(0, 2, 1); t = G.c[clip + '|p'][fr] - np.einsum('jab,jb->ja', A, G.p0); at = np.array([0, -.09, 1.50]) + G.joint(clip, 'B_Head')[fr] - G.joint('Standing', 'B_Head')[0]; img = lambda f: np.asarray(Image.open(f).convert('RGB'), 'f4')
def lod(l):
    if l == 0:
        q = [np.load(P / f'work/geo_{s}.npz') for s in ('Body', 'Head')]; n = len(q[0]['f']); return G.mesh(clip, fr), np.concatenate([x['ri'] for x in q]), np.concatenate([x['uv'] * [1, -1] + [0, 1] for x in q]), np.concatenate([x['part'] for x in q]), [img(P / 'work/maps/m422_basecolor.png'), img(P / 'work/maps/m422_head_basecolor.png')], np.r_[np.zeros(n, int), np.ones(len(q[1]['f']), int)]
    z = np.load(P / f'work/lod/lod{l}.npz'); X = np.einsum('vj,jab,vb->va', z['W'], A, z['X'], optimize=True) + z['W'] @ t; hd = np.isin(z['part'], [list(G.PT).index(x) for x in ('Skin', 'Eye.L', 'Eye.R', 'Hair', 'Teeth', 'Cavity')]).astype(int)
    return X, z['f'], z['uv'], z['part'], [img(P / 'work/maps/m422_basecolor.png'), img(P / 'work/maps/m422_head_basecolor.png')] if l == 1 else [img(P / f'work/lod/far{l}_basecolor.png')], hd if l == 1 else 0 * hd
rng = np.random.RandomState(4); PC = rng.uniform(.25, 1, (len(G.PT), 3)); nm = {str(x): i for i, x in enumerate(G.PT)}
for n, c in dict(Skin=(.9, .7, .6), Cavity=(1, 0, 0), Teeth=(0, 1, 1), Shirt=(1, 1, 1), Shirt_rim=(.7, .7, 1), Neck_rim=(1, .8, 0), Brooch=(1, .5, 0), Hair=(.3, .3, .3), Top=(.2, .3, 1), Collar=(.6, 0, .2), Front=(.5, .4, 0)).items(): PC[nm[n]] = c
rows = [[], []]
for az in (0, 35):
    for l in range(4):
        X, F, uv, pt, M, mi = lod(l); r, u, d = fast.view_axes(az, 0); q = X - at; s = R / W; S = np.c_[R / 2 + q @ r * s, R / 2 - q @ u * s, -(q @ d)]; T = S[F[:, [0, 2, 1]]].astype('f4').reshape(-1, 9).copy(order='C'); one = np.ones_like(T); c = np.ones((len(F), 3), 'f4'); zb = np.full(R * R, 1e9, 'f4'); im = np.zeros((R * R, 3), 'f4'); ib = np.full(R * R, -1, 'i4'); L = np.ones(9, 'f4'); fast.C.raster(len(F), fast.pf(T), fast.pf(one), fast.pf(c), R, R, fast.pf(zb), fast.pf(im), fast.pi(ib), fast.pf(L), 1)
        k = np.flatnonzero(ib >= 0); i = ib[k]; xy = np.c_[k % R + .5, k // R + .5]; B = S[F[i]][:, :, :2]; e1, e2, e = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0], xy - B[:, 0]; D = e1[:, 0] * e2[:, 1] - e2[:, 0] * e1[:, 1]; b1 = (e[:, 0] * e2[:, 1] - e2[:, 0] * e[:, 1]) / D; b2 = (e1[:, 0] * e[:, 1] - e[:, 0] * e1[:, 1]) / D; w = np.clip(np.c_[1 - b1 - b2, b1, b2], 0, 1); uu = (w[:, :, None] * uv[i]).sum(1); n = np.cross(X[F[i, 1]] - X[F[i, 0]], X[F[i, 2]] - X[F[i, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); sh = .8 + .2 * np.abs(n @ d); o = np.full((R * R, 3), 110.); p = np.full((R * R, 3), 60.)
        for m in range(len(M)): g = mi[i] == m; h_, w_ = M[m].shape[:2]; o[k[g]] = M[m][np.clip((uu[g, 1] * h_).astype(int), 0, h_ - 1), np.clip((uu[g, 0] * w_).astype(int), 0, w_ - 1)]
        p[k] = PC[pt[i]] * 255 * sh[:, None]; rows[0].append(np.clip(o * 1.6, 0, 255).reshape(R, R, 3)); rows[1].append(p.reshape(R, R, 3))
Image.fromarray(np.vstack([np.hstack(x) for x in rows]).astype('u1')).save(out); print('FARFACE', out)
