"""Claude round, step 2: torn flesh as one organic form instead of toothed rings and equal strips. Limbs are chains of balls with a radius (muscle bellies, hanging shreds, clots) in a
signed distance field, joined softly, given fibres that run along each chain, and turned into a surface. Run with claude_shared/partuv_venv/bin/python (libigl). Writes work/c/<name>_raw.npz (mm, bind; arm parts unposed)."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
import igl
# materials: 0 flesh, 1 tendon, 2 clot, 3 skin flap
def field(p, ch, k):
    """Distance to one chain (points x,y,z,r) and the position along it."""
    q = np.asarray(ch, float); best = np.full(len(p), 1e9); s = np.zeros(len(p)); R = np.zeros(len(p)); L = 0
    for a, b in zip(q[:-1], q[1:]):
        d = b[:3] - a[:3]; l = np.linalg.norm(d); t = np.clip((p - a[:3]) @ d / (l * l), 0, 1); r = a[3] + (b[3] - a[3]) * t; e = np.linalg.norm(p - a[:3] - t[:, None] * d, axis=1) - r; m = e < best; best[m] = e[m]; s[m] = L + t[m] * l; R[m] = r[m]; L += l
    return best, R
def build(name, chains, step, axis, fibre=1.3, lump=2.2, seed=5, cut=None, core=0, grain=0):
    """cut: height of a ragged end face, applied to the first <core> chains only (the bitten end); later chains hang over it."""
    P0 = np.vstack([np.asarray(c[2], float) for c in chains]); lo = (P0[:, :3] - P0[:, 3:]).min(0) - 6; hi = (P0[:, :3] + P0[:, 3:]).max(0) + 6; n = np.ceil((hi - lo) / step).astype(int) + 1
    gz, gy, gx = np.meshgrid(*[np.arange(n[i]) for i in (2, 1, 0)], indexing='ij'); g = lo + np.c_[gx.ravel(), gy.ravel(), gz.ravel()] * step; S = np.full(len(g), 1e3); mat = np.zeros(len(g), int); bm = np.full(len(g), 1e3); rad = np.full(len(g), 9.)
    for ci, (m, k, ch) in enumerate(chains):
        if cut is not None and ci == core: S = np.maximum(S, cut(g))
        c = np.asarray(ch, float); near = np.all((g > (c[:, :3] - c[:, 3:]).min(0) - 14) & (g < (c[:, :3] + c[:, 3:]).max(0) + 14), 1); ix = np.flatnonzero(near); d, s = field(g[ix], ch, k)
        h = np.maximum(k - np.abs(S[ix] - d), 0) / k; b = d < bm[ix]; bm[ix[b]] = d[b]; mat[ix[b]] = m; rad[ix[b]] = s[b]; S[ix] = np.minimum(S[ix], d) - h * h * k * .25
    b = np.abs(S) < 9; q = g[b]; f = np.full(3, 1 / 4.6); f[axis] = 1 / 62.; f2 = np.full(3, 1 / 9.5); f2[axis] = 1 / 95.; warp = np.c_[noise(q, 1 / 34, seed + 9), noise(q, 1 / 34, seed + 10), noise(q, 1 / 34, seed + 11)] * 5; warp[:, axis] = 0
    fl = noise(q + warp, f, seed, 2); f3 = noise(q + warp, f2, seed + 1, 2); soft = np.clip(rad[b] / 9, .22, 1)
    out = {}; base = S.copy(); broad = lump * noise(q, 1 / 21, seed + 2, 2)
    # the game mesh is reduced from the calm volume: fine lumps in the source only make pinches in a mesh of a few hundred triangles; they belong in the normal map
    for key, fine in (('', 1.), ('l', 0.)):
        S = base.copy(); S[b] -= soft * (broad + fine * (fibre * (np.abs(fl) * 2 - .8) + fibre * .9 * f3 + (mat[b] == 2) * 1.6 * noise(q, 1 / 6.5, seed + 3, 2) + grain * (noise(q, 1 / 11, seed + 4, 2) + .6 * noise(q, 1 / 6, seed + 6, 2))))
        v, t, _ = igl.marching_cubes(S, g, int(n[0]), int(n[1]), int(n[2]), 0.0); print(name, key or 'h', 'grid', n, len(v), 'points', len(t), 'triangles')
        vol = np.einsum('ij,ij->', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])); t = t if vol > 0 else t[:, ::-1]
        d = np.stack([field(v, c[2], c[1])[0] for c in chains]); m = np.array([c[0] for c in chains])[d.argmin(0)]; out |= {key + 'v': v, key + 'f': t.astype('i4'), key + 'mat': m}
    np.savez(N / (name + '_raw.npz'), **out)
if __name__ == '__main__':
    which = sys.argv[1:] or ['shin', 'stump', 'elbow']
    if 'shin' in which:
        # a gnawed bone with lumps of flesh (sprite sa0, sa2, sa4), not an anatomy model: round knee, one long rag on the inner side, a short one behind, one in front, lumps that cling to the bones, a clot above the ankle
        L = lambda pts: [(-88 - a, b, c, r) for a, b, c, r in pts]      # a = outwards (his right), b = back, c = height
        shin = [(0, 9, L([(0, -2, 610, 42), (0, -3, 550, 49), (-2, -3, 492, 57), (-3, 4, 448, 48), (0, 11, 412, 34), (4, 14, 384, 25)])), (0, 7, L([(-3, -42, 516, 20), (-3, -44, 486, 17)])),
            # the fat inner lobe that hangs to half way down the shin, and shorter ones round it
            (0, 9, L([(-40, 4, 490, 38), (-52, 6, 446, 33), (-54, 8, 402, 28), (-51, 10, 362, 26), (-42, 14, 332, 17), (-37, 17, 308, 8), (-36, 18, 296, 3)])), (0, 7, L([(-24, 28, 460, 28), (-28, 33, 415, 23), (-27, 36, 378, 17), (-22, 35, 346, 10), (-21, 34, 326, 4)])),
            (0, 7, L([(34, 14, 480, 34), (42, 18, 434, 27), (40, 23, 390, 23), (31, 24, 350, 17), (33, 20, 318, 12), (31, 17, 296, 5)])), (0, 6, L([(-18, -36, 462, 19), (-26, -36, 424, 15), (-26, -33, 392, 11), (-31, -28, 366, 5)])), (0, 6, L([(32, -20, 466, 21), (38, -21, 428, 16), (36, -18, 394, 10), (37, -15, 372, 4)])),
            # lumps on the outline and thin hanging rags, or the knee is one smooth bulb
            (0, 4, L([(-78, 4, 462, 14), (-86, 6, 446, 13), (-80, 8, 428, 9)])), (2, 4, L([(-72, 12, 398, 13), (-82, 15, 380, 12), (-79, 15, 356, 7), (-80, 14, 330, 3)])), (0, 4, L([(60, 10, 462, 13), (69, 14, 444, 13), (64, 18, 424, 8)])), (2, 4, L([(54, 24, 402, 12), (62, 26, 382, 10), (59, 24, 350, 6), (61, 22, 318, 2.8)])),
            (0, 4, L([(-4, -50, 474, 12), (-8, -60, 450, 11), (-8, -56, 412, 7), (-10, -50, 380, 3)])), (0, 4, L([(12, 50, 452, 15), (8, 62, 424, 13), (9, 60, 382, 8), (6, 55, 340, 3.2)])), (2, 4, L([(-34, 48, 470, 14), (-38, 56, 450, 12), (-36, 54, 430, 8)])), (0, 4, L([(-50, -24, 420, 12), (-58, -28, 404, 10), (-55, -25, 376, 5), (-56, -22, 352, 2.5)])),
            # what is left on the bones: lumps of uneven size behind and beside them, bone shows between
            (0, 7, L([(4, 22, 430, 27), (6, 26, 392, 21), (4, 24, 356, 22), (9, 22, 322, 16), (5, 20, 290, 18), (9, 19, 258, 12), (5, 17, 228, 16), (6, 16, 200, 14)])),
            (2, 6, L([(30, 6, 306, 9), (33, 5, 284, 13), (30, 4, 262, 7)])), (2, 6, L([(-20, 0, 292, 9), (-25, 0, 264, 13.5), (-24, 1, 236, 13), (-21, 1, 212, 8)])), (0, 6, L([(28, 2, 246, 6), (30, 2, 226, 11), (27, 2, 204, 11)])), (2, 6, L([(6, -20, 346, 4), (8, -22, 334, 7.5), (6, -20, 320, 4)])),
            # shreds across the front, so that the bones are not two clean rods
            (0, 6, L([(-22, -22, 374, 7), (-6, -31, 364, 7.5), (10, -26, 356, 8), (28, -9, 350, 11)])), (2, 6, L([(12, -14, 292, 8), (24, -7, 284, 9.5), (32, 2, 276, 8)])), (0, 6, L([(-22, -10, 262, 8), (-12, -27, 254, 6), (2, -26, 246, 6), (14, -12, 240, 8)])),
            # second, thicker clot above the ankle
            (2, 8, L([(4, 6, 208, 17), (3, 4, 186, 28), (3, 3, 160, 30), (0, 1, 134, 28), (0, 0, 112, 28), (0, -3, 88, 26)])), (0, 7, L([(-10, 0, 178, 20), (-14, 0, 136, 25), (-14, 0, 104, 27), (-13, -2, 80, 24)])), (2, 7, L([(24, 2, 206, 7), (28, 4, 182, 13), (27, 6, 150, 12), (25, 6, 112, 12)])), (0, 7, L([(-17, -8, 196, 6), (-21, -9, 170, 13), (-20, -10, 136, 12), (-20, -10, 114, 13), (-17, -8, 92, 12)])), (2, 6, L([(-2, -26, 124, 13), (0, -36, 98, 11), (3, -50, 74, 6), (4, -58, 62, 2.5)])), (2, 6, L([(0, 28, 128, 12), (1, 33, 98, 10)]))]
        build('shin', shin, 1.5, 2, fibre=.7, lump=5.0, grain=3.2)
    if 'stump' in which:
        # ragged end of the upper arm: no wider than the arm, torn flesh in uneven tongues, end face at a slant
        A = lambda pts: [(-173 + a, -2 + b, c, r) for a, b, c, r in pts]
        st = [(0, 8, A([(0, -12, 1176, 21), (0, -14, 1130, 27), (0, -13, 1030, 24)])), (0, 8, A([(0, 14, 1176, 21), (0, 16, 1130, 27), (0, 15, 1030, 24)]))]
        end = lambda g: (lambda x, y, z: 1068 + .40 * x + .22 * y - 9 * np.exp(-(x / 15) ** 2 - (y / 24) ** 2) + 9 * noise(np.c_[x, y, 0 * z], 1 / 17, 400, 2) + 4.5 * noise(np.c_[x, y, 0 * z], 1 / 6, 401, 2) - z)(g[:, 0] + 173, g[:, 1] + 2, g[:, 2]); core = len(st)
        st += [(0, 6, A([(-15, -14, 1128, 13), (-17, -16, 1090, 12), (-16, -15, 1062, 8), (-17, -14, 1040, 3)])), (0, 6, A([(-14, 20, 1130, 13), (-16, 23, 1096, 11), (-15, 22, 1072, 7), (-16, 22, 1056, 3)])), (0, 6, A([(16, 6, 1132, 13), (18, 7, 1104, 11), (17, 5, 1086, 7), (18, 5, 1074, 3)])), (0, 6, A([(6, -28, 1130, 13), (6, -31, 1096, 11), (4, -30, 1068, 7), (5, -29, 1050, 3)])),
               (2, 7, A([(4, 32, 1130, 11), (5, 34, 1106, 10), (4, 32, 1086, 6)])), (2, 7, A([(17, -16, 1136, 11), (18, -18, 1112, 9), (17, -17, 1096, 5)])), (2, 7, A([(-3, 4, 1078, 13), (-4, 3, 1062, 8)]))]
        build('stump', st, 1.1, 2, fibre=1.0, lump=3.4, seed=21, cut=end, core=core)
    if 'elbow' in which:
        # broken end of the club: torn off at a slant, uneven tongues, no round face
        E = lambda pts: [(a, c, b, r) for a, b, c, r in pts]               # club space: a = x, b = z, c = y (the broken end looks to -y)
        el = [(0, 9, E([(0, 0, -186, 36), (0, 0, -222, 42), (0, 0, -262, 40), (0, 0, -310, 38)]))]
        end = lambda g: (lambda x, z, y: -246 - .50 * z + .28 * x - 12 * np.exp(-(x / 22) ** 2 - (z / 22) ** 2) + 15 * noise(np.c_[x, z, 0 * y], 1 / 23, 410, 2) + 5 * noise(np.c_[x, z, 0 * y], 1 / 7, 411, 2) - y)(g[:, 0], g[:, 2], g[:, 1])
        el += [(0, 7, E([(-24, 26, -206, 16), (-28, 30, -240, 15), (-26, 30, -272, 10), (-28, 28, -296, 4)])), (0, 7, E([(10, 38, -206, 14), (12, 41, -244, 13), (10, 40, -274, 8), (12, 38, -290, 3)])), (0, 7, E([(34, 12, -206, 14), (38, 14, -232, 13), (36, 13, -254, 8), (38, 12, -268, 3)])), (2, 7, E([(28, -26, -204, 14), (31, -29, -224, 12), (30, -28, -240, 7)])),
               (0, 7, E([(-4, -36, -204, 15), (-5, -39, -230, 13), (-3, -38, -250, 8), (-5, -36, -264, 3)])), (2, 7, E([(-36, -12, -204, 13), (-39, -14, -228, 12), (-37, -13, -246, 7)])), (0, 6, E([(-6, 14, -244, 14), (-8, 16, -268, 10), (-6, 16, -286, 5)]))]
        build('elbow', el, 1.3, 1, fibre=1.0, lump=3.6, seed=33, cut=end, core=1)
