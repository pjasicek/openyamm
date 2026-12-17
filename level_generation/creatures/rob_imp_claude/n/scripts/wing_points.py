"""Wing landmarks of the cleaned Body per side: the highest point (wrist claw), the outermost point (wing tip), the
lowest membrane points in |x| bins (trailing edge scallops), and the wing-arm centreline (|x| bins at the arm height
band). Wing = part 1 vertices above z0 with |x| > x0. Args: <blend> [z0] [x0]"""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
z0 = float(a[1]) if len(a) > 1 else 0.2
x0 = float(a[2]) if len(a) > 2 else 0.25
P = np.array([v.co[:] for v in bpy.data.objects['Body'].data.vertices])
for side, s in (('+x', 1), ('-x', -1)):
    W = P[(P[:, 0] * s > x0) & (P[:, 2] > z0)]
    top = W[W[:, 2].argmax()]; out = W[(W[:, 0] * s).argmax()]
    print('WING', side, 'top', np.round(top, 3).tolist(), 'outer', np.round(out, 3).tolist(), 'n', len(W))
    for xb in np.arange(x0, abs(out[0]) + 0.01, 0.1):
        B = W[(W[:, 0] * s >= xb) & (W[:, 0] * s < xb + 0.1)]
        if len(B) < 3: continue
        lo = B[B[:, 2].argmin()]; hi = B[B[:, 2].argmax()]
        print('BIN', side, '%.1f' % xb, 'low', np.round(lo, 3).tolist(), 'high', np.round(hi, 3).tolist(),
              'y range', round(float(B[:, 1].min()), 2), round(float(B[:, 1].max()), 2))
