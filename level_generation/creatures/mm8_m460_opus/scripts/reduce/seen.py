"""seen.py <glb> <out.npz> [step=1]: how much of each LOD0 triangle is ever seen: pixels of 4 mm over every frame of every clip, 16 sides, heights el=-12,8,35,65 degrees, px=.004, as the game draws (front faces only). tot = all pixels, frames = pictures it shows in, most = largest patch in one picture. Order: Body's triangles, then Head's."""
import sys; argv = sys.argv; OUT = argv[2]; sys.argv = [argv[0], argv[1], 'levels=1', *argv[3:]]
import specks as K; import numpy as np, multiprocessing; K.PX = float(K.o.get("px", .004)); EL = [float(x) for x in K.o.get("el", "-12,8,35,65").split(",")]; m = K.M[0]; n = len(m[3])
def one(j):
    c, f, S = j; Y = K.skin(m, S) @ K.CV; lo, hi = Y.min(0), Y.max(0); at = (lo + hi) / 2; R = int(np.linalg.norm(hi - lo) / K.PX) + 12; t, fr, mx = np.zeros(n, int), np.zeros(n, int), np.zeros(n, int)
    for el in EL:
        for az in np.arange(0, 360, 22.5): i = K.ids(Y, m[3], *K.view_axes(az, el), at, R); b = np.bincount(i[i >= 0], minlength=n); t += b; fr += b > 0; mx = np.maximum(mx, b)
    return t, fr, mx
if __name__ == '__main__':
    J = [(a['name'], f, S) for a in K.g.d['animations'] for f, S in K.frames(a['name'])]; T = [np.zeros(n, int) for _ in range(3)]
    with multiprocessing.get_context('fork').Pool(6) as p:
        for a, b, c in p.imap_unordered(one, J, chunksize=2): T[0] += a; T[1] += b; T[2] = np.maximum(T[2], c)
    np.savez_compressed(OUT, tot=T[0], frames=T[1], most=T[2], part=m[4], pictures=len(J) * 16 * len(EL))
    print('frames', len(J), 'triangles', n)
    for k in sorted(set(m[4])): q = m[4] == k; print(f'{k:11s} {q.sum():6d} never seen {(q & (T[2] == 0)).sum():5d}, seen in under 0.1 % of the pictures {(q & (T[1] < .001 * len(J) * 16 * len(EL))).sum():5d}, never over 2 px {(q & (T[2] <= 2)).sum():5d}')
