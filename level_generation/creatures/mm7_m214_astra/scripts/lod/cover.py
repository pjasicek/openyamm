"""cover.py <glb> [...]: cloth of the near model against bare skin of the far ones, by colour in look b (green cloth, white fur). cm2 per view where LOD0 shows cloth or fur and the far level shows skin colour, wider than 6 mm (one opening), and the
other way round (far level covers more). 500 pixels high, 12 poses from 6 sides."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts/tex'), str(P / 'scripts/pt')]; GL = sys.argv[1:]; sys.argv = sys.argv[:1]
from stop_b import *
from scipy import ndimage
PO = [('Standing', 0), ('Walking', 8), ('Running', 5), ('Running', 16), ('Attack', 9), ('Attack', 16), ('Attack', 26), ('Attack', 33), ('Attack', 44), ('Hit', 8), ('Fidget', 36), ('Death', 10)]; H = 2.15; px = 620; A = (H / px * 100) ** 2
def cls(im): a = np.asarray(im, float); r, g_, b = a[..., 0], a[..., 1], a[..., 2]; bg = np.abs(a - [196, 202, 206]).max(2) < 12; skin = (r > 1.18 * g_) & (r > 1.3 * b) & (r > 105); cloth = ~bg & ((g_ > 1.15 * r) | ((np.abs(r - b) < .16 * r) & (r > 90))); return skin, cloth
for G_ in GL:
    t = [Tex(G_, 'm214_b', level=l) for l in range(4)]; S = {l: [] for l in (1, 2, 3)}
    for c, k in PO:
        for a in range(0, 360, 60):
            q = [cls(g.shot(c, k / 30, cam(a, 8, (0, 1.0, 0), H), (px, px), 1)) for g in t]
            for l in (1, 2, 3): less, more = (q[l][0] & q[0][1], q[l][1] & q[0][0]); S[l].append([ndimage.binary_opening(m, np.ones((3, 3))).sum() * A for m in (less, more)] + [(c, k, a)])
    for l in S: v = np.array([x[:2] for x in S[l]]); i = v[:, 0].argmax(); print(Path(G_).parent.name, f'LOD{l} skin where LOD0 has cloth: mean {v[:, 0].mean():.1f} worst {v[i, 0]:.1f} cm2 a view at {S[l][i][2]}; cloth where LOD0 has skin: mean {v[:, 1].mean():.1f}', flush=True)
