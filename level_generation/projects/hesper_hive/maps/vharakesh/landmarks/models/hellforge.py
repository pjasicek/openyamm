"""The Hellforge, D08's mouth. V-L2 (2026-11-26): at the painting's scale (l03 read it small): the hall 8 cells wide
and 4 deep under a banded dome of flesh and chitin with bone ribs running up over it to a spiked crown, the furnace
mouth 2,048 wide and 1,920 high under two great tusks, three banded chimneys 3,584-4,096 high with horned flaring
tops (V-O's chimney fires follow them in gen.py), the terrace and the runoff channel to the fall.

V-L's text: The Hellforge, D08's mouth (painting l03_hellforge, camera (55, 72) looking west; plan maps/d08/PLAN.md "Outdoor
entrance": a forge facade in the Shelf's west cliff, gate facing east).

A long rib-vaulted hall of veined flesh bays between bone ribs, a chitin barrel roof, a great toothed furnace mouth in
its front with the jaw gate (D08's door) at its foot, three horned chitin chimneys with fire behind, a terrace with horn
rails in front, a molten spout and fall at the terrace's south end.

Origin: the gate's foot, middle; gate modelled facing -y. Tiling: flesh bays 512 x 768 (2 x 3 tiles), every bay joint
under a rib; the barrel roof 12 tiles along x and 6 round; the terrace's basalt floor anchored at its corner; the gate
picture 256 x 256 whole, its jambs and lintel on the 256 grid of the furnace's back wall.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import vlm  # noqa: E402

SKIRT = 256.0
HW = 2048.0          # hall half width (x -HW..HW, 16 tiles; V-L2, was 1,536)
Y0, Y1 = 256.0, 2304.0   # hall front and back walls (depth 2,048; V-L2, was 1,024)
WALL = 1024.0        # wall height (4 tiles)
R = (Y1 - Y0) / 2    # (V-L's barrel radius; the dome replaced the barrel)
YC = (Y0 + Y1) / 2
DH = 1900.0          # the dome's rise over the walls
MW, MH = 2048.0, 1792.0  # furnace mouth: outer width (frame 256), apex height
TER = -768.0         # terrace front edge (y): V-O's forge and wyrm roads pass 2.5 cells in front of the gate
TZ = 0.0             # terrace top = ground line


def dome_rings():
    """The dome's rings over the hall's rectangle: ring 0 the walls' top edge (corners kept), then superellipses
    rounding toward an ellipse as they rise and close in (the painting's banded onion dome)."""
    per = [8, 6, 8, 6]          # points along front (x), right (y), back, left
    corners = [(-HW, Y0), (HW, Y0), (HW, Y1), (-HW, Y1)]
    rect = []
    for k in range(4):
        (xa, ya), (xb, yb) = corners[k], corners[(k + 1) % 4]
        for i in range(per[k]):
            t = i / per[k]
            rect.append((xa + (xb - xa) * t, ya + (yb - ya) * t))
    hy = (Y1 - Y0) / 2
    rings = [[(x, y, WALL) for x, y in rect]]
    for k, (phi, pw) in enumerate(((0.16, 5.0), (0.36, 3.4), (0.58, 2.6), (0.8, 2.2), (0.94, 2.0))):
        c = math.cos(phi * math.pi / 2)
        z = WALL + DH * math.sin(phi * math.pi / 2)
        ring = []
        for x, y in rect:
            th = math.atan2((y - YC) / hy, x / HW)
            ct, st = math.cos(th), math.sin(th)
            ex = math.copysign(abs(ct) ** (2 / pw), ct)
            ey = math.copysign(abs(st) ** (2 / pw), st)
            ring.append((HW * c * ex, YC + hy * c * ey, z))
        rings.append(ring)
    return rings


def barrel(p):
    """V-L2: the banded dome (name kept for the mesh): a chitin eave band, flesh, a chitin band, flesh, a chitin
    band, a spiked crown round a glowing oculus."""
    rings = dome_rings()
    mats = ['hh_chitgir', 'hh_fleshwl', 'hh_chitpan', 'hh_fleshwl', 'hh_chitpan']
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        n = len(r0)
        for i in range(n):
            j = (i + 1) % n
            q = [r0[i], r0[j], r1[j], r1[i]]
            c = vlm.centroid(q)
            vlm.safe_face(p, q, mats[k], out=(c.x, c.y - YC, (c.z - WALL) * 0.6 + 1))
    top = rings[-1]
    zt = top[0][2]
    vlm.safe_face(p, list(top), 'hh_lavacrt', out=(0, 0, 1))
    # The crown: chitin plates leaning out round the oculus.
    for i in range(0, len(top), 2):
        a, b = vlm.V(top[i]), vlm.V(top[(i + 2) % len(top)])
        mid = (a + b) / 2
        out = vlm.V((mid.x, mid.y - YC, 0)).normalized()
        vlm.pyramid(p, [a, b, mid - out * 120 + vlm.V((0, 0, 40))], mid + out * 260 + vlm.V((0, 0, 620)), 'hh_glascl')
    return rings


def hall(p, door, gate):
    # Side and back walls: flesh bays (continuous courses), front wall with the furnace mouth opening.
    vlm.wall_y(p, Y0, Y1, -HW, -SKIRT, WALL, 'hh_fleshwl', facing=-1)
    vlm.wall_y(p, Y0, Y1, HW, -SKIRT, WALL, 'hh_fleshwl', facing=1)
    vlm.wall_x(p, -HW, HW, Y1, -SKIRT, WALL, 'hh_fleshwl', facing=1)
    # Front: left and right of the mouth's square-cut frame (the mouth's arch is its own chitin frame).
    vlm.wall_x(p, -HW, -MW / 2, Y0, -SKIRT, WALL, 'hh_fleshwl', facing=-1)
    vlm.wall_x(p, MW / 2, HW, Y0, -SKIRT, WALL, 'hh_fleshwl', facing=-1)
    # The furnace mouth: a pointed portal (chitin frame, iron reveal, glowing back) set into the front wall.
    outer = vlm.arch_points(0, 0, MW / 2, 768, MH + 128, steps=6)
    inner = vlm.arch_points(0, 0, MW / 2 - 256, 768, MH - 128, steps=6)
    vlm.portal_t(gate, 0, Y0 - 128, 0, outer, inner, 512, frame='hh_chitpan', reveal='hh_forgeir', back='hh_lavacrt',
                 side='hh_chitgir')
    # The front wall over the mouth up to the eaves (flesh between the arch and the wall top).
    vlm.fill_over_arch(p, outer, Y0, WALL, 'hh_fleshwl', facing=-1)
    # The gate: an iron wall across the mouth's foot (256 grid) with the jaw door picture whole in its middle.
    yb = Y0 - 128 + 512 - 8
    # The paint-over's glowing grille: the gate wall is the forge grate (128 tiles, whole), the door its middle
    # 512 x 512 (4 x 4 grate tiles) set 4 in front, so the bars run on through the door's edges.
    vlm.wall_x(gate, -768, 768, yb, 0, 1024, 'hh_grate', facing=-1, holes=[(-256, 0, 256, 512)])
    vlm.picture(door, -256, yb - 4, 0, 512, 512, 'hh_grate', reps=(4, 4))
    # Teeth round the mouth (bone, pointing in).
    vlm.teeth_round(gate, inner[1:-1], 0, 820, Y0 - 130, size=70, length=260, every=1, mat='hh_horn')


def ribs(p):
    """V-L2: bone ribs from the ground up the walls and over the dome to the crown, on the dome's meridians (none
    across the furnace mouth), and the two great tusks curling over the mouth."""
    rings = dome_rings()
    n = len(rings[0])
    for i in range(n):
        x0, y0 = rings[0][i][0], rings[0][i][1]
        if y0 < Y0 + 1 and abs(x0) < MW / 2 + 200:
            continue          # the mouth
        ox, oy = x0 / HW, (y0 - YC) / ((Y1 - Y0) / 2)
        L = math.hypot(ox, oy) or 1.0
        ox, oy = ox / L, oy / L
        pts = [(x0 + ox * 150, y0 + oy * 150, -60), (x0 + ox * 150, y0 + oy * 150, WALL * 0.6)]
        for k in range(1, len(rings) - 1):
            q = rings[k][i]
            pts.append((q[0] + ox * 110, q[1] + oy * 110, q[2] + 90))
        radii = [96, 90] + [82 - 9 * k for k in range(len(pts) - 2)]
        vlm.bone(p, pts, radii, root=0.12, tip=False, sides=6, max_seg=700)
    # The great tusks of the mouth: from the ground beside it, curling over it toward each other.
    for s in (-1, 1):
        pts = vlm.bezier((s * (MW / 2 + 260), Y0 - 320, -60), (s * (MW / 2 + 900), Y0 - 520, 1200),
                         (s * (MW / 2 + 200), Y0 - 600, 2300), (s * 260, Y0 - 520, 2350), 10)
        vlm.bone(p, pts, [230, 220, 200, 175, 150, 120, 92, 66, 42, 22, 0], root=0.14)


CHIMNEYS = [(-1536.0, 3584.0), (0.0, 4096.0), (1536.0, 3584.0)]   # (x, top); V-O's fires: gen.py flames
CHIMNEY_Y = Y1 + 128


def chimneys(p):
    """V-L2: three tall round chimneys behind the dome, banded (chitin courses between flesh), flaring to a horned
    rim round a glowing mouth (V-O's chimney fire decorations stand on them)."""
    for x, top in CHIMNEYS:
        cy = CHIMNEY_Y
        zb = [round(top * f / 64) * 64 for f in (0.3, 0.33, 0.55, 0.58, 0.8, 0.83)]
        levels = [(-SKIRT, 900.0), (zb[0], 760.0), (zb[1], 740.0), (zb[2], 620.0), (zb[3], 600.0), (zb[4], 520.0),
                  (zb[5], 512.0), (top - 192, 560.0), (top, 760.0)]
        bands = ['hh_chitpan', 'hh_chitgir', 'hh_fleshwl', 'hh_chitgir', 'hh_fleshwl', 'hh_chitgir', 'hh_chitpan',
                 'hh_chitpan']
        sides = 10
        rings = [vlm.ngon(x, cy, z, r / (2 * math.sin(math.pi / sides)) * 0.5, sides, math.pi / sides) for z, r in levels]
        vlm.loft(p, rings, bands)
        vlm.safe_face(p, list(rings[-1]), 'hh_lavacrt', out=(0, 0, 1))
        rr = 760.0 / (2 * math.sin(math.pi / sides)) * 0.5
        for s in (-1, 1):
            vlm.tusk_b(p, (x + s * rr * 0.85, cy, top - 260), (x + s * (rr + 380), cy - 60, top + 120),
                       (x + s * (rr + 160), cy - 40, top + 700), 80, steps=6, root=0)


def terrace(p):
    # Basalt terrace in front of the hall, its floor tiles anchored at the south-west corner.
    x0, x1 = -HW - 512, HW + 512     # V-L2: x +-2,560 (the forge and wyrm roads pass in front of the south corner)
    vlm.flat(p, [(x0, TER), (x1, TER), (x1, Y0), (x0, Y0)], TZ, 'hh_basblk', origin=(x0, TER))
    vlm.wall_x(p, x0, x1, TER, -SKIRT * 4, TZ, 'hh_basblk', facing=-1)
    vlm.wall_y(p, TER, Y0, x0, -SKIRT * 4, TZ, 'hh_basblk', facing=-1)
    vlm.wall_y(p, TER, Y0, x1, -SKIRT * 4, TZ, 'hh_basblk', facing=1)
    # Horn rails along the front edge, a gap for the road in the middle.
    for x in range(int(x0) + 256, int(x1), 512):
        if abs(x) < 640:
            continue
        vlm.tusk_b(p, (x, TER + 96, -20), (x - 60, TER + 16, 300), (x + 40, TER + 64, 560), 44, steps=4, root=0)
    for xa, xb in ((x0 + 256, -768.0), (768.0, x1 - 256)):
        vlm.tiled_box(p, xa, TER + 64, 128, xb, TER + 128, 192, 'hh_chitgir', top='hh_chitgir')


def runoff(p):
    # A molten channel from the mouth's foot along the terrace to a chitin spout at its south-east edge, falling.
    xs = HW + 256
    vlm.flat(p, [(256, -512), (xs, -512), (xs, -256), (256, -256)], 8, 'hh_molten', origin=(256, -512))
    vlm.tiled_box(p, xs, -576, -64, xs + 384, -192, 128, 'hh_chitgir', top='hh_molten')
    fx = xs + 384
    pts = [(fx, -512, 0), (fx, -256, 0), (fx + 8, -256, -1536), (fx + 8, -512, -1536)]
    # The fall flows down: u along the fall (the texture runs left to right), 6 repeats.
    p.face(pts, 'hh_molten', out=(1, 0, 0), uvs=[(0, 0), (0, 1), (6, 1), (6, 0)])


def main():
    body = vlm.Part('forge')
    door = vlm.Part('door')
    roof = vlm.Part('forge_roof')
    # The furnace mouth (frame, reveal, grille, teeth) is its own mesh `gate`: the row clicks `door` and `gate`, so
    # a click anywhere in the mouth enters D08 (V-O's route clicked the frame at (38, 68) and got the hint).
    gate = vlm.Part('gate')
    hall(body, door, gate)
    barrel(roof)
    bones = vlm.Part('forge_ribs')
    ribs(bones)
    stacks = vlm.Part('forge_chimneys')
    chimneys(stacks)
    ground = vlm.Part('forge_terrace')
    terrace(ground)
    runoff(ground)
    vlm.export(vlm.out('hellforge.glb'), [body, gate, roof, bones, stacks, ground, door])


main()
