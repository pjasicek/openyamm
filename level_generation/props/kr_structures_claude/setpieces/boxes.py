"""True-size boxes for wave-0 decoration names that are not built yet (P.md section 5, "Names and sizes first"):
origin at the bottom centre, front toward glTF +Z, the size of the inventory. Each is replaced under its name by the
finished model, without a map rebuild. A box carries a flat grey-green colour and a darker front face, so its
facing shows in a capture.

- kr_first_tree_crown: the First Tree's crown for lane O's far-crown check (P_INVENTORY.md section 2): an
  eight-sided drum 9,216 across from 3,840 to 6,400 over the hilltop (the trunk is 4,096 tall), floating over its
  origin, which stands at the trunk's foot. Bound at its own extent (2,560), it keeps the gap. No collision.
- kr_tree_cypress: 224 across, 1,152 tall (14 m). kr_tree_broadleaf: 800 across, 900 tall (11 m).
- kr_mini_standin: proofs P1 to P3's miniature at 0.16 (mini_deck.py replaces it): 7,424 square, 480 tall.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402

BOXES = os.path.join(_sp.PROJECT, 'boxes')


def colour_box(name, sx, sy, z0, z1, sides=0, rgb=(0.35, 0.45, 0.3)):
    _sp.reset()
    body = _sp.material(name + '_box', color=(*rgb, 1.0), roughness=0.9)
    if sides:
        _sp.prism_object(name, sides, sx / 2, z0, z1, body)
    else:
        _sp.box_object(name, -sx / 2, -sy / 2, z0, sx / 2, sy / 2, z1, body)
    front = _sp.material(name + '_front', color=(rgb[0] * 0.4, rgb[1] * 0.4, rgb[2] * 0.4, 1.0))
    # A thin plate on the front (-Y) face's lower half: the facing mark.
    y = -sy / 2 - 2 if not sides else -sx / 2 * math.cos(math.pi / sides) - 2
    _sp.box_object(name + '_mark', -sx / 6, y - 4, z0 + (z1 - z0) * 0.1, sx / 6, y, z0 + (z1 - z0) * 0.45, front)
    _sp.export(name, BOXES)


colour_box('kr_first_tree_crown', 9216.0, 9216.0, 3840.0, 6400.0, sides=8, rgb=(0.42, 0.55, 0.32))
# kr_tree_cypress, kr_tree_broadleaf and kr_mini_standin were boxes until their models were installed (12:00):
# never rebuild them here.
