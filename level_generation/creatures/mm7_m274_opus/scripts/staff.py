"""The staff (native: about 2.2 m, held at 1.2 m): red-brown shaft, gold butt and long gold neck, a thick gold ring with a faceted ruby in its
middle, held by claws from below and above. Own frame: y up the staff, grip at the origin, ring in the plane x = 0. Writes work/staff.npz (low mesh)."""
import math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; V, F, C = [], [], []; GOLD, WOOD, RUBY = (.62, .40, .10), (.26, .075, .045), (.62, .012, .02)
def put(v, f, c):
    b = sum(len(x) for x in V); V.append(np.asarray(v, float)); F.extend([[i + b for i in t] for t in f]); C.extend([c] * len(f))
def lathe(prof, S, c, phase=0.0):
    a = np.linspace(0, 2 * math.pi, S, endpoint=False) + phase; v = [[r * math.cos(q), y, r * math.sin(q)] for y, r in prof for q in a]; f = []
    for i in range(len(prof) - 1):
        for s in range(S): t = (s + 1) % S; A, B, Q, D = i * S + s, i * S + t, (i + 1) * S + t, (i + 1) * S + s; f += [(A, Q, B), (A, D, Q)]
    n = len(v); v += [[0, prof[0][0], 0], [0, prof[-1][0], 0]]; k = (len(prof) - 1) * S; f += [(n, s, (s + 1) % S) for s in range(S)] + [(n + 1, k + (s + 1) % S, k + s) for s in range(S)]; put(v, f, c)
lathe([(-1.185, .009), (-1.176, .019), (-1.150, .0225), (-1.128, .0175), (-1.030, .0170), (-1.018, .0215), (-1.004, .0215), (-.996, .0150)], 10, GOLD)
lathe([(-1.0, .0140), (-.50, .0145), (.0, .0145), (.40, .0142)], 9, WOOD)
lathe([(.392, .0150), (.400, .0215), (.418, .0215), (.426, .0165), (.560, .0155), (.640, .0185), (.655, .0235), (.672, .0185), (.700, .0140), (.728, .0260), (.752, .0320), (.768, .020)], 10, GOLD)
CY, RR, rr = .885, .108, .0170                             # ring centre, middle radius, tube
S, T = 28, 8; a = np.linspace(0, 2 * math.pi, S, endpoint=False); b = np.linspace(0, 2 * math.pi, T, endpoint=False); v, f = [], []
for p in a:
    for q in b: r = RR + rr * math.cos(q); v.append([1.25 * rr * math.sin(q), CY + r * math.cos(p), r * math.sin(p)])
for i in range(S):
    for j in range(T): A, B, Q, D = i * T + j, i * T + (j + 1) % T, (i + 1) % S * T + (j + 1) % T, (i + 1) % S * T + j; f += [(A, B, Q), (A, Q, D)]
put(v, f, GOLD)
g = (1 + 5 ** .5) / 2; iv = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / math.sqrt(1 + g * g); fi = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
q = np.arctan2(1, g); R = np.array([[math.cos(.3), 0, math.sin(.3)], [0, 1, 0], [-math.sin(.3), 0, math.cos(.3)]]) @ np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]]); gv = (iv @ R.T) * [.086, .089, .086] + [0, CY - .001, 0]
put(np.array([gv[i] for t in fi for i in t]), [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(20)], RUBY)      # separate faces: flat facets
for sg in (-1,):                                           # a seat of four short claws at the foot of the ring; the stone nearly fills it (native)
    for az in (45, 135, 225, 315):
        d = np.array([math.cos(math.radians(az)), 0, math.sin(math.radians(az))]); s = np.cross(d, [0, 1, 0]); y0, y1, y2 = CY + sg * (RR + .002), CY + sg * .082, CY + sg * .058; pts = [np.array([0, y0, 0]) + d * .010, np.array([0, y1, 0]) + d * .036, np.array([0, y2, 0]) + d * .067]; w = [.015, .0125, .005]; o = d * .010; ring = []
        for p, k in zip(pts, w): ring += [p + s * k, p + o * .9, p - s * k, p - o * .3]
        f = [];
        for i in range(2):
            for j in range(4): A, B, Q, D = i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j; f += [(A, B, Q), (A, Q, D)]
        f += [(8, 9, 10), (8, 10, 11)]; ce = np.mean(ring, 0); n = np.cross(np.array(ring[f[0][1]]) - ring[f[0][0]], np.array(ring[f[0][2]]) - ring[f[0][0]])
        if n @ (np.array(ring[0]) - ce) < 0: f = [t[::-1] for t in f]
        put(ring, f, GOLD)
lathe([(CY + RR + .008, .012), (CY + RR + .018, .0135), (CY + RR + .030, .003)], 6, GOLD)
v, f, c = np.concatenate(V), np.array(F), np.array(C); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); bad = np.linalg.norm(n, axis=1) < 1e-10; f, c = f[~bad], c[~bad]
np.savez(P / 'work/staff.npz', **{'Staff|v': v, 'Staff|f': f, 'Staff|c': c}); print('STAFF', len(f), 'tris, y', v[:, 1].min().round(3), v[:, 1].max().round(3), 'ring', RR + rr)
