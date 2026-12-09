"""The monorail, second version (stint 3; the orchestrator's read of Firstleaf round 1: "a heavy viaduct of thick
square piers"; views/raw/first_v2_terrace_from_lawns.png paints slender cream columns with curved heads and a thin
beam):

- kr_rail_pylon: a round cream column 768 tall, 80 across along its shaft, its root flaring to about 200 like a
  trunk's, its head widening along the beam (x) into a curved tulip 340 long and 90 deep, a verdigris inlay up the
  head's two faces and a verdigris saddle on top (the beam rests at 768). Collides by its row's radius.
- kr_rail_beam: the beam, 1,024 long along x, a rounded eight-sided rail 80 wide and 64 tall in the same cream, a
  verdigris line along each side. Out of reach (its foot 768 up, on the pylons).
Cream: lane T's kr_racalm under a multiply tint (the picture unchanged). Map units, origin at the bottom centre,
front toward -Y (glTF +Z).
"""
import math
import os
import sys

import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402
from wave1_rind import FIN, box_uv, from_bmesh  # noqa: E402

CREAM = (1.0, 0.93, 0.80)


def cream(name):
    return _sp.material(name, base=os.path.join(FIN, 'kr_racalm_x2.png'), roughness=0.55, metallic=0.1, tint=CREAM)


def verdigris(name):
    return _sp.material(name, color=(0.27, 0.5, 0.42, 1.0), roughness=0.55, metallic=0.6)


def ring(bm, rx, ry, z, n=12, rot=0.0):
    return [bm.verts.new((rx * math.cos(rot + 2 * math.pi * i / n), ry * math.sin(rot + 2 * math.pi * i / n), z))
            for i in range(n)]


def loft(bm, rings, cap_bottom=True, cap_top=True):
    n = len(rings[0])
    if cap_bottom:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))


def pylon():
    _sp.reset()
    bm = bmesh.new()
    # (rx, ry, z): root flare, shaft, the head widening along x (the beam's way)
    prof = [(104, 104, 0), (72, 72, 40), (52, 52, 110), (42, 42, 220), (40, 40, 480), (46, 44, 570),
            (70, 48, 640), (120, 46, 700), (165, 45, 740), (172, 45, 752)]
    loft(bm, [ring(bm, rx, ry, z) for rx, ry, z in prof])
    from_bmesh('pylon', bm, cream('kr_pylon_cream'), smooth=True)
    sad = bmesh.new()
    loft(sad, [ring(sad, 178, 50, 750, n=12), ring(sad, 178, 50, 768, n=12)])
    from_bmesh('saddle', sad, verdigris('kr_pylon_verdigris'))
    inlay = bmesh.new()      # a verdigris inlay up each broad face of the head, just proud of it
    for s in (-1, 1):
        rows = []
        for rx, ry, z in prof[4:]:
            y = s * (ry + 1.5)
            rows.append((inlay.verts.new((-10, y, z)), inlay.verts.new((10, y, z))))
        for a, b in zip(rows, rows[1:]):
            f = (a[0], a[1], b[1], b[0]) if s < 0 else (a[1], a[0], b[0], b[1])
            inlay.faces.new(f)
    from_bmesh('inlay', inlay, verdigris('kr_pylon_inlay'))
    _sp.export('kr_rail_pylon')


def beam():
    _sp.reset()
    L, W, H = 1024.0, 80.0, 64.0
    # an eight-sided section: flat foot and top, chamfered sides
    sec = [(-W / 2 + 14, 0), (W / 2 - 14, 0), (W / 2, 16), (W / 2, H - 16), (W / 2 - 14, H), (-W / 2 + 14, H),
           (-W / 2, H - 16), (-W / 2, 16)]
    bm = bmesh.new()
    ends = []
    for x in (-L / 2, L / 2):
        ends.append([bm.verts.new((x, y, z)) for y, z in sec])
    bm.faces.new(ends[0])
    bm.faces.new(list(reversed(ends[1])))
    n = len(sec)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ends[0][i], ends[1][i], ends[1][j], ends[0][j]))
    ob = from_bmesh('kr_rail_beam', bm, cream('kr_beam_cream'))
    box_uv(ob)
    line = bmesh.new()       # a verdigris line along each side
    for s in (-1, 1):
        y = s * (W / 2 + 1.0)
        q = [line.verts.new((-L / 2, y, 26)), line.verts.new((L / 2, y, 26)), line.verts.new((L / 2, y, 38)),
             line.verts.new((-L / 2, y, 38))]
        line.faces.new(q if s < 0 else list(reversed(q)))
    from_bmesh('beam_line', line, verdigris('kr_beam_verdigris'))
    _sp.export('kr_rail_beam')


if __name__ == '__main__':
    pylon()
    beam()
