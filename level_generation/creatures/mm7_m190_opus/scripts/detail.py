"""Step 5c: chain mail, too fine for the model: rings of one size on sleeves, shirt and skirt, laid out on the body itself so that they run through every
UV seam. -> work/detail_Body.npz: h (metres), tone (per ring, -1..1), wire (0..1), pit (gap between the rings 0..1), low (soft large stains -1..1)"""
from tex import *
from scipy import ndimage
face, pos, nor = raster('Body'); N = SIZE['Body']; own = face >= 0; pn = np.where(own, names('Body')[np.maximum(face, 0)], ''); h, tone, wire, pit = (np.zeros((N, N), 'f4') for _ in range(4)); PITCH = .0205; JN = [str(x) for x in RIG['names']]; jp = lambda n: RIG['pos'][JN.index(n)]
def around(X, c, rows=None):
    """metres round the section, measured on the mean outline (per height band when rows is given, so that a flared skirt keeps its ring size)"""
    d = X[:, :2] - c; a = np.arctan2(d[:, 0], -d[:, 1]); r = np.linalg.norm(d, axis=1); B = 180; k = ((a + np.pi) / (2 * np.pi) * B).astype(int) % B
    def table(m): t = np.array([np.median(r[m & (k == i)]) if (m & (k == i)).any() else np.nan for i in range(B)]); ok = np.isfinite(t); t = np.interp(np.arange(B), np.flatnonzero(ok), t[ok], period=B); t = np.convolve(np.r_[t[-6:], t, t[:6]], np.ones(13) / 13, 'valid'); d_ = np.hypot(np.diff(np.r_[t, t[0]]), t * 2 * np.pi / B); s = np.r_[0, np.cumsum(d_)]; return s
    s = table(np.ones(len(X), bool)); return np.interp((a + np.pi) / (2 * np.pi) * B, np.arange(B + 1), s / s[-1]), s[-1]
def rings(u, v, seed):
    """u round, v down, in pitches; staggered rows, every ring leans the same way and lies on the row above, so each shows its round hole. (Four in one, with rows leaning in turn, read as a knitted zigzag in the game.)"""
    R, W, ROW = .43, .115, .58; best = np.full(len(u), -9.); t_ = np.zeros(len(u)); pr = np.zeros(len(u)); j0 = np.round(v / ROW)
    for dj in (-1, 0, 1):
        j = j0 + dj; off = .5 * (j % 2); i0 = np.round(u - off)
        for di in (-1, 0, 1):
            i = i0 + di; x = u - i - off; y = v - j * ROW; d = np.abs(np.hypot(x, y) - R) / W; lean = -y / R; z = np.where(d < 1, np.sqrt(np.clip(1 - d * d, 0, 1)) + .8 * lean, -9); up = z > best; best = np.where(up, z, best); q = np.sin(i * 12.9898 + j * 78.233 + seed) * 43758.5453; t_ = np.where(up, (q - np.floor(q)) * 2 - 1, t_); pr = np.where(up, np.sqrt(np.clip(1 - d * d, 0, 1)) + .18 * lean, pr)
    on = best > -8; return np.where(on, (best + .9) * W * PITCH, 0), np.where(on, t_, 0), np.where(on, np.clip(pr, 0, 1), 0), ~on
def lay(m, u, v, seed): a, b, c, d = rings(u, v, seed); h[m], tone[m], wire[m], pit[m] = a, b, c, d
m = pn == 'Mailskirt'; X = pos[m]; s, L = around(X, np.array([0, X[:, 1].mean()])); print('skirt round', round(L, 2)); lay(m, s * np.round(L / PITCH), (1.2 - X[:, 2]) / PITCH * 1.06, 1)
m = pn == 'Mail'; X = pos[m]; Y = X * [1, 1, 1]; Y[:, 0] = np.abs(Y[:, 0]); sh, el = jp('B_L_UpperArm'), jp('B_L_Forearm'); ax = (el - sh) / np.linalg.norm(el - sh); t = (Y - sh) @ ax; r = np.linalg.norm(Y - sh - np.outer(t, ax), axis=1); arm = (t > .01) & (r < .125) & (Y[:, 0] > .175 + .25 * np.maximum(.93 - Y[:, 2], 0)); print('sleeve texels', arm.sum(), 'of', len(X), 'radius', np.percentile(r[arm], [5, 50, 95]).round(3))
f = np.cross(ax, [0, 1, 0]); f /= np.linalg.norm(f); g_ = np.cross(ax, f); rr = Y - sh; full = np.zeros((len(X), 4)); s, L = around(np.c_[(rr @ f)[arm], (rr @ g_)[arm]], np.zeros(2)); print('sleeve round', round(L, 2)); UA = np.c_[s * np.round(L / PITCH), t[arm] / PITCH]; s, L = around(X[~arm], np.array([0, X[~arm][:, 1].mean()])); UT = np.c_[s * np.round(L / PITCH), (1.2 - X[~arm][:, 2]) / PITCH]
U = np.zeros((5, len(X), 2)); U[0][arm], U[1] = UA, np.nan; U[1][~arm] = UT; U[0][~arm] = np.nan; U[2] = X[:, [0, 1]] / PITCH; U[3] = np.c_[X[:, 0], 1.2 - X[:, 2]] / PITCH; U[4] = np.c_[X[:, 1], 1.2 - X[:, 2]] / PITCH      # round the arm, round the trunk, from above, from the front, from the side
fid = face[m]; order = np.argsort(fid); cut = np.flatnonzero(np.diff(fid[order])) + 1; n_ = [0] * 5; out = [np.zeros(len(X)) for _ in range(4)]; pick = np.zeros(len(X), int)
for g_i in np.split(order, cut):                          # every face takes the layout that stretches it least; the round ones first, so the rows run on
    best = (9, 2); Q = X[g_i] - X[g_i].mean(0); e = np.linalg.svd(Q, full_matrices=False)[2][:2] if len(g_i) > 8 else None
    for k in range(5):
        if e is None or np.isnan(U[k][g_i]).any(): continue
        J = np.linalg.lstsq(Q @ e.T, (U[k][g_i] - U[k][g_i].mean(0)) * PITCH, rcond=None)[0]; sv = np.linalg.svd(J, compute_uv=False); sc = np.abs(np.log(np.maximum(sv, 1e-3))).max() + (0 if k < 2 else .35)
        if sc < best[0]: best = (sc, k)
    pick[g_i] = best[1]; n_[best[1]] += 1
print('faces round arm, trunk, from above, front, side:', n_)
for k in range(5):
    q = pick == k; c_ = rings(U[k][q, 0], U[k][q, 1], k + 2)
    for i in range(4): out[i][q] = c_[i]
for c, q in enumerate((h, tone, wire, pit)): q[m] = out[c]
def noise(p, cell, seed):                                  # smooth noise in space, the same across seams
    g = np.random.default_rng(seed).standard_normal((40, 40, 40)).astype('f4'); return ndimage.map_coordinates(g, ((p / cell) % 40).T, order=1, mode='wrap')
low = np.zeros((N, N), 'f4'); low[own] = (noise(pos[own] + 3, .09, 1) + .7 * noise(pos[own] + 3, .035, 2)) / 1.2
np.savez(P / 'work/detail_Body.npz', h=h, tone=tone, wire=wire, pit=pit, low=low)
from PIL import Image
Image.fromarray((np.clip(wire, 0, 1) * 255).astype('u1')).save(P / 'work/detail_wire.png'); print('DETAIL', {k: round(float(np.abs(x).max()), 4) for k, x in dict(h=h, wire=wire).items()})
