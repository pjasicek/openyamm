"""The sets of the paint step: parts that do not hide each other, the texture set they lie in, and their views (degrees round him, 90 = his left side; degrees from above)."""
import math
import numpy as np
S = dict(face=(['Skin', 'Eye'], 'Head', dict(front=(0, 0), left=(75, 0), right=(-75, 0), below=(0, -40))),
    helm=(['Helmet', 'Horn', 'Socket', 'Spike', 'SpikeBase', 'Stud'], 'Body', dict(front=(0, 12), left=(90, 12), back=(180, 12), right=(-90, 12))),
    tunic=(['Tunic'], 'Body', dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))),
    collar=(['Gorget'], 'Body', dict(front=(0, 20), left=(90, 20), back=(180, 20), right=(-90, 20))),
    plates=(['Pauldron', 'Knobs'], 'Body', dict(front=(0, 25), left=(90, 25), back=(180, 25), right=(-90, 25))),
    belt=(['Belt', 'Buckle', 'Strap'], 'Body', dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))),
    boot=(['Boot', 'Sole', 'Thighs'], 'Body', dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))),
    handl=(['Hand.L', 'Cuff.L'], 'Body', dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))),
    handr=(['Hand.R'], 'Body', dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))),
    quiver=(['Quiver', 'Arrows', 'Fletching'], 'Body', dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))))
def axes(az, el):
    """towards the camera, right and up in the picture"""
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0.]); return d, r, np.cross(d, r)
