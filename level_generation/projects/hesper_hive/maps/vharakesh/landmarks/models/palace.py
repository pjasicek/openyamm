"""The Forsaken Palace, D12's mouth (maps/d12/PLAN.md "Outdoor entrance"; painting l11_forsaken_palace, camera
(112, 42) looking north). The door faces west (turn 90); the long front looks south over the crater.

Model axes (turn 90 clockwise on the map): -y = west (the portico's door), +x = south (the long front), +y = east.
- Portico x -768..768 (the plan's 768 widened to 1,536 so the arch sits whole on the grid), y 0..512, 1,024 high:
  a pointed jaw arch 1,024 wide (opening 512) (the door picture whole at x2) under a
  chitin gable, gilded bone tusks either side.
- The hall x -1,152..384, y 512..2,560 (8 tiles long, 6 deep), 1,024 high (4 tiles) of crimson membrane panels
  (hh_fleshcm) between gilded bone ribs every 512 that rise over the wall as tusks; a chitin hip roof.
- The keep in the middle of the south front (y 1,280..2,048), 1,536 high, a pointed chitin crown ringed with horns
  and a toothed (blind) jaw arch on its face.
- Two corner spires (hh_spirevn, 6-sided) at the hall's south-west and south-east corners, horn crowns.

Tiling: every wall a whole number of tiles; ribs and posts stand on the bay joints; the arch frame on the 256 grid.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
# V-L2 (l11: a stronger, wider silhouette): the long front 3,584 (was 2,048) east along the ledge, walls 1,280 high,
# the keep in its middle 1,536 wide and 2,304 high with a great glowing jaw, the corner spires 3,072.
HX0, HX1, HY0, HY1, HH = -1152.0, 384.0, 512.0, 4096.0, 1280.0
KY0, KY1, KH = 1536.0, 3072.0, 2304.0


def hall(p):
    # North, east, west walls; the south front (x = HX1) with the keep standing proud in front of it.
    vlm.wall_x(p, HX0, HX1, HY1, -SKIRT, HH, 'hh_fleshcm', facing=1)
    vlm.wall_x(p, HX0, -768.0, HY0, -SKIRT, HH, 'hh_fleshcm', facing=-1)   # west wall beside the portico
    vlm.wall_y(p, HY0, HY1, HX0, -SKIRT, HH, 'hh_fleshcm', facing=-1)
    vlm.wall_y(p, HY0, HY1, HX1, -SKIRT, HH, 'hh_fleshcm', facing=1)
    # Coping band (64) round the top.
    ring = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
    vlm.run(p, [(HX0, HY0), (HX0, HY1), (HX1, HY1), (HX1, HY0)], HH, HH + 64, 'hh_chitgir', outward=-1, closed=True)
    # A hip roof: four slopes to a ridge along y.
    rz = HH + 64 + 640
    xm = (HX0 + HX1) / 2
    a, b = (HX0, HY0, HH + 64), (HX1, HY0, HH + 64)
    c, d = (HX1, HY1, HH + 64), (HX0, HY1, HH + 64)
    r0, r1 = (xm, HY0 + 768, rz), (xm, HY1 - 768, rz)
    p.face([a, b, r0], 'hh_chitpan', out=(0, -1, 1))
    p.face([c, d, r1], 'hh_chitpan', out=(0, 1, 1))
    p.face([b, c, r1, r0], 'hh_chitpan', out=(1, 0, 1))
    p.face([d, a, r0, r1], 'hh_chitpan', out=(-1, 0, 1))
    return ring


def ribs(p):
    # Horn ribs (hh_horn: a tiled bone picture streaks along a long rib) on the south front at every bay joint (y every 512), rising over the coping and curling out.
    for y in range(int(HY0), int(HY1) + 1, 512):
        if KY0 <= y <= KY1:
            continue
        x = HX1 + 90
        # V-L2: rising well over the coping and curling out as tusks (l11).
        pts = vlm.bezier((x, y, -40), (x + 20, y, HH * 0.8), (x, y, HH + 520), (x + 460, y, HH + 900), 8)
        vlm.bone(p, pts, [120, 116, 110, 100, 84, 64, 42, 22, 0], root=0.12)


def keep(p, horns):
    x0, x1 = HX1 - 1152.0, HX1 + 128.0
    vlm.tiled_box(p, x0, KY0, -SKIRT, x1, KY1, KH, 'hh_chitpan')
    vlm.run(p, [(x0, KY0), (x1, KY0), (x1, KY1), (x0, KY1)], KH, KH + 64, 'hh_chitgir', outward=1, closed=True,
            u0=x0)
    # The pointed crown: a pyramid over the keep, a horn ring round its foot.
    cx, cy = (x0 + x1) / 2, (KY0 + KY1) / 2
    # V-L2: a two-stage spire crown (a chitin pyramid, a slender spike over it) ringed by eight horns.
    vlm.pyramid(p, [(x0, KY0, KH + 64), (x1, KY0, KH + 64), (x1, KY1, KH + 64), (x0, KY1, KH + 64)],
                (cx, cy, KH + 1400), 'hh_chitpan')
    vlm.tapered_tower(p, cx, cy, [(KH + 900, 256.0), (KH + 2300, 64.0)], 4, 'hh_chitpan', rot=math.pi / 4)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        bx, by = cx + 640 * math.cos(a), cy + 640 * math.sin(a)
        vlm.tusk_t(horns, (bx, by, KH + 40), (bx + 420 * math.cos(a), by + 420 * math.sin(a), KH + 520),
                  (bx + 160 * math.cos(a), by + 160 * math.sin(a), KH + 1150), 95, steps=5)
    # The great jaw on its south face (l11's fanged arch): a pointed arch recess glowing at its back, bone teeth.
    outer = vlm.arch_points(cy, 0, 640, 896, 1792, steps=5)
    inner = vlm.arch_points(cy, 0, 448, 896, 1600, steps=5)
    # Built in the keep's local frame looking +x: map (u, z) outline on the plane x = x1 facing +x.
    pts_o = [(x1 + 64, u, z) for u, z in outer]
    pts_i = [(x1 + 64, u, z) for u, z in inner]
    for k in range(len(outer) - 1):
        vlm.split_quad(p, pts_o[k], pts_o[k + 1], pts_i[k + 1], pts_i[k], 'hh_bonegld', (1, 0, 0))
    p.face([(x1 + 8, u, z) for u, z in inner], 'hh_lavacrt', out=(1, 0, 0))
    for (ya, za), (yb, zb) in zip(inner[1:-1], inner[2:]):
        my, mz = (ya + yb) / 2, (za + zb) / 2
        dy, dz = cy - my, 900 - mz
        d = math.hypot(dy, dz) or 1
        vlm.pyramid(p, [(x1 + 64, my - dz / d * 70, mz + dy / d * 70), (x1 + 64, my + dz / d * 70, mz - dy / d * 70),
                        (x1 + 150, my, mz)], (x1 + 90, my + dy / d * 300, mz + dz / d * 300), 'hh_ivory')


def portico(p, door, horns):
    x0, x1, y0, y1, h = -768.0, 768.0, 0.0, 512.0, 1024.0
    vlm.wall_x(p, x0, x1, y0, -SKIRT, h, 'hh_chitpan', facing=-1, holes=[(-512, -SKIRT, 512, h)])
    vlm.wall_y(p, y0, y1, x0, -SKIRT, h, 'hh_chitpan', facing=-1)
    vlm.wall_y(p, y0, y1, x1, -SKIRT, h, 'hh_chitpan', facing=1)
    outer = vlm.arch_points(0, 0, 512, 512, 1000, steps=4)
    inner = vlm.arch_points(0, 0, 256, 512, 832, steps=4)
    # Fill over the arch head up to the eaves, the portal reveal 256 deep, the door picture at the back.
    vlm.fill_over_arch(p, outer, y0, h, 'hh_chitpan', facing=-1)
    vlm.portal_t(p, 0, y0 - 64, 0, outer, inner, 320, frame='hh_bonegld', reveal='hh_chitgir', back='hh_fleshwl',
                 side='hh_chitgir')
    vlm.picture(door, -256, 252, 0, 512, 512, 'hh_jawdoor')   # whole at x2 on the 256 grid
    vlm.teeth_round(p, inner[1:-1], 0, 520, y0 - 66, size=36, length=120, every=1, mat='hh_bone')
    # The gable: a pointed chitin roof over the portico running back into the hall's roof.
    vlm.pyramid(p, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], (0, 256, h + 640), 'hh_chitpan')
    for s in (-1, 1):
        vlm.tusk_t(horns, (s * 880, -200, -40), (s * 1140, -360, 900), (s * 360, -260, 1800), 110, steps=6)


def spire(p, horns, cx, cy, top):
    # Slender: sides 256 (one tile, centred) at the foot, 128 at the top.
    levels = [(-SKIRT, 512.0), (768.0, 512.0), (1792.0, 384.0), (top, 256.0)]   # V-L2: 2 tiles at the foot
    vlm.tapered_tower(p, cx, cy, levels, 6, 'hh_spirevn', bands=['hh_chitpan', 'hh_spirevn', 'hh_spirevn'])
    r = 256.0 / (2 * math.sin(math.pi / 6))
    vlm.pyramid(p, [(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3),
                     top) for k in range(6)], (cx, cy, top + 1100), 'hh_chitpan')
    for s in (-1, 1):
        vlm.tusk_t(horns, (cx, cy + s * 160, top - 120), (cx, cy + s * 700, top + 320), (cx, cy + s * 300, top + 1150), 90,
                  steps=5)


def main():
    body = vlm.Part('palace')
    horns = vlm.Part('palace_horns')
    door = vlm.Part('door')
    hall(body)
    portico(body, door, horns)
    towers = vlm.Part('palace_towers')
    keep(towers, horns)
    spire(towers, horns, HX1 - 64, HY0 + 128, 3072.0)   # the long front's two ends, the keep between
    spire(towers, horns, HX1 - 64, HY1 - 128, 3072.0)
    ribs(horns)
    vlm.export(vlm.out('palace.glb'), [body, towers, horns, door])


main()
