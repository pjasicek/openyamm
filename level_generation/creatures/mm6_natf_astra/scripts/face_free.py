"""face_free.py [glb] [clips...]: how much of the face the shield hides, frame by frame, from the victim's place: at the height of the film camera and at eye height."""
import sys
from stage import *
from geo import Tree
G = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm6_natf.glb'; s = Stage(G).load('Standing'); v0 = s.pose(0); q = s.labels[s.f[:, 0]] == 'Skin'; c = v0[s.f].mean(1); head = s.point('B_Head', 0)
n0 = np.cross(v0[s.f[:, 1]] - v0[s.f[:, 0]], v0[s.f[:, 2]] - v0[s.f[:, 0]]); size = np.linalg.norm(n0, axis=1); face = s.f[q & (c[:, 2] > head[2] - .055) & (n0[:, 1] < -.3 * size) & (abs(c[:, 0]) < .08) & (c[:, 2] < head[2] + .10)]; w = size[q & (c[:, 2] > head[2] - .055) & (n0[:, 1] < -.3 * size) & (abs(c[:, 0]) < .08) & (c[:, 2] < head[2] + .10)]
for clip in sys.argv[2:] or ['Attack', 'Hit', 'Cast', 'Standing']:
    s.load(clip); row = []
    for i in range(len(s.M)):
        v = s.pose(i); pts = v[face].mean(1); T = Tree(s.prop('LeafShield', i), s.props['LeafShield'][1]); r = []
        for eye in ((0, -2.0, 1.25), (0, -1.7, 1.55)):
            d = pts - np.array(eye); L = np.linalg.norm(d, axis=1); t = T.ray(np.tile(np.array(eye, float), (len(d), 1)), d / L[:, None])[0]; r.append((w * (t < L)).sum() / w.sum())
        row.append(max(r))
    print(clip, 'face hidden by the shield, %:', ' '.join(f'{i}:{100 * x:.0f}' for i, x in enumerate(row) if x > .005) or 'never', '| of', len(row), 'frames')
