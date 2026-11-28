"""The Crown's rim pieces (H-71; paintings l08_gun_ridges, l09_crown_from_pass): the pass gates and the rim horns.
The shield itself is a decoration (models/crown_shield_deco.py, H-85); V-O's pass curtains keep the collision.

- crown_pass_s.glb, crown_pass_w.glb: a pass gate: two chitin obelisks with fire-slit vent bands and horn crowns
  either side of the road (2,560 south, 3,072 west: V-O's curtain lengths), a great tusk from each curling over the
  road. Origin: the road's middle between them, facing -y (the side the party comes from).
- crown_rim_horn.glb: one colossal horn (3,600 tall) for the rim's skyline, curling toward +y (into the caldera).

Tiling: obelisk courses level (v = z), each facet's picture centred on it (tapered_tower), bases 512 = 2 tiles.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

vlm.BONE_DETAIL = 0.6   # V-L2: rim horns seen from 10+ cells (round bone faces kept in budget)



def obelisk(p, cx, cy):
    """A four-sided chitin obelisk: plinth course, vent band (hh_spirevn), a taper, a horn crown."""
    rot = math.pi / 4
    vlm.tapered_tower(p, cx, cy, [(-256.0, 768.0), (0.0, 768.0), (256.0, 768.0)], 4, 'hh_chitgir', rot=rot)
    vlm.tapered_tower(p, cx, cy, [(256.0, 512.0), (1280.0, 512.0), (2304.0, 384.0), (2816.0, 256.0)], 4,
                      'hh_chitpan', bands=['hh_spirevn', 'hh_chitpan', 'hh_spirevn'], rot=rot)
    r = 256 / math.sqrt(2)
    vlm.pyramid(p, [(cx + r * math.cos(rot + k * math.pi / 2), cy + r * math.sin(rot + k * math.pi / 2), 2816.0)
                    for k in range(4)], (cx, cy, 3328.0), 'hh_chitpan')
    for s in (-1, 1):
        vlm.tusk_t(p, (cx + s * 120, cy, 2700), (cx + s * 520, cy, 2950), (cx + s * 260, cy, 3500), 70, steps=4)
    # The plinth's top.
    vlm.flat(p, [(cx - 384, cy - 384), (cx + 384, cy - 384), (cx + 384, cy + 384), (cx - 384, cy + 384)], 256.0,
             'hh_chitfl', origin=(cx - 384, cy - 384))


def pass_gate(road):
    body = vlm.Part('crown_pass')
    horns = vlm.Part('crown_pass_horns')
    half = road / 2
    for s in (-1, 1):
        cx = s * (half + 384)
        obelisk(body, cx, 0.0)
        # The great tusk: from beside the obelisk, curling over the road toward the other side.
        base, mid, tip = (s * (half + 128), -420, -60), (s * (half + 480), -700, 2600), (s * 260, -380, 3900)
        vlm.tusk_t(horns, base, mid, tip, 190, steps=7)
        # Barbs along the tusk's outer edge (the paint-over's hooks): small chitin spurs pointing up and out.
        pts = vlm.curve(base, mid, tip, 8)
        for k in (2, 3, 4, 5):
            p0, p1 = pts[k], pts[k + 1]
            d = (p1 - p0).normalized()
            outw = vlm.Vector((s, 0, 0))
            r = 170 * (1 - k / 9)
            c = p0 + outw * r
            vlm.pyramid(horns, [c - d * 90 + vlm.Vector((0, 40, 0)), c + d * 90, c - d * 90 - vlm.Vector((0, 40, 0))],
                        c + outw * 260 + d * 140, 'hh_chitpan')
    return [body, horns]


def rim_horn():
    p = vlm.Part('crown_rim_horn')
    vlm.tusk_t(p, (0, 0, -300), (0, -700, 2400), (0, 900, 3600), 380, steps=8)
    # A chitin socket round its root.
    vlm.tapered_tower(p, 0, 0, [(-256.0, 768.0), (128.0, 640.0), (384.0, 384.0)], 6, 'hh_chitpan')
    return [p]


def main():
    # The pass roads match V-O's curtains: south 2,560, west 3,072 (the shield itself is crown_shield_deco.py, H-85).
    vlm.export(vlm.out('crown_pass_s.glb'), pass_gate(2560.0))
    vlm.export(vlm.out('crown_pass_w.glb'), pass_gate(3072.0))
    vlm.export(vlm.out('crown_rim_horn.glb'), rim_horn())


main()
