"""The Demon Gate, D11's mouth (maps/d11/PLAN.md "Outdoor entrance"; painting l10_demon_gate).

V-L2 (2026-11-26) rebuilt it to the painting: a round ring of dark chitin round a round vortex, a glowing fire rim
inside it, two colossal horns sweeping up round the ring from its foot to a chitin crest over the top, chitin
buttresses at the ring's feet; the ring stands on a dais reached by a broad stair; curtain walls of crimson flesh
between curving horn posts run off either side, lava gutters at their feet, horned fire bowls at the stair's foot.
(V-L's version: a square vortex in a red block over a jaw door in a curtain wall in front.)

Writes demon_gate.glb (everything but the vortex), demon_gate_vortex.glb (the live vortex face, hidden after Shut the
Gate) and demon_gate_dead.glb (the dead face, shown after Shut the Gate). Origin: the stair's foot, middle (cell
(86, 42)), the gate facing -y (south, the yard and V-O's arrival (86, 44)).

The vortex is the whole hh_portal picture on a 1,280 square (5 x 5 tiles) whose corners lie inside the ring's solid,
so it shows as a disc filling the round throat; the dead face likewise. Both carry D11's door (rows_crown.py), and
the ring's back plate behind them is the `door` mesh of thing:lm_demon_gate (its event 164, the route's).

Tiling: stair treads and dais top hh_obsflr world-anchored on the 256 grid (treads 128 deep since lane ST, a tile
line at every other nosing; risers half a 64 course of hh_chitgir), dais sides whole 64 courses (z -256..384), walls
1,024 x 1,024 bays, the vortex picture whole.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
# Lane ST (2026-11-27): twelve risers of 32 on 128 treads (V-L2's six of 64 on 256 needed a jump), walked on an
# invisible ramp over them (stair(); lanes/ST.md). Same flight, dais and footprint.
STEPS, RISE, TREAD = 12, 32.0, 128.0
DAIS_Z = STEPS * RISE                 # 384
DAIS_Y0 = STEPS * TREAD               # 1,536: the dais front
DAIS_Y1 = DAIS_Y0 + 1024.0            # 2,560
DAIS_HW = 1280.0                      # 10 tiles wide
STAIR_HW = 768.0                      # 6 tiles
RY = DAIS_Y0 + 512.0                  # the ring's middle plane (2,048)
VC = DAIS_Z + 64.0 + 640.0            # the vortex's middle height (1,088)
VS = 1280.0                           # the vortex square (5 x 5 tiles)
R_IN, R_OUT, DEPTH = 640.0, 1000.0, 320.0
SEG = 24
WALL_HW = 2304.0                      # the curtain walls run from the dais to x +-2,304
WALL_Y0, WALL_T, WALL_H = RY - 256.0, 256.0, 1024.0


def stair(p):
    for k in range(STEPS):
        y0, y1, z = TREAD * k, TREAD * (k + 1), RISE * (k + 1)
        vlm.flat(p, [(-STAIR_HW, y0), (STAIR_HW, y0), (STAIR_HW, y1), (-STAIR_HW, y1)], z, 'hh_obsflr',
                 origin=(-STAIR_HW, 0))
        vlm.wall_x(p, -STAIR_HW, STAIR_HW, y0, z - RISE, z, 'hh_chitgir', facing=-1)
    # Lane ST: the invisible walking ramp over the flight (lib/lm.py stair_ramp), 3 over the second-last nosing, to the
    # last (the top tread's front edge, level with the dais), from 8 under the ground line.
    y_last, slope = TREAD * (STEPS - 1), (RISE - 3.0) / TREAD
    y_foot = y_last - (DAIS_Z + 8.0) / slope
    vlm.stair_ramp(p, -STAIR_HW, STAIR_HW, y_foot, -8.0, y_last, DAIS_Z)
    # The ramp's foot reaches south of the model's old bounds (y 0); Studio stands a model's lowest point on the land
    # under its bounds' middle (here the dais, 80 under the land at the stair's foot), so a buried invisible tile as
    # far north of the back keeps that middle where it was.
    y_back = DAIS_Y1 - y_foot
    p.face([(-64, y_back - 64, -200), (64, y_back - 64, -200), (64, y_back, -200), (-64, y_back, -200)], vlm.RAMP,
           out=(0, 0, 1))
    # The flight's sides: stepped slabs of chitin courses from the ground up to each tread.
    for x, f in ((-STAIR_HW, -1), (STAIR_HW, 1)):
        for k in range(STEPS):
            y0, y1, z = TREAD * k, TREAD * (k + 1), RISE * (k + 1)
            vlm.wall_y(p, y0, y1, x, -SKIRT, z, 'hh_chitgir', facing=f)


def dais(p):
    ring_ = [(-DAIS_HW, DAIS_Y0), (DAIS_HW, DAIS_Y0), (DAIS_HW, DAIS_Y1), (-DAIS_HW, DAIS_Y1)]
    vlm.flat(p, ring_, DAIS_Z, 'hh_obsflr', origin=(-DAIS_HW, 0))
    # Front either side of the stair, the sides and the back: chitin courses from the skirt (whole 64 bands).
    vlm.wall_x(p, -DAIS_HW, DAIS_HW, DAIS_Y0, -SKIRT, DAIS_Z, 'hh_chitgir', facing=-1,
               holes=[(-STAIR_HW, -SKIRT, STAIR_HW, DAIS_Z)])
    vlm.wall_y(p, DAIS_Y0, DAIS_Y1, -DAIS_HW, -SKIRT, DAIS_Z, 'hh_chitgir', facing=-1)
    vlm.wall_y(p, DAIS_Y0, DAIS_Y1, DAIS_HW, -SKIRT, DAIS_Z, 'hh_chitgir', facing=1)
    vlm.wall_x(p, -DAIS_HW, DAIS_HW, DAIS_Y1, -SKIRT, DAIS_Z, 'hh_chitgir', facing=1)
    # Chitin plinths flanking the stair's head (the painting's dark blocks either side of the flight).
    for s in (-1, 1):
        x0 = s * STAIR_HW
        base = [(x0, DAIS_Y0 - 256, DAIS_Z), (x0 + s * 512, DAIS_Y0 - 256, DAIS_Z), (x0 + s * 512, DAIS_Y0 + 256, DAIS_Z),
                (x0, DAIS_Y0 + 256, DAIS_Z)]
        vlm.pyramid(p, base, (x0 + s * 200, DAIS_Y0 - 40, DAIS_Z + 900), 'hh_glascl')


def circle(r, y, n=SEG, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), y, VC + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def ring(p, rim):
    yf, yb = RY - DEPTH / 2, RY + DEPTH / 2
    a0 = math.pi / SEG
    fi, fo = circle(R_IN, yf, a0=a0), circle(R_OUT, yf, a0=a0)
    bi, bo = circle(R_IN, yb, a0=a0), circle(R_OUT, yb, a0=a0)
    for i in range(SEG):
        j = (i + 1) % SEG
        # The outer drum in glassy chitin (no course grid to break round a curve).
        m = ((fo[i][0] + fo[j][0]) / 2, 0, (fo[i][2] + fo[j][2]) / 2 - VC)
        p.face([fo[i], fo[j], bo[j], bo[i]], 'hh_glascl', out=m)
        # The throat: the fire rim (glowing crust) facing in.
        rim.face([fi[i], fi[j], bi[j], bi[i]], 'hh_lavacrt', out=(-m[0], 0, -m[2]))
    # The front: a raised pale bone lip round the throat (the painting's inner ivory ring), then dark chitin out to
    # the drum.
    lip_in = circle(R_IN, yf, a0=a0)
    lip_top = circle(R_IN + 110, yf - 90, a0=a0)
    lip_out = circle(R_IN + 220, yf, a0=a0)
    for i in range(SEG):
        j = (i + 1) % SEG
        for ra, rb in ((lip_in, lip_top), (lip_top, lip_out)):
            m = ((ra[i][0] + rb[i][0]) / 2, -1.0, (ra[i][2] + rb[i][2]) / 2 - VC)
            p.face([ra[i], ra[j], rb[j], rb[i]], 'hh_ivory', out=(m[0] * (1 if ra is lip_top else -1) * 0.2, -1.0,
                                                                     m[2] * (1 if ra is lip_top else -1) * 0.2))
        p.face([lip_out[i], lip_out[j], fo[j], fo[i]], 'hh_obsflr', out=(0, -1, 0))
        p.face([bi[j], bi[i], bo[i], bo[j]], 'hh_obsflr', out=(0, 1, 0))


def horns(h, plates):
    """Two colossal horns from the ring's feet sweeping up round it to the crest, their tips curling out over the top;
    chitin plates along their backs; the crest of plates over the top; buttresses of plates at the feet."""
    R = R_OUT + 150
    for s in (-1, 1):
        pts = []
        for k in range(13):
            th = math.radians(248 - 150 * k / 12)          # bottom-left round to near the top (mirrored for s +1)
            pts.append((-s * R * math.cos(th), RY - 230, VC + R * math.sin(th)))
        tip = pts[-1]
        pts.append((tip[0] + s * 60, RY - 330, tip[2] + 360))
        pts.append((tip[0] + s * 260, RY - 420, tip[2] + 640))
        n = len(pts)
        radii = [250 - 225 * (i / (n - 1)) ** 1.1 for i in range(n)]
        radii[-1] = 0
        rings = vlm.bone(h, pts, radii, root=0.12, sides=12)
        vlm.bone_plates(plates, rings, every=2, first=3, last=len(rings) - 3, size=1.0)
    # The crest: a great plate over the top and two smaller ones, leaning forward.
    top = VC + R_OUT + 60
    vlm.pyramid(plates, [(-280, RY - 200, top), (280, RY - 200, top), (0, RY + 180, top + 40)], (0, RY - 420, top + 980),
                'hh_glascl')
    for s in (-1, 1):
        vlm.pyramid(plates, [(s * 260, RY - 180, top - 120), (s * 620, RY - 160, top - 260), (s * 420, RY + 140, top - 160)],
                    (s * 560, RY - 380, top + 560), 'hh_glascl')
    # Buttresses: clusters of leaning chitin plates at the ring's feet on the dais.
    for s in (-1, 1):
        for k, (dx, hgt, lean) in enumerate(((760, 1150, 0.25), (980, 820, 0.35), (560, 700, 0.2))):
            x = s * dx
            base = [(x - 200, RY - 260, DAIS_Z), (x + 200, RY - 260, DAIS_Z), (x + 160, RY + 220, DAIS_Z),
                    (x - 160, RY + 220, DAIS_Z)]
            vlm.pyramid(plates, base, (x + s * hgt * lean, RY - 300, DAIS_Z + hgt), 'hh_glascl')


def walls(p, posts):
    # The curtain walls off either side of the dais: two 512 bays of crimson flesh between chitin piers each side,
    # chitin coping, a horn rising from each pier and curving out; lava gutters at their feet.
    for s in (-1, 1):
        x0, x1 = (DAIS_HW, WALL_HW) if s > 0 else (-WALL_HW, -DAIS_HW)
        vlm.wall_x(p, x0, x1, WALL_Y0, -SKIRT, WALL_H, 'hh_fleshwl', facing=-1)
        vlm.wall_x(p, x0, x1, WALL_Y0 + WALL_T, -SKIRT, WALL_H, 'hh_fleshwl', facing=1)
        xe = x1 if s > 0 else x0
        vlm.wall_y(p, WALL_Y0, WALL_Y0 + WALL_T, xe, -SKIRT, WALL_H, 'hh_chitpan', facing=s)
        vlm.flat(p, [(x0, WALL_Y0), (x1, WALL_Y0), (x1, WALL_Y0 + WALL_T), (x0, WALL_Y0 + WALL_T)], WALL_H, 'hh_chitgir',
                 origin=(-WALL_HW, WALL_Y0))
        for k, x in enumerate((s * (DAIS_HW + 512), s * WALL_HW)):
            ring_ = [(x - 128, WALL_Y0 - 256), (x + 128, WALL_Y0 - 256), (x + 128, WALL_Y0), (x - 128, WALL_Y0)]
            vlm.run(p, ring_, -SKIRT, WALL_H + 256, 'hh_chitpan', outward=1, closed=True, u0=0.0)
            vlm.flat(p, ring_, WALL_H + 256, 'hh_chitgir', origin=(x - 128, WALL_Y0 - 256))
            vlm.bone(posts, vlm.bezier((x, WALL_Y0 - 128, WALL_H + 200), (x + s * 60, WALL_Y0 - 300, WALL_H + 700),
                                       (x + s * 260, WALL_Y0 - 360, WALL_H + 1150), (x + s * 420, WALL_Y0 - 220, WALL_H + 1400), 8),
                     [110, 100, 88, 74, 58, 42, 28, 16, 0], root=0.2)
        # The gutter: glowing crust in front of the wall's foot (128 wide, a tile's half: crust has no grid).
        xa, xb = (DAIS_HW, WALL_HW + 256) if s > 0 else (-WALL_HW - 256, -DAIS_HW)
        vlm.flat(p, [(xa, WALL_Y0 - 640), (xb, WALL_Y0 - 640), (xb, WALL_Y0 - 384), (xa, WALL_Y0 - 384)], 6.0, 'hh_lavacrt')


def bowls(p):
    # Horned fire bowls on chitin plinths at the stair's foot (the painting's foreground braziers).
    # Beside the flight's foot (clear of V-O's palace road, which passes 1.2 cells south-east).
    by = 384.0
    for x in (-STAIR_HW - 384, STAIR_HW + 384):
        vlm.tapered_tower(p, x, by, [(-SKIRT, 512.0), (256.0, 512.0), (512.0, 256.0)], 4, 'hh_chitpan',
                          rot=math.pi / 4)
        vlm.frustum(p, x, by, 512, 704, 120, 260, 8, 'hh_chitgir', top='hh_lavacrt')
        for s in (-1, 1):
            vlm.tusk_b(p, (x + s * 200, by, 640), (x + s * 330, by, 820), (x + s * 250, by - 32, 1040), 44, steps=5,
                       root=0)


def door_plate(door):
    # The ring's back plate deep in the throat: D11's door (event 164), always behind the vortex or the dead face.
    y = RY + DEPTH / 2 - 8
    door.face([(-VS / 2, y, VC - VS / 2), (VS / 2, y, VC - VS / 2), (VS / 2, y, VC + VS / 2), (-VS / 2, y, VC + VS / 2)],
              'hh_basblk', out=(0, -1, 0), uvs=[(-2.5 + 0.5, 0), (2.5 + 0.5, 0), (2.5 + 0.5, 5), (-2.5 + 0.5, 5)])


def vortex():
    p = vlm.Part('gate_vortex')
    vlm.picture(p, -VS / 2, RY - 40, VC - VS / 2, VS, VS, 'hh_portal')
    return [p]


def dead():
    p = vlm.Part('gate_dead')
    y, x0, x1, z0, z1 = RY - 24, -VS / 2, VS / 2, VC - VS / 2, VC + VS / 2
    # Dark basalt, 5 x 5 whole tiles on the ring's centred grid (u shifted half a tile).
    p.face([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], 'hh_basblk', out=(0, -1, 0),
           uvs=[(x0 / 256 + 0.5, 0), (x1 / 256 + 0.5, 0), (x1 / 256 + 0.5, 5), (x0 / 256 + 0.5, 5)])
    return [p]


def main():
    body = vlm.Part('gate_body')
    stair(body)
    dais(body)
    bowls(body)
    ringp = vlm.Part('gate_ring')
    rim = vlm.Part('gate_rim')
    ring(ringp, rim)
    hornp = vlm.Part('gate_horns')
    plates = vlm.Part('gate_plates')
    horns(hornp, plates)
    wallp = vlm.Part('gate_walls')
    posts = vlm.Part('gate_posts')
    walls(wallp, posts)
    door = vlm.Part('door')
    door_plate(door)
    vlm.export(vlm.out('demon_gate.glb'), [body, ringp, rim, hornp, plates, wallp, posts, door])
    vlm.export(vlm.out('demon_gate_vortex.glb'), vortex())
    vlm.export(vlm.out('demon_gate_dead.glb'), dead())


main()
