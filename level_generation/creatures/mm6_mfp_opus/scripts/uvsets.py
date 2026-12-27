"""Shared by the UV, bake and paint scripts: the working folder, the two texture sets, the material of every part and the detailed parts each one is baked from.
UVDIR=frozen writes to work/frozen/ and is allowed only after the lead's word; without it everything is a trial in work/tmp/dry/."""
import os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; D = P / 'work' / os.environ.get('UVDIR', 'tmp/dry')
HEAD = ('Head', 'Eye', 'Hair', 'Chain', 'Drops', 'Parting', 'Pendant', 'PendantDrop', 'NoseRing')
fam = lambda n: n.split('.')[0]
islining = lambda n: 'lining' in n or n == 'Skirt.edge'
def material(n):
    f = fam(n)
    if islining(n): return 'lining'
    if f in ('Head', 'Arm', 'Leg', 'Belly'): return 'skin'
    if f in ('Hair', 'Braid'): return 'hair'
    if f in ('Skirt', 'Waistband', 'Sash', 'Blouse'): return f.lower()
    if f == 'Eye': return 'eye'
    if f == 'Necklace': return 'bead'
    return 'sandal' if f == 'Sandal' else 'gold'
def high(n, have):
    """detailed parts of a game part; hands are part of the arm"""
    f, s = fam(n), n[-2:] if n[-2:] in ('.L', '.R') else ''
    if islining(n): return []
    want = {'Head': ['Skin'], 'Eye': ['White' + s, 'Iris' + s, 'Pupil' + s], 'Pendant': ['Pendant', 'PendantStone'], 'Sandal': ['Sole' + s] + [f'Strap{i}{s}' for i in range(3)]}.get(f, [n]); return [x for x in want if x in have]
