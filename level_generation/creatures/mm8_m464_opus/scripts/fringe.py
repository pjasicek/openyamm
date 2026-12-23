"""The fringe after STOP B: vertex moves only (UVs and topology stay). Every point of the outline has three vertices, i - 84 behind, i the edge, i + 84 in front; the two at the edge move
fully, the front one half. x, z in mm; the distance to the forehead stays. The points sweep to her left, the middle one is higher and no longer in the middle, so nothing reads as a V."""
import numpy as np
MOVE = {3437: (-41, 1590), 3438: (-35.5, 1582.5), 3439: (-27.5, 1601), 3440: (-14.5, 1590.5), 3441: (-9.5, 1596), 3442: (1, 1586), 3443: (5, 1591.5), 3444: (14, 1580), 3445: (17.5, 1584.5), 3446: (25, 1573), 3447: (34, 1591), 3448: (45.5, 1582), 3449: (48.5, 1590)}
def move(v, f, part, parts):
    from geo import Tree, Mesh, P, tri
    v = v.copy(); names = np.array([str(x) for x in parts])[part[f[:, 0]]]; hv, hf, _ = Mesh.load(P / 'work/head.npz').p['Skin']; T = Tree(hv, tri(np.asarray(hf))); y = lambda x, z: T.ray([[x, -.6, z]], [0, 1, 0], 2.)[0][0] - .6; k = names == 'Hair'
    def normals(): X = v[f[k]]; return np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    n0 = normals()
    for i, (x, z) in MOVE.items():
        dx, dz = x / 1000 - v[i, 0], z / 1000 - v[i, 2]
        for j, s in ((i - 84, 1.), (i, 1.), (i + 84, .5)): a = v[j].copy(); b = a + [dx * s, 0, dz * s]; b[1] = a[1] + y(b[0], b[2]) - y(a[0], a[2]); v[j] = b
    n1 = normals(); c = (n0 * n1).sum(1) / np.linalg.norm(n0, axis=1) / np.linalg.norm(n1, axis=1); moved = c < .9999; assert np.isfinite(v).all(); print('FRINGE', len(MOVE), 'points; faces that turned most (cos)', np.sort(c)[:5].round(2), 'smallest area ratio', (np.linalg.norm(n1, axis=1) / np.linalg.norm(n0, axis=1))[moved].min().round(2)); return v
