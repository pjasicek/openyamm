"""Gate Mesa's ring platform (target concept/kreegfall_art/landmarks_a/l01_gate_mesa.png).

A stepped twelve-sided platform of basalt and chitin round the Ancient gate ring (the ring itself stays the prop
hh_gate_ring, raised onto the top at the origin): three low tiers, horn posts round the rim leaving the ring's two
faces (+-Y) open, and chitin plate teeth on the lowest tier's rim.
Origin: the middle of the top at (0, 0, TOP); ground line z = 0.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'mesa_platform.glb'))
SKIRT = 192.0
# Six 32-high tiers (lane ST, 2026-11-27: K8's three 64-high tiers needed a jump), each of K8's split in two, the new
# outer half 70 wider, walked on a sloped foot ring and an invisible cone over them (main(); lanes/ST.md). The
# arrival point (1,280 east of the ring) lies outside the foot ring.
TIERS = [(1070, -SKIRT, 32, 'hh_basblk', 'hh_basraw'), (1000, 32, 64, 'hh_basblk', 'hh_basraw'),
         (930, 64, 96, 'hh_chitpan', 'hh_chitfl'), (860, 96, 128, 'hh_chitpan', 'hh_chitfl'),
         (790, 128, 160, 'hh_chitpan', 'hh_obsflr'), (720, 160, 192, 'hh_chitpan', 'hh_obsflr')]
TOP = 192.0
ROT = math.pi / 12


def main():
    p = lm.Part('platform')
    for r, z0, z1, side, top in TIERS:
        lm.loft(p, [lm.ngon(0, 0, z0, r, 12, ROT), lm.ngon(0, 0, z1, r, 12, ROT)], side, cap_top=top)
    # The lowest step off the land is a slope, from 24 under the ground line at 1,200 up to the first tier's edge: a
    # riser of 32 straight off the land still stopped the party (its sweep met the riser's top edge as a wall).
    lm.loft(p, [lm.ngon(0, 0, -24, 1200, 12, ROT), lm.ngon(0, 0, TIERS[0][2], TIERS[0][0], 12, ROT)], 'hh_basraw')
    # The walking slope over the tiers (lane ST): an invisible cone 3 over the second-highest tier's edge, from 8 under
    # the ground line to the top tier's edge (BModel risers of 32 stopped the party too, lanes/ST.md).
    r_top, r_next = TIERS[-1][0], TIERS[-2][0]
    slope = (TOP - TIERS[-2][2] - 3.0) / (r_next - r_top)
    r_foot = r_top + (TOP + 8.0) / slope
    lm.loft(p, [lm.ngon(0, 0, -8.0, r_foot, 12, ROT), lm.ngon(0, 0, TOP, r_top, 12, ROT)], lm.RAMP)
    horns = lm.Part('platform_horns')
    # Horn posts round the top's rim, not in front of the ring's faces (the ring stands across X).
    for k in range(12):
        a = ROT + 2 * math.pi * k / 12 + math.pi / 12
        if abs(math.sin(a)) > 0.8:
            continue
        x, y = 800 * math.cos(a), 800 * math.sin(a)
        ox, oy = math.cos(a), math.sin(a)
        lm.tusk2(horns, (x, y, 128 - 20), (x + ox * 260, y + oy * 260, TOP + 380), (x - ox * 60, y - oy * 60, TOP + 640),
                 60, steps=4)
    # Chitin plate teeth on the 1,000 tier's rim (K8's lowest), leaning out.
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        if abs(math.sin(a)) > 0.85:
            continue
        r = 960
        w = 0.08
        base = [(r * math.cos(a - w), r * math.sin(a - w), 64), (r * math.cos(a + w), r * math.sin(a + w), 64),
                ((r - 90) * math.cos(a), (r - 90) * math.sin(a), 64)]
        lm.pyramid(horns, base, ((r + 80) * math.cos(a), (r + 80) * math.sin(a), 280), 'hh_chitpan')
    lm.export(OUT, [p, horns])


main()
