"""hold.py <open.npz> <parts.npz>: parts that fit.py must leave alone count as covered: thin double sheets (the fit moves each sheet by itself and opens slits) and the parts built from chosen rings"""
import sys, numpy as np; from scipy.spatial import cKDTree
o = np.load(sys.argv[1]); p = np.load(sys.argv[2]); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); d, i = cKDTree(p['centre'] @ C).query(o['centre']); assert d.max() < 1e-4, d.max()
n = p['name'][i]; h = np.isin(n, ['Fin', 'FinSpine', 'FinRib', 'Claw', 'Rings', 'Belt', 'Bind', 'Fringe', 'Ruff', 'Gorget', 'Cord', 'Fang', 'Tooth', 'Eye', 'Apron']); np.savez(sys.argv[1], centre=o['centre'], open=np.where(h, 0, o['open'])); print('left alone', int(h.sum()), 'of', len(h), 'faces')
