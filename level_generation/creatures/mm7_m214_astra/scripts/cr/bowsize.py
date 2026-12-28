"""Bow and trunk against the native bitmaps. Bow: the two tips read off the silhouette in views where both stand free; model: tips of the bow mesh projected the same way (1 px = 8.48 mm)."""
from view import *
from PIL import Image
S = 1.7476 / 206; N = P.parent / 'mm7_m214/native'; M = Model(face=False); c = np.load(P / 'work/cr/clips.npz')
al = lambda k: np.array(Image.open(N / f'm214{k}.png').convert('RGBA'))[..., 3] > 0
def ext(k, x0=0, x1=256, y0=0, y1=256):
    a = al(k).copy(); m = np.zeros_like(a); m[y0:y1, x0:x1] = True; y, x = np.where(a & m); return x, y
def far(x, y):   # farthest pair of silhouette pixels in the window
    p = np.c_[x, y].astype(float); d = p[np.argsort(p @ [1, .5])]; best = (0, None)
    q = np.array([p[np.argmax(p @ [np.cos(t), np.sin(t)])] for t in np.linspace(0, 2 * np.pi, 72, endpoint=False)]); D = np.linalg.norm(q[:, None] - q[None], axis=2); i = np.unravel_index(D.argmax(), D.shape); return q[i[0]], q[i[1]], D.max()
bw = np.flatnonzero(np.isin(M.p, ['Bow'])); b0 = M.v[bw]; ax = np.linalg.svd(b0 - b0.mean(0), full_matrices=False)[2][0]; t = (b0 - b0.mean(0)) @ ax; T0, T1 = bw[t.argmin()], bw[t.argmax()]; print('model bow tip to tip mm', round(1000 * np.linalg.norm(M.v[T0] - M.v[T1])))
print('sprite: longest line in windows that hold only the bow and what is thinner than it')
for k, w in {'sa2': (0, 256, 60, 180), 'sa3': (0, 256, 60, 200), 'wc2': (0, 256, 90, 190), 'wd2': (0, 256, 90, 190), 'we2': (0, 256, 90, 190), 'wa2': (0, 256, 90, 190), 'ah2': (150, 256, 0, 256), 'na2': (165, 256, 0, 256), 'nb2': (150, 256, 0, 256), 'af2': (150, 256, 0, 256), 'ag2': (150, 256, 0, 256)}.items():
    x, y = ext(k, *w); a, b, d = far(x, y); 
    if a[0] > b[0]: a, b = b, a
    print(f'  {k}: {a} {b}  {d * S * 1000:.0f} mm, angle {np.degrees(np.arctan2(a[1] - b[1], b[0] - a[0])):.0f}')
A = {0: 0, 1: -45, 2: -90, 3: -135, 4: 180}
def tips(clip, f, view):
    v, _ = M.pose(c[clip + '|R'][f], c[clip + '|p'][f]); az = np.radians(A[view]); right = np.array([np.cos(az), np.sin(az), 0]); q = v[[T0, T1]]; u = np.c_[q @ right, q[:, 2]]; u = u[np.argsort(u[:, 0])]; d = u[1] - u[0]; return 1000 * np.hypot(*d), np.degrees(np.arctan2(d[1], d[0]))
for clip in ('Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Fidget'):
    n = len(c[clip + '|R']); print(clip, 'side view:', [(f, round(tips(clip, f, 2)[0]), round(tips(clip, f, 2)[1])) for f in np.unique(np.linspace(0, n - 1, 9).astype(int))]); print('   front view:', [(f, round(tips(clip, f, 0)[0]), round(tips(clip, f, 0)[1])) for f in np.unique(np.linspace(0, n - 1, 9).astype(int))])
