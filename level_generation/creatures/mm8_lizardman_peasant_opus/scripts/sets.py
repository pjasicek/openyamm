"""The picture sets for painting: which triangles, which straight views, mirrored or not. Shared by repaint_views.py and project_paint.py."""
import numpy as np
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0), top=(0, 90), under=(0, -90), leftlow=(90, -35), high=(35, 45))
# set: (uv set, mirrored, views, sheet)
SETS = dict(head=('Head', True, ('front', 'left', 'back', 'top', 'under'), False), fin=('Head', True, ('left', 'right', 'front', 'back'), True), cloth=('Body', False, ('front', 'left', 'back', 'right'), False),
            arm=('Body', True, ('front', 'left', 'back', 'right'), True), hand=('Body', True, ('front', 'left', 'back', 'right'), True), leg=('Body', True, ('front', 'left', 'back', 'right'), True), foot=('Body', True, ('front', 'left', 'top', 'right'), True),
            fringe=('Body', True, ('front', 'left', 'back', 'right'), True), band=('Body', True, ('front', 'left', 'back', 'right'), True), apron=('Body', False, ('front', 'back'), False), gorget=('Body', False, ('front', 'back'), True))
fam = lambda n: n.split('.')[0].split('_')[0].rstrip('0123456789')
def assign(q, names):
    """set of every triangle of one UV set"""
    fp = np.array([fam(names[i]) for i in q['part'][q['f'][:, 0]]]); full = np.array([names[i] for i in q['part'][q['f'][:, 0]]]); c = q['v'][q['f']].mean(1); x, z = np.abs(c[:, 0]), c[:, 2]; s = np.full(len(fp), '', '<U8')
    for k, v in dict(head=('Head', 'Fang', 'Tooth', 'Eye'), fin=('Fin', 'FinRib', 'FinSpine'), cloth=('Tunic', 'Skirt', 'Scarf', 'Belt', 'Bind'), fringe=('Fringe', 'Cord'), band=('Rings', 'Ruff'), apron=('Apron',), gorget=('Gorget',)).items(): s[np.isin(fp, v)] = k
    sk = fp == 'Skin'; s[sk] = 'arm'; s[sk & (z < .96) & (x < .30)] = 'leg'; s[sk & (z < .13)] = 'foot'; s[sk & (z < .95) & (z > .6) & (x > .29)] = 'hand'; toe = np.array(['Toe' in n for n in full]); s[(fp == 'Claw') & toe] = 'foot'; s[(fp == 'Claw') & ~toe] = 'hand'
    return s
def axes(view):
    a, e = np.radians(VIEW[view]); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0.]); return d, r, np.cross(d, r)      # towards the camera, right, up
def panel(i, S):
    """top left corner of view i on a 2 x 2 sheet"""
    return (i % 2) * S, (i // 2) * S
