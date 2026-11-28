"""The Brimstone Gap fort (target concept/kreegfall_art/landmarks_c/l10_gap_fort.png).

A curtain wall of triangular chitin plates across the canyon, two stacked horn-crowned towers, a jaw gate in the
middle between two great tusks (closed for now: the gate face has no event), bone buttress tusks along the front,
horn-bowl posts on the parapet. Gate faces -Y (south); turn it in the map. Origin: the gate's foot, middle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'gap_fort.glb')

HALF = 2304.0      # the wall runs x -HALF..HALF
TH = 256.0         # wall thickness
H = 896.0          # wall height (Kreegfall's Gap walls)
GW, GH = 448.0, 576.0  # gate opening
SKIRT = 192.0      # foundation below the ground line


def wall(p):
    y0, y1 = -TH / 2, TH / 2
    z0 = -SKIRT
    # Front and back: left and right of the gate, and a pointed head over it.
    for y, f in ((y0, -1), (y1, 1)):
        p.face([(-HALF, y, z0), (-GW / 2, y, z0), (-GW / 2, y, H), (-HALF, y, H)], 'hh_chitpan', out=(0, f, 0))
        p.face([(GW / 2, y, z0), (HALF, y, z0), (HALF, y, H), (GW / 2, y, H)], 'hh_chitpan', out=(0, f, 0))
        # Over the gate: the pointed arch's two shoulders.
        apex = GH + 96
        p.face([(-GW / 2, y, GH - 96), (0, y, apex), (0, y, H), (-GW / 2, y, H)], 'hh_chitpan', out=(0, f, 0))
        p.face([(0, y, apex), (GW / 2, y, GH - 96), (GW / 2, y, H), (0, y, H)], 'hh_chitpan', out=(0, f, 0))
    # Top, ends, the gate's jambs and soffits.
    p.face([(-HALF, y0, H), (HALF, y0, H), (HALF, y1, H), (-HALF, y1, H)], 'hh_chitfl', out=(0, 0, 1))
    for x, f in ((-HALF, -1), (HALF, 1)):
        p.face([(x, y0, z0), (x, y1, z0), (x, y1, H), (x, y0, H)], 'hh_chitpan', out=(f, 0, 0))
    for x, f in ((-GW / 2, 1), (GW / 2, -1)):
        p.face([(x, y0, z0), (x, y1, z0), (x, y1, GH - 96), (x, y0, GH - 96)], 'hh_chitgir', out=(f, 0, 0))
    for xa, za, xb, zb in ((-GW / 2, GH - 96, 0, GH + 96), (0, GH + 96, GW / 2, GH - 96)):
        p.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], 'hh_chitgir', out=(0, 0, -1))


def parapet(p):
    # Triangular chitin teeth along the front edge of the wall top, a gap over the gate.
    n = 9
    for side in (-1, 1):
        for i in range(n):
            x0 = side * (GW / 2 + 160 + i * 200)
            x1 = x0 + side * 150
            if abs(x1) > HALF - 40:
                continue
            y = -TH / 2
            lm.pyramid(p, [(x0, y, H), (x1, y, H), ((x0 + x1) / 2, y + 90, H)], ((x0 + x1) / 2, y - 20, H + 170),
                       'hh_chitpan')


def plates(p):
    # Proud triangle plates on the front, as on the curtain walls (models/gap_walls.py).
    y = -TH / 2
    for side in (-1, 1):
        for k in range(4):
            c = side * (GW / 2 + 520 + k * 560)
            if abs(abs(c) - 1150) < 520 or abs(c) > HALF - 300:
                continue
            lo, hi, w = 60.0, H - 90.0, 250.0
            zc = (lo + hi) / 2
            lm.pyramid(p, [(c - w, y, zc), (c, y, lo), (c + w, y, zc), (c, y, hi)], (c, y - 190, zc), 'hh_chitpan')


def tower(p, cx):
    cy = 40.0
    lm.loft(p, [lm.ngon(cx, cy, -SKIRT, 400, 8, math.pi / 8), lm.ngon(cx, cy, 380, 370, 8, math.pi / 8),
                lm.ngon(cx, cy, 380, 420, 8, math.pi / 8), lm.ngon(cx, cy, 860, 340, 8, math.pi / 8),
                lm.ngon(cx, cy, 860, 380, 8, math.pi / 8), lm.ngon(cx, cy, 1300, 290, 8, math.pi / 8),
                lm.ngon(cx, cy, 1300, 330, 8, math.pi / 8), lm.ngon(cx, cy, 1650, 230, 8, math.pi / 8)],
            ['hh_chitpan', 'hh_chitgir', 'hh_chitpan', 'hh_chitgir', 'hh_chitpan', 'hh_chitgir', 'hh_chitpan'])
    lm.pyramid(p, lm.ngon(cx, cy, 1650, 230, 8, math.pi / 8), (cx, cy, 2200), 'hh_chitpan')
    # Two crown horns curling up and out.
    for s in (-1, 1):
        lm.tusk2(p, (cx + s * 170, cy, 1620), (cx + s * 620, cy, 1900), (cx + s * 300, cy, 2450), 70, steps=4)
    # A glowing slit on the front.
    for z0, z1, r in ((460, 760, 400), (940, 1200, 350)):
        y = cy - r * math.cos(math.pi / 8) - 6
        p.face([(cx - 45, y, z0), (cx + 45, y, z0), (cx + 35, y + 8, z1), (cx - 35, y + 8, z1)], 'hh_lavacrt',
               out=(0, -1, 0))


def tusks(p):
    # The two great gate tusks: from the ground beside the gate, arching over it toward each other.
    for s in (-1, 1):
        lm.tusk(p, (s * (GW / 2 + 130), -TH / 2 - 150, -40), (s * 0.15, -0.25, 1), 1050, 110,
                curl=(-s, 0, 0.1), bend=1.05, segs=5)
    # Buttress tusks along the front, rising and curling back to the wall top.
    for x in (-1850, -1450, -650, 650, 1450, 1850):
        if abs(abs(x) - 1100) < 300:
            continue
        lm.tusk(p, (x, -TH / 2 - 240, -40), (0, 0.08, 1), 820, 80, curl=(0, 0.6, 0.4), bend=0.6, segs=3)
    # Horn-bowl posts on the parapet.
    for x in (-1700, -700, 700, 1700):
        lm.frustum(p, x, 0, H, H + 420, 90, 70, 4, 'hh_horn')
        lm.frustum(p, x, 0, H + 420, H + 600, 120, 260, 6, 'hh_lavacrt', top='hh_lavacrt')  # glows, seen from below


def gate():
    g = lm.Part('gate')
    # Closed jaw gate, set a little back in the opening; a pointed head of flesh over the square door picture.
    y = -16.0
    g.face([(-GW / 2, y, 0), (GW / 2, y, 0), (GW / 2, y, GH - 96), (-GW / 2, y, GH - 96)], 'hh_jawdoor', out=(0, -1, 0),
           uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    g.face([(-GW / 2, y, GH - 96), (GW / 2, y, GH - 96), (0, y, GH + 96)], 'hh_fleshwl', out=(0, -1, 0))
    return g


def main():
    body = lm.Part('fort')
    wall(body)
    parapet(body)
    plates(body)
    for cx in (-1150, 1150):
        tower(body, cx)
    horns = lm.Part('fort_horns')
    tusks(horns)
    lm.export(os.path.abspath(OUT), [body, horns, gate()])


main()
