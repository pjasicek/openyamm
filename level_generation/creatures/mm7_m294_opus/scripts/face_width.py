"""half widths (pixels of the front master) of the face outline at some heights, against the master's: face_width.py [mesh=head|low]"""
import sys
from geo import *
S = json.loads((P / 'scripts/face.json').read_text()); src = sys.argv[1] if len(sys.argv) > 1 else 'head'; v, f, _ = Mesh.load(P / f'work/{src}.npz').p['Skin' if src == 'head' else 'Head']; tip = v[np.abs(v[:, 0]) < .001][:, 1].min()
F_W = {500: 214, 580: 194, 647: 185, 680: 170, 713: 150, 746: 113, 775: 70}
for y, m in F_W.items(): i = (np.abs(556 + (S['z0'] - v[:, 2]) / S['k'] - y) < 14) & (v[:, 1] < tip + .092); print(y, 'ours', round(float(np.abs(v[i, 0]).max() / S['k'])), 'master', m)
