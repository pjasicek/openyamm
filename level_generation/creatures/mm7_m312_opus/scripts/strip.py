"""strip.py clip out.png az/el columns [size zc] [frames...]: the mesh over a clip, as the game draws it (front faces only), real see-through red"""
from mot import *
import sys
from rast import gview
c, out, a, cols = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); S_, zc = (float(x) for x in sys.argv[5:7]) if len(sys.argv) > 6 else (2.1, .85); d = np.load(P / 'work/clips.npz'); R, p = d[c + '|R'], d[c + '|p']; fr = [int(x) for x in sys.argv[7:]] or np.linspace(0, len(R) - 1, cols).round().astype(int); az, el = map(float, a.split('/')); X = skin(R[fr], p[fr]); q, e = math.radians(az), math.radians(el); D_ = np.array([-math.sin(q) * math.cos(e), math.cos(q) * math.cos(e), -math.sin(e)]); o = []
for x, f, n_ in zip(X, fr, skinn(R[fr])):
    o.append(gview(x, F_, g['col'], az, el, (0, 0, zc), S_, 430, n=n_))
sheet(o, cols, out)
