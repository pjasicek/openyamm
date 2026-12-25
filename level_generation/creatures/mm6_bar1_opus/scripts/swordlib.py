"""The sword as the clips and pictures use it: own axes, middle of the grip at the origin, +z to the point, x across the blade (edge to edge)."""
from geo import *
W = Mesh.load(P / 'work/sword.npz'); V, F, C = W.tris(); PARTS = [(n, *q) for n, q in W.p.items()]
TIP = np.array([0, 0, V[:, 2].max()]); LOW = V[:, 2].min(); BLADE_ = np.vstack([q[0] for n, q in W.p.items() if n == 'Blade'])
