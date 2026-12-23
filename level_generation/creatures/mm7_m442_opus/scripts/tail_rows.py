"""tail_rows.py [write]: the 13 rows of the game mesh's pony tail are placed where its arc bends (least distance between the chords and the detailed tail); only the tail's points move in work/low.blend.
low.py is not exactly repeatable, so the accepted mesh is not built again for this. The rows it prints stand in low.py too."""
import bpy, sys, numpy as np, math; from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); lo = bpy.data.objects['Tail']
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = [n for n in a.objects if n == 'Tail']
o = b.objects[0]; R, S, cu, cv, c0, c1 = o['grid']; v = np.array([x.co[:] for x in o.data.vertices])[:R * S].reshape(R, S, 3); k = np.exp(-(np.fft.rfftfreq(S) * 2 * math.pi * .8) ** 2 / 2); v = np.fft.irfft(np.fft.rfft(v, axis=1) * k[None, :, None], S, axis=1); si = [18 * k_ + q for k_ in range(6) for q in (0, 4, 14)]; q = v[:, si]
old = [0, 8, 15, 23, 32, 41, 50, 57, 64, 71, 78, 84, 88]; co = np.array([x.co[:] for x in lo.data.vertices]); print('TAIL', R, S, 'low verts', len(co), 'as built from the old rows, mm', round(float(np.linalg.norm(co - q[old].reshape(-1, 3), axis=1).max() * 1000), 3)); n = len(old); last = old[-1]
C = np.full((R, R), np.inf)
for i in range(last):
    for j in range(i + 1, last + 1):
        t = (np.arange(i, j + 1) - i) / (j - i); A, B = q[i], q[j]; d = B - A; L = (d * d).sum(1) + 1e-12; x = q[i:j + 1]; s = np.clip(((x - A) * d).sum(2) / L, 0, 1)[..., None]; e = np.linalg.norm(x - A - s * d, axis=2); C[i, j] = (e ** 2).sum() + 40 * max(0, e.max() - .003) ** 2 if j - i <= 16 else np.inf
D = np.full((n, R), np.inf); bk = np.zeros((n, R), int); D[0, 0] = 0
for m in range(1, n):
    for j in range(1, last + 1): z = D[m - 1, :j] + C[:j, j]; bk[m, j] = z.argmin(); D[m, j] = z.min()
r = [last]
for m in range(n - 1, 0, -1): r.append(int(bk[m, r[-1]]))
r = r[::-1]; dev = lambda ri: max(math.sqrt(C[i, j]) if np.isfinite(C[i, j]) else 9 for i, j in zip(ri, ri[1:])); turn = lambda ri: [round(float(np.degrees(np.arccos(np.clip((lambda a, b: a @ b / np.linalg.norm(a) / np.linalg.norm(b))(q[y].mean(0) - q[x].mean(0), q[z].mean(0) - q[y].mean(0)), -1, 1))))) for x, y, z in zip(ri, ri[1:], ri[2:])]
print('TAIL new rows', r); print('TAIL turn per row, old', turn(old), 'new', turn(r))
if 'write' in sys.argv:
    assert len(co) == len(r) * len(si); lo.data.vertices.foreach_set('co', q[r].reshape(-1, 3).ravel().astype('f4')); lo.data.update(); bpy.data.objects.remove(o); bpy.ops.wm.save_mainfile(); print('TAIL written')
