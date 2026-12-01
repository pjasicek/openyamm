"""Render the raw Smart Topology hornet (work/hornet_clean.blend) from front, side, top, quarter, back, under with
piece numbers coloured: review/raw_<view>.png. Args: -- [blend] [prefix]"""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
blend = a[0] if a else 'hornet_clean.blend'; prefix = a[1] if len(a) > 1 else 'raw'
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', blend))
V = {'side': ((-3, 0.0, 0.45), (0, 0, 0.45)), 'front': ((0, -3, 0.45), (0, 0, 0.45)),
     'top': ((0, 0.0, 3), (0, 0, 0)), 'quarter': ((-2.0, -2.2, 1.6), (0, 0, 0.4)),
     'back': ((0, 3, 0.45), (0, 0, 0.45)), 'under': ((0, 0, -3), (0, 0, 0.4))}
for v, (loc, tgt) in V.items():
    C.render(loc, tgt, 1.9, os.path.join(HERE, 'review', f'{prefix}_{v}.png'), res=(700, 560), floor=(v != 'under'))
print('RENDERED', prefix)
