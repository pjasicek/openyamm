"""The Crown Shield's collision in the two passes (H-71, H-85): an invisible solid slab across each pass, hidden at
"Break the Crown". The visible shield is the translucent curtain decoration (hh_crown_curtain_s/_w, V-L/crown's
out/deco) V-O places just in front of each slab. The slab's material hh_wardray is mapped `invisible` by its row
(rows_crown.py), so it never draws (V-O's round-1 `kind: wall` shell drew it as an opaque red slab).

Origin: the slab's middle on the pass's line, ground line z = 0; the slab runs along x (turn 90 for the west pass).
South pass: 6 cells (99..105 at y 79); west pass: 6 cells (75 at y 47..53). 1,600 high, 128 thick, 256 skirt.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

HALF, TH, H, SKIRT = 1536.0, 64.0, 1600.0, 256.0


def main():
    p = vlm.Part('shield_wall')
    vlm.box(p, -HALF, -TH, -SKIRT, HALF, TH, H, 'hh_wardray', top='hh_wardray')
    vlm.export(vlm.out('crown_wall.glb'), [p])


main()
