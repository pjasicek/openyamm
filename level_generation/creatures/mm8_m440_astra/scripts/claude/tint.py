"""flat palette colours for the grey boards (parts told apart, no paint)"""
import json
from geo import P, A
import numpy as np
pal = {k: A([int(v[i:i + 2], 16) for i in (0, 2, 4)]) / 255 for k, v in json.loads((P / 'work/colors.json').read_text()).items()}; pal['Cord'] = pal['Leather'] * .8
def colours(mat, mix=.55): g = A([.62, .62, .62]); return A([g * (1 - mix) + pal[m] * mix for m in mat])
