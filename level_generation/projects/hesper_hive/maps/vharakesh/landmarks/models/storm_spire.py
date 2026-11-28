"""The Storm Spire, D10's mouth (painting l07_rib_causeway, camera (110, 103) looking E; maps/d10/PLAN.md "Outdoor
entrance": a tall Ancient conductor tower grown over with chitin from the middle up, horn spikes, a flared crown
platform, about 6,000 tall, on an offshore rock; the hatch faces west onto the causeway's last span).

Origin: the hatch's sill middle, ground line z = 0 (the rock's top), hatch facing -y (turn 90 faces it west).
A rock base 2,048 square of basalt courses with an apron toward the causeway; the tower an octagon (facets 768 =
3 tiles at the base) of alloy panels with blue window bands to the middle, chitin plates above with green-white...
the coil light read through hh_alwin slits; a flared chitin crown and six horn prongs. The hatch hh_hatch whole at x2 in a
chitin portal whose reveal carries its courses round.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 512.0
N = 8
SIDE0 = 768.0
APO = SIDE0 / (2 * math.tan(math.pi / N))
CY = APO + 256          # the axis: the hatch portal stands 256 proud of the drum
ROT = -math.pi / 2 - math.pi / N
BEAM_Z = 5120 + 1400     # the conductor prong's tip (tower top 5,120 + prong)


def rock(p):
    # Base block 2048 x 2048 round the tower (+ the apron toward -y to the causeway), courses whole.
    # V-L2: the rock 0..2,048 and the apron from -768, so the apron meets the causeway's deck end (map x 127.0) edge
    # to edge (it lay 97 under the deck: oymap's faces in one plane) and both run on the deck's tile grid.
    x0, x1, y0, y1 = -1024, 1024, 0.0, 2048.0
    vlm.tiled_box(p, x0, y0, -SKIRT, x1, y1, 0, 'hh_basblk')
    vlm.flat(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, 'hh_chitfl', origin=(x0, y0))
    # Apron: toward the causeway, level with the deck.
    ax0, ax1, ay0 = -768, 768, -768.0
    vlm.tiled_box(p, ax0, ay0, -SKIRT, ax1, y0, 0, 'hh_basblk')
    vlm.flat(p, [(ax0, ay0), (ax1, ay0), (ax1, y0), (ax0, y0)], 0, 'hh_chitfl', origin=(x0, y0))


def tower(p, crown):
    levels = [(0, SIDE0), (1024, SIDE0 * 0.97), (1152, SIDE0 * 0.965), (2048, SIDE0 * 0.9), (2176, SIDE0 * 0.895),
              (3072, SIDE0 * 0.8), (4096, SIDE0 * 0.66), (5120, SIDE0 * 0.5)]
    mats = ['hh_alloywl', 'hh_alwin', 'hh_alloywl', 'hh_alwin', 'hh_alovgwl', 'hh_chitpan', 'hh_chitpan']
    rings = vlm.tapered_tower(p, 0, CY, levels, N, 'hh_alloywl', bands=mats, rot=ROT)
    top = rings[-1]
    zt = top[0][2]
    # Chitin collars proud of the shaft at 3072 and 4096 (plates leaning out), slit lights between.
    for z, r in ((3072, SIDE0 * 0.8), (4096, SIDE0 * 0.66)):
        rr = r / (2 * math.sin(math.pi / N))
        vlm.plate_ring(crown, 0, CY, z - 200, rr + 40, 520, 8, 'hh_chitpan', lean=0.5, rot=math.pi / 8)
    # Flared crown platform and prongs.
    rr = SIDE0 * 0.5 / (2 * math.sin(math.pi / N))
    vlm.frustum(crown, 0, CY, zt, zt + 384, rr, rr * 2.2, N, 'hh_chitpan', top='hh_chitfl', rot=ROT + math.pi / N)
    for k in range(6):
        a = 2 * math.pi * k / 6
        bx, by = rr * 1.9 * math.cos(a), CY + rr * 1.9 * math.sin(a)
        vlm.tusk2(crown, (bx, by, zt + 360), (bx * 1.25, CY + (by - CY) * 1.25, zt + 900),
                  (bx * 0.55, CY + (by - CY) * 0.55, zt + 1500), 70, steps=4)
    # The central conductor prong.
    vlm.frustum(crown, 0, CY, zt + 384, zt + 1400, 110, 30, 6, 'hh_horn')


def hatch(p, door):
    outer = vlm.arch_points(0, 0, 512, 768, 1152, steps=4)
    inner = vlm.arch_points(0, 0, 256, 512, 768, steps=4)
    vlm.portal_t(p, 0, CY - APO - 256, 0, outer, inner, 256, frame='hh_chitpan', reveal='hh_chitgir', back=None,
                 side='hh_chitgir')
    vlm.picture(door, -256, CY - APO - 8, 0, 512, 512, 'hh_hatch')


def main():
    base = vlm.Part('spire_rock')
    rock(base)
    body = vlm.Part('spire_tower')
    crown = vlm.Part('spire_crown')
    tower(body, crown)
    door = vlm.Part('door')
    hatch(body, door)
    vlm.export(vlm.out('storm_spire.glb'), [base, body, crown, door])
    # Ward III's red beam from the conductor prong's tip into the clouds (its own GLB and row, so the Ward's fall
    # can hide it; map 1's Ward beams are the same hh_wardray prism).
    beam = vlm.Part('beam')
    vlm.frustum(beam, 0, CY, BEAM_Z, BEAM_Z + 4096, 96, 96, 8, 'hh_wardray', top='hh_wardray')
    vlm.export(vlm.out('storm_spire_beam.glb'), [beam])


main()
