"""The three Creepmire dungeon entrances (targets concept/kreegfall_art/landmarks_b/l08_ichor_mere.png,
landmarks_c/l09_clutch_fields.png and the d04/d06/d07 key rooms). Every door faces -Y.

- ossuary_skull (D07): the Leviathan fossil's skull lying on the ridge, its open mouth the way in: a bone cranium,
  a snout over the mouth, a lower jaw with teeth, dark eye sockets, a chitin crest and two swept-back horns; the jaw
  door at the back of the mouth.
- gullet_throat (D06): a flesh mound with a ringed throat opening: a round lip of calm flesh, bone hoops over the
  throat, teeth round the lip and the iris (sphincter) door at its back.
- spawning_mound (D04): a mound of triangular chitin plates with a crest, horns rising from its flanks and a bone
  arch round the iris door.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402
from mathutils import Vector  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
SKIRT = 192.0


def skull():
    p = lm.Part('skull')
    door = lm.Part('door')
    # Cranium sections along Y (front -Y): (y, half-width, top, bottom).
    st = [(-520, 900, 1250, 0), (200, 1050, 1550, -SKIRT), (900, 1000, 1450, -SKIRT), (1600, 760, 1150, -SKIRT),
          (2150, 420, 760, -SKIRT)]

    def ring(y, w, top, bot):
        return [(w * 0.62, y, bot), (w, y, bot + (top - bot) * 0.32), (w * 0.84, y, bot + (top - bot) * 0.72),
                (w * 0.36, y, top), (-w * 0.36, y, top), (-w * 0.84, y, bot + (top - bot) * 0.72),
                (-w, y, bot + (top - bot) * 0.32), (-w * 0.62, y, bot)]

    rings = [ring(*s) for s in st]
    first = p.count()
    lm.loft(p, rings, 'hh_bone', axis_out=True)
    lm.pyramid(p, rings[-1], (0, 2500, 300), 'hh_bone')
    # The snout over the mouth: from the cranium's front forward, its underside the mouth's roof at MOUTH_TOP.
    mt = 640.0
    sn = [(-520, 820, 1250, mt), (-1300, 640, 1020, mt), (-1950, 420, 820, mt + 60)]
    srings = [ring(*s) for s in sn]
    lm.loft(p, srings, 'hh_bone', axis_out=True)
    p.face(srings[-1], 'hh_bone', out=(0, -1, 0))
    # The paint-over's skin: chitin plates over the top, veined flesh down the sides; bone stays for the cheek
    # bones, teeth, struts and horns (and keeps the big faces dark).
    lm.restyle(p, first, p.count(), lambda n: 'hh_chitpan' if n.z > 0.5 else 'hh_fleshcm')
    # The cranium's front face below the snout: the mouth's back wall (flesh) with the door.
    fy = -520.0
    p.face([(-900 * 0.62, fy, 0), (900 * 0.62, fy, 0), (900, fy, 0.32 * 1250), (820 * 0.62, fy, mt),
            (-820 * 0.62, fy, mt), (-900, fy, 0.32 * 1250)], 'hh_fleshwl', out=(0, -1, 0))
    door.face([(-170, fy - 4, 96), (170, fy - 4, 96), (170, fy - 4, 96 + 400), (-170, fy - 4, 96 + 400)],
              'hh_jawdoor', out=(0, -1, 0), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # The lower jaw: a low bone slab with a step up to the door.
    lm.box(p, -720, -1900, -SKIRT, 720, fy, 96, 'hh_fleshwl', top='hh_fleshfl')
    # Lane ST (2026-11-27): the chin slopes into the ground, a ramp onto the jaw (its 96 edge over the land needed a
    # jump), from 24 under the ground line 500 out.
    y0, z0 = -2400.0, -24.0
    p.face([(-720, y0, z0), (720, y0, z0), (720, -1900, 96), (-720, -1900, 96)], 'hh_fleshfl',
           out=(0, z0 - 96, -1900 - y0))
    for x, f in ((-720, -1), (720, 1)):
        p.face([(x, y0, -SKIRT), (x, -1900, -SKIRT), (x, -1900, 96), (x, y0, z0)], 'hh_fleshwl', out=(f, 0, 0))
    p.face([(-720, y0, -SKIRT), (720, y0, -SKIRT), (720, y0, z0), (-720, y0, z0)], 'hh_fleshwl', out=(0, -1, 0))
    # Cheek walls under the snout's sides, so the mouth is a cave; bone struts in front of them.
    for s in (-1, 1):
        x0, x1 = sorted((s * 560, s * 700))
        lm.box(p, x0, -1150, 96, x1, fy, mt + 10, 'hh_fleshwl', top='hh_fleshwl')
        lm.rib(p, [(s * 720, -1250, 60), (s * 760, -1180, 380), (s * 700, -1100, mt + 40)], [110, 90, 110],
               [100, 90, 100], (1, 0, 0), mat='hh_bone')
    # Teeth: hanging from the snout's rim and rising from the jaw.
    teeth = lm.Part('skull_teeth')
    # Long fangs (the paint-over's): along both sides of the snout's rim and across its front.
    for k in range(5):
        t = k / 4
        y = -1820 + t * 620
        for s in (-1, 1):
            x = s * (370 - 50 * (1 - t))
            lm.pyramid(teeth, [(x - 70, y - 70, mt), (x + 70, y - 70, mt), (x, y + 70, mt)],
                       (x * 0.92, y, mt - 380 + 90 * (k % 2)), 'hh_horn')
    for x in (-150, 150):
        lm.pyramid(teeth, [(x - 70, -1880, mt + 40), (x + 70, -1880, mt + 40), (x, -1760, mt + 40)],
                   (x, -1840, mt - 420), 'hh_horn')
    for x, y in ((-470, -1750), (-180, -1820), (180, -1820), (470, -1750), (-500, -1300), (500, -1300)):
        lm.pyramid(teeth, [(x - 65, y - 55, 96), (x + 65, y - 55, 96), (x, y + 65, 96)], (x, y, 96 + 300), 'hh_horn')
    # The cheek bone: from the snout's tip back along each side to the eye.
    for s in (-1, 1):
        lm.rib(teeth, [(s * 430, -2080, mt + 60), (s * 820, -1300, 1060), (s * 1070, -500, 1250),
                       (s * 1170, 250, 1180)], [380, 350, 310, 240], [220, 200, 180, 150], (s, 0, 0), mat='hh_bone')
    # Dark eye sockets on the flanks (inset faces just off the surface).
    for s in (-1, 1):
        cx, cz, cy = s * 1045, 860, 320
        pts = [(cx + s * 12, cy + 300 * math.cos(a), cz + 230 * math.sin(a)) for a in
               (2 * math.pi * k / 7 for k in range(7))]
        p.face(pts, 'hh_fleshcm', out=(s, 0, 0))
    # A crest of chitin plates along the top, and two horns swept back.
    # A crest of chitin fins along the snout and the top, the tallest over the brow.
    crest = [(-1750, 830, 160, 90), (-1300, 1010, 220, 130), (-800, 1220, 300, 160), (-250, 1530, 520, 220),
             (350, 1540, 380, 200), (950, 1440, 300, 170)]
    for y, z, h, w in crest:
        lm.pyramid(teeth, [(-w, y - 230, z - 20), (w, y - 230, z - 20), (0, y + 260, z - 20)], (0, y + 260, z + h),
                   'hh_chitpan')
    for s in (-1, 1):
        lm.tusk2(teeth, (s * 700, 600, 1300), (s * 1900, 1500, 1500), (s * 1300, 2900, 2400), 170, steps=6)
    lm.export(os.path.join(OUTDIR, 'ossuary_skull.glb'), [p, teeth, door])


def gullet():
    """A deep ringed throat (the paint-over's): a funnel lip of calm flesh with teeth, a long tunnel of dark flesh
    ringed with bone and lit from within by a bile channel on its floor, the iris at its back; the mound behind."""
    p = lm.Part('gullet')
    door = lm.Part('door')
    y0, depth = -700.0, 1500.0
    outer = lm.arch_points(0, 0, 580, 280, 940, steps=4, pointed=False)
    inner = lm.arch_points(0, 0, 380, 250, 660, steps=4, pointed=False)
    yb = lm.portal(p, 0, y0, 0, outer, inner, depth, frame='hh_fleshcm', reveal='hh_fleshfl', back='hh_fleshwl',
                   door=door, door_mat='hh_iris', door_size=(400, 400), side='hh_fleshwl', funnel=220)
    lm.teeth_round(p, inner, 0, 250, y0 + 214, size=50, length=160, mat='hh_horn')
    # Bone rings inside the throat, set into its wall.
    rings = lm.Part('gullet_rings')
    for y in (-180, 200, 560):
        ring = []
        for x, z in inner:
            dx, dz = x, z - 250
            dd = math.hypot(dx, dz) or 1.0
            ring.append((x - dx / dd * 35, y, max(0.0, z - dz / dd * 35)))
        lm.rib(rings, ring, [90] * len(ring), [120] * len(ring), (0, 1, 0), mat='hh_bone')
    # The bile channel down the throat's floor: the only light inside.
    p.face([(-380, y0 + 220, 4), (380, y0 + 220, 4), (380, yb, 4), (-380, yb, 4)], 'hh_fleshfl', out=(0, 0, 1))
    p.face([(-70, y0 + 320, 8), (70, y0 + 320, 8), (70, yb - 10, 8), (-70, yb - 10, 8)], 'hh_lavacrt', out=(0, 0, 1))
    # The mound behind the throat's back (y = yb), so it never fills the throat.
    lm.blob(p, 0, yb + 1100, -SKIRT, 1200, 1100, 900 + SKIRT, 'hh_fleshwl', sides=9, rings=3, seed=11, rot=0.2)
    # The approach: a low apron of trodden flesh out to the l-camera's ground, so the map's scatter (which keeps
    # clear of structures) leaves the throat's mouth open to the approach.
    apron = [(-900, y0 - 3300), (900, y0 - 3300), (700, y0), (-700, y0)]
    lm.prism(p, apron, -SKIRT, 6, 'hh_fleshfl', top='hh_fleshfl')
    # Bone hoops over the throat's outside, and ribs of the creature arching out of the mound.
    hoops = lm.Part('gullet_hoops')
    for k, y in enumerate((-520, 0, 520)):
        r = 680 + 30 * k
        spine = [(r * math.cos(a), y, max(-20, 300 + r * 0.95 * math.sin(a))) for a in
                 (math.pi * j / 6 for j in range(7))]
        spine[0] = (r, y, -40)
        spine[-1] = (-r, y, -40)
        lm.rib(hoops, spine, [130] * 7, [120] * 7, (0, 1, 0), mat='hh_bone')
    for s in (-1, 1):
        y = yb + 800
        lm.tusk2(hoops, (s * 1000, y, 200), (s * 1250, y + 100, 1300), (s * 380, y + 200, 1450), 95, steps=5)
    lm.export(os.path.join(OUTDIR, 'gullet_throat.glb'), [p, rings, hoops, door])


def spawning():
    p = lm.Part('mound')
    door = lm.Part('door')
    rs = lm.blob(p, 0, 900, -SKIRT, 1600, 1350, 1150 + SKIRT, 'hh_chitpan', sides=10, rings=3, seed=21, rot=0.15,
                 jitter=0.08)
    # Crest plates over the top.
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        cx, cy = 420 * math.cos(a), 900 + 360 * math.sin(a)
        lm.pyramid(p, [(cx - 220, cy - 150, 900), (cx + 220, cy - 150, 900), (cx, cy + 220, 900)],
                   (cx * 1.3, cy + (cy - 900) * 0.3, 1450), 'hh_chitpan')
    # The bone arch and the iris door, standing out of the mound's front.
    # A thick bone arch (the paint-over's): 320 of bone round the opening, 420 deep.
    outer = lm.arch_points(0, 0, 680, 380, 1080, steps=4, pointed=False)
    inner = lm.arch_points(0, 0, 360, 330, 700, steps=4, pointed=False)
    lm.portal(p, 0, -900, 0, outer, inner, 420, frame='hh_bone', reveal='hh_chitgir', back='hh_fleshwl',
              door=door, door_mat='hh_iris', door_size=(480, 480), side='hh_chitpan')
    horns = lm.Part('mound_horns')
    for s in (-1, 1):
        lm.tusk2(horns, (s * 760, -880, -30), (s * 1020, -1000, 1000), (s * 300, -980, 1380), 120, steps=5)
        lm.tusk2(horns, (s * 1350, 400, 300), (s * 2000, 300, 1100), (s * 1500, 0, 1700), 120, steps=5)
    lm.export(os.path.join(OUTDIR, 'spawning_mound.glb'), [p, horns, door])


skull()
gullet()
spawning()
