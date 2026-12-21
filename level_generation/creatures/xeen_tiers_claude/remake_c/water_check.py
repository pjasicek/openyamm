"""Terrain tile and height under given world points of a Xeen ODM (R12 water check)."""
import sys, math, yaml
sys.path.insert(0, 'tools')
import numpy as np
import terrain_materials as TM
from tools.mm_export.map_export import parse_odm_file

def check(stem, points):
    names = TM.map_tiles('xeen', stem + '.odm')
    native = parse_odm_file(TM.ASSETS / 'worlds/xeen/maps' / (stem + '.odm'))['payload']
    side = native.get('terrain_side', 128)
    h = np.array(native['height_map'], dtype=float).reshape(side, side)
    scale = 32.0 if side == 128 else None
    cell = 65536 / side if side != 128 else 512
    print(stem, 'side', side, 'cell', cell, 'height_scale?', native.get('height_scale'))
    for label, (x, y, z) in points:
        gx = int((x + 32768) // cell); gy = int((32768 - y) // cell)
        around = {names[gy + dy][gx + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)}
        print('%-24s (%6d,%6d,%5d) cell %3d,%3d tile %-10s ground %6.0f  3x3 tiles %s' % (
            label, x, y, z, gx, gy, names[gy][gx], h[gy, gx] * 32, sorted(around)))

if __name__ == '__main__':
    x2 = [('X2 Water Dragon 44', (-22272, 6400, 576)), ('X2 Water Dragon 45', (-22272, 3072, 576)),
          ('X2 Water Dragon 46', (-18432, -3584, 576))]
    check('xeen_x2', x2)
    d = yaml.safe_load(open('assets_dev/worlds/xeen/maps/xeen_x7.scene.yml'))
    pts = [('X7 spawn %d idx3' % s['spawn_index'], (s['position']['x'], s['position']['y'], s['position']['z']))
           for s in d['spawns'] if s['index'] == 3]
    check('xeen_x7', pts)
