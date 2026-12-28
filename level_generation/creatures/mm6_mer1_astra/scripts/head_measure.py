"""Widths of the head against the sprite (mm): old model (work/mesh.json of the round before, kept as work/before_claude) and new detailed skin and game skin, without the ears."""
from nb import *
want = {1.700: None, 1.638: None, 1.610: 178, 1.560: 188, 1.513: 181, 1.460: 165}
old = {p[0]: p for p in json.loads(next(p for p in (W / 'astra_last/mesh.json', W / 'mesh.json') if p.exists()).read_text())[1]}; O = Tree(np.array(old['Face'][1]) / 1000, old['Face'][2]); s = load('Skin'); N, L = Tree(s.v, s.f), Tree(s.lv, s.lf)
def width(t, z, y=-.075):                                  # in front of the ears; at the neck in the middle
    r = [t.rays([k * .3, yy, z], [-k, 0, 0], .3)[0][0] for k in (1, -1) for yy in (np.linspace(-.13, -.056, 16) if z > 1.585 else np.linspace(-.11, .05, 33))]; h = len(r) // 2; return round(1000 * (.6 - min(r[:h]) - min(r[h:])), 1)
print('z     sprite  old   detailed  game'); [print(f'{z:.3f}', w, width(O, z), width(N, z), width(L, z)) for z, w in want.items()]
