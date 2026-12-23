"""part_of(points): the part of the model a triangle belongs to, and whether no clip ever shows it (work/hidden.npz). mm7_m246: from work/rig.npz, whose triangles are those of LOD0."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; g = np.load(P / 'work/rig.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = (g['v'] * 92.8 / 110) @ C.T; tree = cKDTree(V[g['f']].mean(1)); names = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]]
def part_of(c):
    k, i = tree.query(c); assert k.max() < 2e-4, k.max(); return names[i], never[i]
never = np.load(P / 'work/reduce/hidden.npz')['seen'] == 0      # hidden.py
