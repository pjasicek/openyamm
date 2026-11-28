"""The Descent, D14's mouth in the caldera's north-east (maps/d14/PLAN.md: the Kreegan dig shaft with its lift cage;
painting l12_brood_throne_descent for material and scale: two colossal horns over the pit, an opened iris).

A twelve-sided chitin lip round the shaft (outer sides 512 = 2 tiles, inner 384 = 1.5 tiles, 512 high), the opened
iris inside it (chitin petals folded back round a black throat: works on level land; if V-O cuts a pit the throat
face can go), two colossal horns arching over it, and on the west lip the Kreegans' dig winch: an A-frame of chitin
girders with a horn boom over the throat, and the lift cage (D14's door: the cage's west face, hh_grate 4 x 4 whole).

Origin: the cage door's foot, middle; door facing -y (west after turn 90); the shaft's centre at (0, 1,536).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
CY = 1536.0
N = 12
H = 512.0


def lip(p):
    outer = vlm.regular(0, CY, 512.0, N, rot=math.pi / N)
    inner = vlm.regular(0, CY, 384.0, N, rot=math.pi / N)
    vlm.run(p, outer, -SKIRT, H, 'hh_chitpan', outward=1, closed=True)
    vlm.run(p, inner, -SKIRT, H, 'hh_chitpan', outward=-1, closed=True)
    for i in range(N):
        j = (i + 1) % N
        p.face([(outer[i][0], outer[i][1], H), (outer[j][0], outer[j][1], H), (inner[j][0], inner[j][1], H),
                (inner[i][0], inner[i][1], H)], 'hh_chitfl', out=(0, 0, 1))
    return inner


def iris(p, inner):
    # Petals from the inner lip down to a throat ring at z 64, the throat a black 12-gon.
    throat = vlm.regular(0, CY, 192.0, N, rot=math.pi / N + 0.35)
    for i in range(N):
        j = (i + 1) % N
        a, b = inner[i], inner[j]
        c, d = throat[j], throat[i]
        vlm.split_quad(p, (a[0], a[1], 96), (b[0], b[1], 96), (c[0], c[1], 40), (d[0], d[1], 40), 'hh_chitpan',
                       (0, 0, 1))
    p.face([(x, y, 40) for x, y in throat], 'hh_basblk', out=(0, 0, 1))
    # Petal tips folded back over the lip (the opened iris), leaning out.
    for i in range(0, N, 2):
        a = math.pi / N + 2 * math.pi * i / N + math.pi / N
        rx, ry = math.cos(a), math.sin(a)
        r = 760.0
        base = [(r * rx - 200 * ry, CY + r * ry + 200 * rx, H), (r * rx + 200 * ry, CY + r * ry - 200 * rx, H),
                ((r + 120) * rx, CY + (r + 120) * ry, H)]
        vlm.pyramid(p, base, ((r + 560) * rx, CY + (r + 560) * ry, H + 760), 'hh_chitpan')


def horns(p):
    # Two colossal horns from the lip's north and south, arching over the shaft (seen framing it from the SW).
    # V-L2 (l12): round tapering horns, chitin plates along their backs, a crest of plates where their tips meet.
    for s in (-1, 1):
        # Lane EN (2026-11-28): the near horn's foot stood in the lift cage's doorway (its root collar covered the
        # grate's middle, so the crosshair met the horn, not the door): its foot moves aside, clear of the cage and
        # the A-frame's girder (x -640); the arch over the shaft stays.
        foot_x = -1000 if s < 0 else s * 200
        pts = vlm.curve((foot_x, CY + s * 1250, -80), (s * 400, CY + s * 2300, 2700), (0, CY + s * 260, 4300), 12)
        n = len(pts)
        radii = [280 - 255 * (i / (n - 1)) ** 1.05 for i in range(n)]
        radii[-1] = 0
        rings = vlm.bone(p, pts, radii, root=0.14, sides=12)
        # Plates from a third of the way up (V-O2's l11 camera stands beside the north horn's foot).
        vlm.bone_plates(p, rings, every=2, first=len(rings) // 3, last=len(rings) - 2, size=0.7)
    top = 4300.0
    vlm.pyramid(p, [(-320, CY - 260, top - 200), (320, CY - 260, top - 200), (320, CY + 260, top - 200),
                    (-320, CY + 260, top - 200)], (0, CY, top + 700), 'hh_glascl')
    for s in (-1, 1):
        vlm.pyramid(p, [(s * 200, CY - 300, top - 260), (s * 520, CY - 200, top - 420), (s * 420, CY + 260, top - 300)],
                    (s * 820, CY, top + 250), 'hh_glascl')


def winch(p, door):
    # The lift cage: 512 x 512, 768 high, grate faces on the sides and back, an iron roof, the grate door west.
    x0, x1, y0, y1, h = -256.0, 256.0, 0.0, 512.0, 768.0
    for pts, out in ((((x1, y0), (x1, y1)), (1, 0, 0)), (((x1, y1), (x0, y1)), (0, 1, 0)),
                     (((x0, y1), (x0, y0)), (-1, 0, 0))):
        (xa, ya), (xb, yb) = pts
        p.face([(xa, ya, 0), (xb, yb, 0), (xb, yb, h), (xa, ya, h)], 'hh_grate', out=out,
               uvs=[(0, 0), (4, 0), (4, 6), (0, 6)])
    door.face([(x0, y0, 0), (x1, y0, 0), (x1, y0, 512), (x0, y0, 512)], 'hh_grate', out=(0, -1, 0),
              uvs=[(0, 0), (4, 0), (4, 4), (0, 4)])
    p.face([(x0, y0, 512), (x1, y0, 512), (x1, y0, h), (x0, y0, h)], 'hh_wariron', out=(0, -1, 0),
           uvs=[(x0 / 256, 2.0), (x1 / 256, 2.0), (x1 / 256, 3.0), (x0 / 256, 3.0)])
    vlm.tiled_box(p, x0, y0, h, x1, y1, h + 64, 'hh_chitgir', top='hh_wariron')
    # The A-frame: two leaning chitin girders either side of the cage meeting over it, the boom out over the throat.
    for s in (-1, 1):
        vlm.rib_t(p, [(s * 640, 256, -40), (s * 380, 256, 900), (s * 120, 256, 1700)], [128, 112, 96], [128, 112, 96],
                (0, 1, 0), mat='hh_chitgir')
    vlm.rib_t(p, [(0, 128, 1700), (0, 1100, 1780), (0, CY, 1700)], [128, 112, 96], [96, 96, 80], (1, 0, 0),
            mat='hh_horn')
    # Chains: thin iron strips from the boom down into the throat and onto the cage roof.
    for y in (256.0, CY):
        z0 = h + 64 if y < 1000 else 40
        p.face([(-16, y, z0), (16, y, z0), (16, y, 1700), (-16, y, 1700)], 'hh_wariron', out=(0, -1, 0),
               uvs=[(0, z0 / 256), (0.125, z0 / 256), (0.125, 1700 / 256), (0, 1700 / 256)])


def main():
    body = vlm.Part('shaft_lip')
    inner = lip(body)
    iris(body, inner)
    tusks = vlm.Part('shaft_horns')
    horns(tusks)
    rig = vlm.Part('shaft_winch')
    door = vlm.Part('door')
    winch(rig, door)
    vlm.export(vlm.out('brood_shaft.glb'), [body, tusks, rig, door])


main()
