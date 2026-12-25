"""The staff (native: as tall as he is, a leaf blade over a small cross piece with a gem, gold rings, gold foot; made a little taller than him). Own frame: y up the staff, grip at the origin, blade and
cross piece in the plane z = 0. Colours by part: shaft and gem change with the tier. Writes work/staff.npz (game mesh) and work/staff.blend."""
import math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; V, F, C = [], [], []; GOLD, SHAFT, GEM, BLADE = 0, 1, 2, 3
def put(v, f, c): b = sum(len(x) for x in V); V.append(np.asarray(v, float)); F.extend([[i + b for i in t] for t in f]); C.extend([c] * len(f))
def lathe(prof, S, c, phase=0.0):
    a = np.linspace(0, 2 * math.pi, S, endpoint=False) + phase; v = [[r * math.cos(q), y, r * math.sin(q)] for y, r in prof for q in a]; f = []
    for i in range(len(prof) - 1):
        for s in range(S): t = (s + 1) % S; A, B, Q, D = i * S + s, i * S + t, (i + 1) * S + t, (i + 1) * S + s; f += [(A, Q, B), (A, D, Q)]
    n = len(v); v += [[0, prof[0][0], 0], [0, prof[-1][0], 0]]; k = (len(prof) - 1) * S; f += [(n, s, (s + 1) % S) for s in range(S)] + [(n + 1, k + (s + 1) % S, k + s) for s in range(S)]; put(v, f, c)
def tube(prof, S, c, phase=0.0): lathe(prof, S, c, phase); [F.pop() for _ in range(2 * S)]; [C.pop() for _ in range(2 * S)]      # without end caps
lathe([(-1.300, .0145), (-1.292, .0215), (-1.268, .0230), (-1.252, .0165), (-1.236, .0200), (-1.216, .0160), (-1.176, .0165), (-1.166, .0205), (-1.150, .0205), (-1.144, .0140)], 10, GOLD)
[tube([a, b], 9, SHAFT) for a, b in (((-1.150, .0140), (-.755, .0145)), ((-.755, .0145), (-.268, .0147)), ((-.268, .0147), (.086, .0145)), ((.086, .0145), (.200, .0140)))]      # the joints lie under the rings
tube([(-.800, .0140), (-.796, .0205), (-.776, .0205), (-.770, .0170), (-.752, .0170), (-.746, .0205), (-.716, .0205), (-.712, .0140)], 10, GOLD)
for y in (-.268, .086): tube([(y - .013, .0140), (y - .009, .0195), (y + .009, .0195), (y + .013, .0140)], 10, GOLD)
lathe([(.186, .0140), (.190, .0200), (.206, .0200), (.212, .0160), (.244, .0165), (.252, .0205), (.266, .0165), (.306, .0175), (.316, .0225), (.330, .0195), (.342, .0140), (.352, .0120)], 10, GOLD)
def slab(sec, c):                                          # sections (y, half width, half thickness): a leaf with a ridge down the middle
    v, f = [], []
    for y, w, t in sec: v += [[-w, y, 0], [0, y, t], [w, y, 0], [0, y, -t]]
    for i in range(len(sec) - 1):
        for j in range(4): A, B, Q, D = i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j; f += [(A, B, Q), (A, Q, D)]
    put(v, f, c)
slab([(.392, .0100, .0095), (.414, .0115, .0085), (.436, .0215, .0078), (.468, .0290, .0070), (.500, .0285, .0062), (.534, .0215, .0050), (.562, .0120, .0035), (.592, .0006, .0006)], BLADE)
for k in (1, -1):                                          # cross piece: two short wings that curve up into points
    path = [(.004, .356), (.022, .354), (.040, .360), (.054, .372), (.064, .392)]; wd = [.0130, .0125, .0110, .0080, .0008]; th = [.0085, .0075, .0060, .0040, .0008]; v, f = [], []
    for i, ((x, y), w, t) in enumerate(zip(path, wd, th)):
        a = np.array(path[min(i + 1, 4)]) - np.array(path[max(i - 1, 0)]); a = a / np.linalg.norm(a); n = np.array([-a[1], a[0]]); v += [[k * (x - n[0] * w), y - n[1] * w, 0], [k * x, y, t], [k * (x + n[0] * w), y + n[1] * w, 0], [k * x, y, -t]]
    for i in range(4):
        for j in range(4): A, B, Q, D = i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j; t_ = [(A, B, Q), (A, Q, D)]; f += t_ if k < 0 else [q[::-1] for q in t_]
    put(v, f, GOLD)
rows = [(.348, .0125), (.360, .0205), (.374, .0215), (.388, .0165), (.396, .0080)]; lathe(rows, 7, GEM)
v, f, c = np.concatenate(V), np.array(F), np.array(C); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ok = np.linalg.norm(n, axis=1) > 1e-10; f, c = f[ok], c[ok]
np.savez(P / 'work/staff.npz', v=v, f=f, c=c); print('STAFF', len(f), 'triangles, y', v[:, 1].min().round(3), v[:, 1].max().round(3))
