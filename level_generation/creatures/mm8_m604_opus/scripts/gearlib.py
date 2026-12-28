"""The sword in its node's axes (y to the point, x the cutting edge, origin in the middle of the grip): meshes and what grip.py closes the fist on."""
from geo import *
LO, HI = Mesh.load(P / 'work/sword_lo.npz'), P / 'work/sword_hi.npz'
TIP = np.array([-.011, 1.046, 0]); _y = np.linspace(.070, -.217, 28); _r = np.interp(-_y, [-.076, -.062, -.052, .054, .065, .080, .097, .114, .131, .150, .171, .190, .207, .219], [.026, .018, .0126, .0126, .0165, .0225, .0165, .0215, .0265, .0180, .0245, .0280, .0200, .004]); _a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
_v, _f = grid(np.array([[[q * np.cos(a), y, q * np.sin(a) * .92] for a in _a] for y, q in zip(_y, _r)]), cap0=True, cap1=True)
PARTS = [('Grip', _v, outward(_v, _f), (.3, .13, .08))] + [(n, q[0], q[1], q[2]) for n, q in LO.p.items()]
