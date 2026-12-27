"""Shared by the UV, bake and paint scripts: the working folder, the two texture sets, the material of every part and the detailed parts each one is baked from.
UVDIR=frozen writes to work/frozen/ (allowed since the lead's word of 2026-12-24); without it everything is a trial in work/tmp/dry/."""
import os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; D = P / 'work' / os.environ.get('UVDIR', 'tmp/dry')
HEAD = ('Head', 'Eye', 'Hair', 'Locks', 'Choker', 'ChokerStone', 'Circlet', 'CircletStones')
MATS = dict(skin=('Head', 'Body'), eye=('Eye',), hair=('Hair', 'Locks'), leather=('Glove', 'Boot'), steel=('Cuirass', 'Pad', 'FootBand', 'Choker'), scale=('FlapF', 'FlapB'), fur=('Fur',), gold=('Circlet', 'Belt', 'ArmRing', 'Cord', 'Claws', 'Buckles', 'ScabbardGold', 'SheathGold'),
            stone=('Stud', 'StrapF', 'StrapB', 'ChokerStone', 'Buckle', 'ScabbardStone', 'SheathStone'), turquoise=('CircletStones',), red=('HipStrap', 'Scabbard', 'Sheath')); _M = {n: m for m, a in MATS.items() for n in a}
fam = lambda n: n.split('.')[0]
islining = lambda n: 'lining' in n
def material(n): return 'lining' if islining(n) else _M[fam(n)]
def high(n, have):
    """detailed parts of a game part"""
    f, s = fam(n), n[-2:] if n[-2:] in ('.L', '.R') else ''
    if islining(n): return []
    want = {'Head': ['Head'], 'Eye': ['White' + s, 'Iris' + s, 'Pupil' + s], 'Body': ['Body', 'Brief'], 'Glove': ['Gloves'], 'Cuirass': ['Cuirass', 'Cuirass_2.', 'Hooks'], 'Belt': ['Belt', 'Belt_2.'], 'Boot': ['Boot' + s, 'Boot_2' + s], 'Pad': ['Pad' + s, 'Pad_2' + s]}.get(f, [n]); return [x for x in want if x in have]
