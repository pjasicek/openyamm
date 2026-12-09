"""Wave 2's structures (lane P, route S; P_INVENTORY.md section 1; read by Map Studio through the hook). Frame: map
units, x across, y the depth (front, door or deck side at -y), z up from the ground line; faces convex and flat.

- kr_apiary_spire, kr_apiary_spire_door (view first_v5_apiary): comb spires 3,584 tall, twelve-sided, a drum 640 tall
  then eight bulging tiers parted by recessed honey-gold seams (kr_cbwax), the tip rounded. Plain: 1,280 across;
  door: 1,600 across with D05's door (mesh `door`, kr_cbdoor 448 x 896) in a propolis portal on its south facet, the
  door's face 820 south of the origin. Skirt 64. Two breakable wax caps each (the hook's slots, below).
- kr_wax_cap: one capped comb cell (80 hit points), a hexagonal plug 320 across standing 48 proud of a drum facet.
- kr_aqueduct (view first_v4_aqueduct): an arcade 1,280 deep along the north wall's foot, bays of 1,024 (an arch 640
  wide, sprung at 448, apex 832, each a niche back to the hull face), its walk at 1,152 with a parapet, west run from
  -4,096 to -1,024 and east run from 1,024 to 6,144 along x (the origin at the fall's foot on the face line; the gap
  over the fall), the bay from 2,048 to 3,072 left out: it is kr_aqueduct_pier.
- kr_aqueduct_pier: that bay with its cracked, leaning pier (400 hit points); kr_aqueduct_fallen: its arch fallen,
  a slab from the land in front up to the walk's level across the gap (shown by event when the pier breaks).
- kr_hull_wall_aqueduct: the hull module (six cells) with the aqueduct's mouth at its middle: an opening 1,280 wide
  and 1,024 tall whose sill is 1,472 over the module's foot (the fall's top water at 1,536), a recess 352 deep, a
  surround 128 wide standing 96 proud.
- kr_lock_wall (6 cells), _c1 to _c5 and _c5h (5.5): the Season Lock wall, 3,072 tall, its body 768 behind the face.
- kr_lock_gate: the gate house over six cells (3,072): two rounded towers to 3,584, the gate opening 2,048 x 2,048
  in the middle with an inner pressure gate 1,024 back (kr_ragate), and the river's sluice culvert (448 wide) in its
  +x cell. kr_lock_gate_door: the two gate leaves (2,048 x 2,048), a structure of their own that an event hides after
  Spring's Almanac.
- kr_aviary_dome, kr_aviary_dome_glass (view first_v9_lilymere): the Aviary's sealed dome 5,120 across and 3,840
  tall: a tiled dado, a glazed drum to 1,280, a ribbed dome, a lantern on top; its door (mesh `door`, kr_ghgate) at
  -y; the glazing (kr_ghpane, graded alpha) the hook places as `<id>_glass`, translucent.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
lm.SIZES.update({'kr_cbspir': (256, 256), 'kr_cbwax': (256, 256), 'kr_cbprop': (256, 256), 'kr_cbdoor': (256, 256),
                 'kr_cbcap': (256, 256), 'kr_racalm': (256, 256), 'kr_ragate': (256, 256), 'kr_lockgt': (256, 256),
                 'kr_ghdado': (256, 256), 'kr_ghgate': (256, 256), 'kr_skybrk': (256, 256)})


def out(name):
    return os.path.join(OUTDIR, name + '.glb')


def V(x, y, z):
    return (float(x), float(y), float(z))


# ------------------------------------------------------------------------------------------------------- the spires
SPIRE, SEAM, PROP, CBDOOR = 'kr_cbspir', 'kr_cbwax', 'kr_cbprop', 'kr_cbdoor'
SIDES = 12
ROT = math.pi / SIDES          # facets centred on 0, 30, ... degrees: one faces -y (the door's)
H_SPIRE, DRUM = 3584.0, 640.0


def spire_radius(r0, z):
    t = (z - DRUM) / (H_SPIRE - DRUM)
    return r0 * max(0.06, (1.0 - t) ** 0.72)


def spire(name, r0, door=False):
    body, dpart = lm.Part('spire'), lm.Part('door')
    ring = lambda z, r: lm.ngon(0, 0, z, r, SIDES, ROT)           # noqa: E731
    # plinth and drum
    lm.loft(body, [ring(-64, r0 + 40), ring(96, r0 + 40)], PROP)
    # the plinth's top ledge as a band leaning in to the drum (no flat ring face in one plane with anything)
    lm.loft(body, [ring(96, r0 + 40), ring(136, r0)], PROP)
    lm.loft(body, [ring(136, r0), ring(DRUM, r0)], SPIRE)
    # tiers: a recessed seam, a bulge, a waist
    n = 8
    zt = [DRUM + k * (H_SPIRE - DRUM - 260) / n for k in range(n + 1)]
    rings = [ring(DRUM, r0)]
    mats = []
    for k in range(n):
        a, d = zt[k], zt[k + 1]
        h = d - a
        rings.append(ring(a + 56, spire_radius(r0, a) * 0.93))
        mats.append(SEAM)
        rings.append(ring(a + 0.55 * h, spire_radius(r0, a + 0.55 * h) * 1.04))
        mats.append(SPIRE)
        rings.append(ring(d, spire_radius(r0, d) * 0.95))
        mats.append(SPIRE)
    lm.loft(body, rings, mats)
    # the rounded tip
    ztop = zt[-1]
    r_last = spire_radius(r0, ztop) * 0.95
    tip = [ring(ztop + 110, r_last * 0.7), ring(ztop + 200, r_last * 0.35)]
    lm.loft(body, [rings[-1]] + tip, SPIRE)
    lm.pyramid(body, tip[-1], (0, 0, H_SPIRE), SPIRE)
    if door:
        # a propolis portal block on the south facet, its front 200 proud; the door at its back
        f = r0 * math.cos(math.pi / SIDES)
        y_front = -f - 200.0
        outer = lm.arch_points(0.0, -64.0, 384.0, 700.0, 1100.0, steps=4)
        inner = lm.arch_points(0.0, -64.0, 224.0, 620.0, 896.0, steps=4)
        # the block round the portal: its front face with the opening, sides back into the drum, a sloped top
        hw, top = 448.0, 1216.0
        first = body.count()
        lm.wall_with_opening(body, -hw, hw, y_front, -64.0, top, outer, SPIRE, facing=-1)
        for x, s in ((-hw, -1), (hw, 1)):     # (w2c: the block in the spire's comb, its frame dark propolis)
            body.face([(x, y_front, -64), (x, -f + 120, -64), (x, -f + 120, top + 120), (x, y_front, top)], SPIRE,
                      out=(s, 0, 0))
        body.face([(-hw, y_front, top), (hw, y_front, top), (hw, -f + 120, top + 120), (-hw, -f + 120, top + 120)],
                  SEAM, out=(0, -1, 3))
        yb = lm.portal(body, 0.0, y_front, -64.0, outer, inner, 160.0, frame=PROP, reveal=PROP, back=None, side=PROP)
        lm.unjoin_halves(body, first, body.count())
        dpart.face([(x, yb - 4.0, z) for x, z in inner], CBDOOR, out=(0, -1, 0),
                   uvs=[((x + 224.0) / 448.0, (z + 64.0) / 960.0) for x, z in inner])
    lm.export(out(name), [body, dpart] if door else [body])


# The wax caps: on the drum's facets at -60 and -120 degrees (south-east and south-west), their middle 360 up.
CAP_ANGLES = (-60.0, -120.0)
CAP_Z = 360.0


def wax_cap():
    p = lm.Part('cap')
    # a hexagonal plug: front (y -48) and back (y +16, inside the drum), six sides; modelled facing -y
    hexa = [(160 * math.cos(math.radians(30 + 60 * i)), 160 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    front = [(x, -48.0, z + 160.0) for x, z in hexa]
    back = [(x * 0.92, 16.0, z * 0.92 + 160.0) for x, z in hexa]
    p.face(front, 'kr_cbcap', out=(0, -1, 0), uvs=[((x + 160) / 320, z / 320) for x, _, z in front])
    p.face(list(reversed(back)), SEAM, out=(0, 1, 0))
    for i in range(6):
        j = (i + 1) % 6
        q = [front[i], front[j], back[j], back[i]]
        lm.split_quad(p, *q, SEAM, lm.centroid(q) - lm.Vector((0, 0, 160.0)))
    lm.export(out('kr_wax_cap'), [p])


# ----------------------------------------------------------------------------------------------------- the aqueduct
STONE, TRIM, CALM = 'kr_racalm', 'kr_hulltr', 'kr_racalm'
DEPTH, WALK, PARAPET = 1280.0, 1152.0, 192.0
SPRING, APEX, OPEN = 560.0, 960.0, 640.0      # (w2c: taller arches, as first_v4)
BAY = 1024.0
WEST = (-4096.0, -1024.0)
EAST = (1024.0, 6144.0)
PIER_BAY = (2048.0, 3072.0)
SK = -384.0     # deep skirt: the land along the wall's foot rises toward it


def bay(p, x0, x1, crack=False):
    """One bay of the arcade between x0 and x1: the front wall (y -1,280) round an arch, the arch's tunnel back to the
    hull face (y -8: never on the face's plane), the walk's top and the parapet over the front."""
    cx = (x0 + x1) / 2
    yf, yb = -DEPTH, -8.0
    outline = lm.arch_points(cx, SK, OPEN / 2, SPRING, APEX, steps=4, pointed=False)
    lm.wall_with_opening(p, x0, x1, yf, SK, WALK, outline, STONE, facing=-1)
    # the tunnel: jambs and soffit from the front back to the hull face
    for (xa, za), (xb, zb) in zip(outline[:-1], outline[1:]):
        if abs(xa - xb) < 0.5 and abs(za - zb) < 0.5:
            continue
        nx, nz = -(zb - za), (xb - xa)
        if nx * (cx - (xa + xb) / 2) + nz * (SK + 1 - (za + zb) / 2) < 0:
            nx, nz = -nx, -nz
        if abs(xb - xa) < 0.5:
            nx, nz = (1.0 if xa < cx else -1.0), 0.0
        p.face([(xa, yf, za), (xb, yf, zb), (xb, yb, zb), (xa, yb, za)], STONE, out=(nx, 0, nz))
    # the walk (from the parapet's back to the face) and the parapet: front, top, back
    p.face([(x0, yf + 96, WALK), (x1, yf + 96, WALK), (x1, yb, WALK), (x0, yb, WALK)], CALM, out=(0, 0, 1))
    p.face([(x0, yf - 32, WALK - 96), (x1, yf - 32, WALK - 96), (x1, yf - 32, WALK + PARAPET),
            (x0, yf - 32, WALK + PARAPET)], TRIM, out=(0, -1, 0))
    p.face([(x0, yf - 32, WALK + PARAPET), (x1, yf - 32, WALK + PARAPET), (x1, yf + 96, WALK + PARAPET),
            (x0, yf + 96, WALK + PARAPET)], TRIM, out=(0, 0, 1))
    p.face([(x0, yf + 96, WALK), (x1, yf + 96, WALK), (x1, yf + 96, WALK + PARAPET), (x0, yf + 96, WALK + PARAPET)],
           TRIM, out=(0, 1, 0))
    p.face([(x0, yf - 32, WALK - 96), (x1, yf - 32, WALK - 96), (x1, yf, WALK - 96), (x0, yf, WALK - 96)], TRIM,
           out=(0, 0, -1))
    # a pilaster on the bay's west pier's front (the painting's piers stand proud), 192 wide, 64 proud; a run's last
    # pier takes its own (pilaster()), so no two pilasters ever lie on each other
    if not crack:
        pilaster(p, x0)


def pilaster(p, x):
    lm.box(p, x - 96, -DEPTH - 64, SK, x + 96, -DEPTH, WALK - 96, STONE, top=STONE)


def run_ends(p, x, facing):
    """The arcade's end face at x (where a run stops: at the fall's gap or its far end), facing -x or +x."""
    yf, yb = -DEPTH - 32, -8.0
    pts = [(x, yf, SK), (x, yb, SK), (x, yb, WALK + PARAPET), (x, yf, WALK + PARAPET)]
    p.face(pts, STONE, out=(facing, 0, 0))


def aqueduct():
    west, east = lm.Part('west'), lm.Part('east')
    for part, (a, b) in ((west, WEST), (east, EAST)):
        x = a
        while x < b - 1:
            if not (abs(x - PIER_BAY[0]) < 1):
                bay(part, x, x + BAY)
            x += BAY
        pilaster(part, b)
        run_ends(part, a, -1)
        run_ends(part, b, 1)
    # the pier bay's neighbours close against it (hidden inside it until it breaks)
    run_ends(east, PIER_BAY[0] - 2.0, 1)
    run_ends(east, PIER_BAY[1] + 2.0, -1)
    lm.export(out('kr_aqueduct'), [west, east])
    # the pier bay: its west pier leans and is cracked (a leaning buttress before it)
    pier = lm.Part('pier')
    bay(pier, PIER_BAY[0], PIER_BAY[1], crack=True)
    x = PIER_BAY[0]
    lean = 180.0
    base = [(x - 128, -DEPTH - 96, SK), (x + 128, -DEPTH - 96, SK), (x + 128, -DEPTH + 64, SK), (x - 128, -DEPTH + 64, SK)]
    top = [(px + lean, py - 40, WALK - 64) for px, py, _ in base]
    lm.loft(pier, [base, top], STONE, cap_top=STONE)
    lm.export(out('kr_aqueduct_pier'), [pier])
    # the fallen arch: a slab from the land in front up to the walk's level across the gap, and two broken blocks
    fallen = lm.Part('fallen')
    x0, x1 = PIER_BAY[0] + 24, PIER_BAY[1] - 24
    lo_y, hi_y = -DEPTH - 2304.0, -DEPTH + 256.0
    t = 96.0
    a = [(x0, lo_y, -48), (x1, lo_y, -48), (x1, hi_y, WALK - 8), (x0, hi_y, WALK - 8)]
    b = [(px, py, pz - t) for px, py, pz in a]
    fallen.face(a, STONE, out=(0, -1, 2))
    fallen.face(list(reversed(b)), STONE, out=(0, 1, -2))
    for i in range(4):
        j = (i + 1) % 4
        q = [a[i], a[j], b[j], b[i]]
        fallen.face(q, STONE, out=lm.centroid(q) - lm.centroid(a + b))
    # the slab's head rests on a plinth of rubble at the walk's level (to the face)
    lm.box(fallen, x0, hi_y, SK, x1, -8.0, WALK - 8 - t, STONE, top=STONE)
    lm.box(fallen, x0 - 200, lo_y - 420, SK, x0 + 260, lo_y - 60, 180, STONE, top=STONE)
    lm.box(fallen, x1 - 300, lo_y - 300, SK, x1 + 160, lo_y + 120, 120, STONE, top=STONE)
    lm.export(out('kr_aqueduct_fallen'), [fallen])


def aqueduct_wall():
    """The hull module with the mouth at its middle (kr_hull_wall's courses, models/hull_wall.py)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    H, D, SKIRT, PL, TRIM_Z, CORNICE = 4096.0, 384.0, 512.0, 256.0, (1408.0, 1536.0), 3840.0
    L = 3072.0
    X0, X1 = -L / 2, L / 2
    p = lm.Part('kr_hull_wall_aqueduct')
    hw, sill, top, recess, frame = 640.0, 1472.0, 2496.0, 352.0, 128.0
    # plinth (64 proud) and moss band, as the module
    p.face([(X0, -64, -SKIRT), (X1, -64, -SKIRT), (X1, -64, PL), (X0, -64, PL)], 'kr_hulltr', out=(0, -1, 0))
    p.face([(X0, -64, PL), (X1, -64, PL), (X1, 0, PL), (X0, 0, PL)], 'kr_hulltr', out=(0, 0, 1))
    p.face([(X0, 0, PL), (X1, 0, PL), (X1, 0, TRIM_Z[0]), (X0, 0, TRIM_Z[0])], 'kr_hullms', out=(0, -1, 0))
    # the trim band (32 proud), broken by the surround
    for a, b in ((X0, -hw - frame), (hw + frame, X1)):
        p.face([(a, -32, TRIM_Z[0]), (b, -32, TRIM_Z[0]), (b, -32, TRIM_Z[1]), (a, -32, TRIM_Z[1])], 'kr_hulltr',
               out=(0, -1, 0))
        p.face([(a, -32, TRIM_Z[1]), (b, -32, TRIM_Z[1]), (b, 0, TRIM_Z[1]), (a, 0, TRIM_Z[1])], 'kr_hulltr',
               out=(0, 0, 1))
        p.face([(a, -32, TRIM_Z[0]), (b, -32, TRIM_Z[0]), (b, 0, TRIM_Z[0]), (a, 0, TRIM_Z[0])], 'kr_hulltr',
               out=(0, 0, -1))
    # the face from the trim band to the cornice, round the surround's outer edge
    ox0, ox1, oz0, oz1 = -hw - frame, hw + frame, sill - frame, top + frame
    p.face([(X0, 0, TRIM_Z[1]), (ox0, 0, TRIM_Z[1]), (ox0, 0, CORNICE), (X0, 0, CORNICE)], 'kr_hullpn', out=(0, -1, 0))
    p.face([(ox1, 0, TRIM_Z[1]), (X1, 0, TRIM_Z[1]), (X1, 0, CORNICE), (ox1, 0, CORNICE)], 'kr_hullpn', out=(0, -1, 0))
    p.face([(ox0, 0, oz1), (ox1, 0, oz1), (ox1, 0, CORNICE), (ox0, 0, CORNICE)], 'kr_hullpn', out=(0, -1, 0))
    # raised plates (24 proud) left and right of the surround, two courses
    for a, b in ((X0 + 16, ox0 - 48), (ox1 + 48, X1 - 16)):
        for c, d in ((TRIM_Z[1] + 32, 2672.0), (2704.0, CORNICE - 32)):
            p.face([(a, -24, c), (b, -24, c), (b, -24, d), (a, -24, d)], 'kr_hullpn', out=(0, -1, 0))
            p.face([(a, -24, d), (b, -24, d), (b, 0, d), (a, 0, d)], 'kr_hullpn', out=(0, 0, 1))
            p.face([(a, -24, c), (b, -24, c), (b, 0, c), (a, 0, c)], 'kr_hullpn', out=(0, 0, -1))
            p.face([(a, -24, c), (a, 0, c), (a, 0, d), (a, -24, d)], 'kr_hullpn', out=(-1, 0, 0))
            p.face([(b, -24, c), (b, 0, c), (b, 0, d), (b, -24, d)], 'kr_hullpn', out=(1, 0, 0))
    # the surround: a frame 128 wide, 96 proud, round the opening; its reveal back to the recess
    yf = -96.0
    p.face([(ox0, yf, oz0), (ox1, yf, oz0), (hw, yf, sill), (-hw, yf, sill)], 'kr_hulltr', out=(0, -1, 0))
    p.face([(-hw, yf, top), (hw, yf, top), (ox1, yf, oz1), (ox0, yf, oz1)], 'kr_hulltr', out=(0, -1, 0))
    p.face([(ox0, yf, oz0), (-hw, yf, sill), (-hw, yf, top), (ox0, yf, oz1)], 'kr_hulltr', out=(0, -1, 0))
    p.face([(hw, yf, sill), (ox1, yf, oz0), (ox1, yf, oz1), (hw, yf, top)], 'kr_hulltr', out=(0, -1, 0))
    for (a, b, n) in (((ox0, oz0), (ox1, oz0), (0, 0, -1)), ((ox1, oz1), (ox0, oz1), (0, 0, 1))):
        p.face([(a[0], yf, a[1]), (b[0], yf, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], 'kr_hulltr', out=n)
    for x, s in ((ox0, -1), (ox1, 1)):
        p.face([(x, yf, oz0), (x, 0, oz0), (x, 0, oz1), (x, yf, oz1)], 'kr_hulltr', out=(s, 0, 0))
    # the opening's reveal from the surround's front back into the recess, the channel floor, the dark back
    yr = recess
    p.face([(-hw, yf, sill), (hw, yf, sill), (hw, yr, sill), (-hw, yr, sill)], 'kr_hulltr', out=(0, 0, 1))
    p.face([(-hw, yf, top), (-hw, yr, top), (hw, yr, top), (hw, yf, top)], 'kr_hulltr', out=(0, 0, -1))
    p.face([(-hw, yf, sill), (-hw, yr, sill), (-hw, yr, top), (-hw, yf, top)], 'kr_hulltr', out=(1, 0, 0))
    p.face([(hw, yf, sill), (hw, yf, top), (hw, yr, top), (hw, yr, sill)], 'kr_hulltr', out=(-1, 0, 0))
    p.face([(-hw, yr, sill), (hw, yr, sill), (hw, yr, top), (-hw, yr, top)], 'kr_skybrk', out=(0, -1, 0))
    # the cornice and the top, as the module
    p.face([(X0, -96, CORNICE + 96), (X1, -96, CORNICE + 96), (X1, -96, H), (X0, -96, H)], 'kr_hulltr', out=(0, -1, 0))
    p.face([(X0, 0, CORNICE), (X1, 0, CORNICE), (X1, -96, CORNICE + 96), (X0, -96, CORNICE + 96)], 'kr_hulltr',
           out=(0, -1, -1))
    p.face([(X0, -96, H), (X1, -96, H), (X1, D, H), (X0, D, H)], 'kr_hulltr', out=(0, 0, 1))
    p.face([(-8, -520, 0), (8, -520, 0), (8, -504, 0), (-8, -504, 0)], 'kr_pivot', out=(0, 0, 1))
    lm.export(out('kr_hull_wall_aqueduct'), [p])


# ------------------------------------------------------------------------------------------- the Season Lock wall
LH, LD, LSK = 3072.0, 768.0, 512.0
L_PLINTH, L_MOSS, L_TRIM, L_CORN = 320.0, 1088.0, (1088.0, 1216.0), 2816.0


def lock_wall(halves):
    cells = halves / 2.0
    name = 'kr_lock_wall' if halves == 12 else (f'kr_lock_wall_c{int(cells)}' + ('h' if halves % 2 else ''))
    L = cells * 512.0
    X0, X1 = -L / 2, L / 2
    p = lm.Part(name)
    p.face([(X0, -96, -LSK), (X1, -96, -LSK), (X1, -96, L_PLINTH), (X0, -96, L_PLINTH)], 'kr_hulltr', out=(0, -1, 0))
    p.face([(X0, -96, L_PLINTH), (X1, -96, L_PLINTH), (X1, 0, L_PLINTH + 48), (X0, 0, L_PLINTH + 48)], 'kr_hulltr',
           out=(0, -1, 2))
    p.face([(X0, 0, L_PLINTH + 48), (X1, 0, L_PLINTH + 48), (X1, 0, L_MOSS), (X0, 0, L_MOSS)], 'kr_hullms',
           out=(0, -1, 0))
    p.face([(X0, -40, L_TRIM[0]), (X1, -40, L_TRIM[0]), (X1, -40, L_TRIM[1]), (X0, -40, L_TRIM[1])], 'kr_hulltr',
           out=(0, -1, 0))
    p.face([(X0, -40, L_TRIM[1]), (X1, -40, L_TRIM[1]), (X1, 0, L_TRIM[1]), (X0, 0, L_TRIM[1])], 'kr_hulltr',
           out=(0, 0, 1))
    p.face([(X0, -40, L_TRIM[0]), (X1, -40, L_TRIM[0]), (X1, 0, L_TRIM[0]), (X0, 0, L_TRIM[0])], 'kr_hulltr',
           out=(0, 0, -1))
    p.face([(X0, 0, L_TRIM[1]), (X1, 0, L_TRIM[1]), (X1, 0, L_CORN), (X0, 0, L_CORN)], 'kr_hullpn', out=(0, -1, 0))
    # raised plates, one course, columns of about 1,024 (the heavier wall's bigger blocks)
    ncol = max(1, round(L / 1024.0))
    step = L / ncol
    for k in range(ncol):
        a, b = X0 + k * step + 24, X0 + (k + 1) * step - 24
        c, d = L_TRIM[1] + 48, L_CORN - 48
        p.face([(a, -32, c), (b, -32, c), (b, -32, d), (a, -32, d)], 'kr_hullpn', out=(0, -1, 0))
        p.face([(a, -32, d), (b, -32, d), (b, 0, d), (a, 0, d)], 'kr_hullpn', out=(0, 0, 1))
        p.face([(a, -32, c), (b, -32, c), (b, 0, c), (a, 0, c)], 'kr_hullpn', out=(0, 0, -1))
        p.face([(a, -32, c), (a, 0, c), (a, 0, d), (a, -32, d)], 'kr_hullpn', out=(-1, 0, 0))
        p.face([(b, -32, c), (b, 0, c), (b, 0, d), (b, -32, d)], 'kr_hullpn', out=(1, 0, 0))
    # cornice 128 proud, a rounded coping (two slopes) over the body
    p.face([(X0, 0, L_CORN), (X1, 0, L_CORN), (X1, -128, L_CORN + 96), (X0, -128, L_CORN + 96)], 'kr_hulltr',
           out=(0, -1, -1))
    p.face([(X0, -128, L_CORN + 96), (X1, -128, L_CORN + 96), (X1, -128, LH - 96), (X0, -128, LH - 96)], 'kr_hulltr',
           out=(0, -1, 0))
    p.face([(X0, -128, LH - 96), (X1, -128, LH - 96), (X1, LD * 0.3, LH), (X0, LD * 0.3, LH)], 'kr_hulltr',
           out=(0, -1, 3))
    p.face([(X0, LD * 0.3, LH), (X1, LD * 0.3, LH), (X1, LD, LH - 64), (X0, LD, LH - 64)], 'kr_hulltr', out=(0, 1, 3))
    p.face([(-8, -520, 0), (8, -520, 0), (8, -504, 0), (-8, -504, 0)], 'kr_pivot', out=(0, 0, 1))
    lm.export(out(name), [p])


def lock_gate():
    body, leaves = lm.Part('gatehouse'), lm.Part('door')
    W = 3072.0
    X0, X1 = -W / 2, W / 2
    gw, gh = 1024.0, 2048.0           # the opening's half-width and height
    tw = 480.0
    # the front between the towers: a face with the gate's opening (a segmental head), from the skirt to 3,072
    head = [(-gw, -LSK)] + [(gw * math.cos(math.pi - a), gh - 160 + 160 * math.sin(math.pi - a))
                            for a in [math.pi * k / 6 for k in range(7)]] + [(gw, -LSK)]
    head[1] = (-gw, gh - 160)
    head[-2] = (gw, gh - 160)
    yfront = -192.0
    lm.wall_with_opening(body, -gw - 32, gw + 32, yfront, -LSK, LH + 256, head, 'kr_hullpn', facing=-1)
    # the opening's tunnel back to the inner gate (1,024 behind the front), the inner gate's face
    yin = yfront + 1024.0
    for (xa, za), (xb, zb) in zip(head[:-1], head[1:]):
        if abs(xa - xb) < 0.5 and abs(za - zb) < 0.5:
            continue
        nx, nz = -(zb - za), (xb - xa)
        if nx * (-(xa + xb) / 2) + nz * (-(za + zb) / 2) < 0:
            nx, nz = -nx, -nz
        if abs(xb - xa) < 0.5:
            nx, nz = (1.0 if xa < 0 else -1.0), 0.0
        body.face([(xa, yfront, za), (xb, yfront, zb), (xb, yin, zb), (xa, yin, za)], 'kr_hulltr', out=(nx, 0, nz))
    gate = [(x, yin, max(z, 0.0)) for x, z in head[1:-1]] + [(gw, yin, 0.0), (-gw, yin, 0.0)]
    body.face(gate, 'kr_ragate', out=(0, -1, 0), uvs=[((x + gw) / (2 * gw), z / gh) for x, _, z in gate])
    # a lintel band over the gate and the parapet over the middle (to 3,328)
    # (their ends run 16 into the towers: an end on a tower's side would lie back to back with it)
    # the lintel: front, top and underside only (a back face would lie on the front's plane, back to back with it)
    x0, x1, yl0, z0, z1 = -gw - 48, gw + 48, yfront - 64, gh + 96, gh + 288
    body.face([(x0, yl0, z0), (x1, yl0, z0), (x1, yl0, z1), (x0, yl0, z1)], 'kr_hulltr', out=(0, -1, 0))
    body.face([(x0, yl0, z1), (x1, yl0, z1), (x1, yfront, z1), (x0, yfront, z1)], 'kr_hulltr', out=(0, 0, 1))
    body.face([(x0, yl0, z0), (x1, yl0, z0), (x1, yfront, z0), (x0, yfront, z0)], 'kr_hulltr', out=(0, 0, -1))
    lm.box(body, -gw - 48, yfront - 48, LH + 256, gw + 48, LD, LH + 384, 'kr_hulltr', top='kr_hulltr',
           bottom='kr_hulltr')
    # the two towers (x beyond the gate): rounded fronts (half-octagons) 768 proud, to 3,584, a cap
    yc = -192.0 - 768.0 + 256.0
    for sgn in (-1, 1):
        cx = sgn * (gw + 32 + tw / 2)
        r = tw / 2
        front = [(cx + r * math.cos(a), yc + r * math.sin(a)) for a in [math.pi + math.pi * k / 4 for k in range(5)]]
        poly = [(cx - r, LD * 0.5)] + front + [(cx + r, LD * 0.5)]     # counter-clockwise from above
        if sgn < 0:
            lm.prism(body, poly, -LSK, 3584.0, 'kr_hullpn', top='kr_hulltr')
            continue
        # the +x tower stands over the river's sluice: two piers from the skirt to 448, the tower from 448 up, a dark
        # culvert back face (the stream ends here, Firstleaf (152, 92.5))
        lm.prism(body, poly, 448.0, 3584.0, 'kr_hullpn', top='kr_hulltr', bottom='kr_hulltr')
        for x0, x1 in ((cx - r, cx - r + 80), (cx + r - 80, cx + r)):
            lm.box(body, x0, yc - r, -LSK, x1, LD * 0.5, 448.0, 'kr_hulltr')
        body.face([(cx - r + 80, -160.0, -LSK), (cx + r - 80, -160.0, -LSK), (cx + r - 80, -160.0, 448.0),
                   (cx - r + 80, -160.0, 448.0)], 'kr_skybrk', out=(0, -1, 0))
    # the leaves: two leaves filling the opening, 32 in front of the inner gate's plane (hidden by an event)
    yl = yfront + 96.0
    for sgn in (-1, 1):
        xa, xb = (0.0, sgn * gw)
        lo, hi = min(xa, xb), max(xa, xb)
        pts = [(lo, yl, -32), (hi, yl, -32), (hi, yl, gh - 160), (lo, yl, gh - 160)]
        leaves.face(pts, 'kr_lockgt', out=(0, -1, 0),
                    uvs=[((x + gw) / (2 * gw), (z + 32) / (gh - 128)) for x, _, z in pts])
    # the leaves' head under the segmental arch, one piece
    arc = [(x, yl, z) for x, z in head[1:-1]]
    leaves.face(arc, 'kr_lockgt', out=(0, -1, 0), uvs=[((x + gw) / (2 * gw), (z + 32) / (gh - 128)) for x, _, z in arc])
    lm.export(out('kr_lock_gate'), [body])
    lm.export(out('kr_lock_gate_door'), [leaves])


# ---------------------------------------------------------------------------------------------- the Aviary's dome
def aviary():
    frame, glass, door = lm.Part('frame'), lm.Part('glass'), lm.Part('door')
    R, DRUM_TOP, HT = 2560.0, 1280.0, 3840.0
    N = 16
    rib, d = 48.0, 40.0
    # the dado: 384 tall, tiled, 32 proud of the glazing's line
    lm.loft(frame, [lm.ngon(0, 0, -64, R + 32, N, 0), lm.ngon(0, 0, 384, R + 32, N, 0)], 'kr_ghdado',
            cap_top='kr_ghdado')
    # meridians: the drum's posts then the dome's ribs (points along each meridian)
    lat = [384.0, DRUM_TOP] + [DRUM_TOP + (HT - DRUM_TOP - 320) * math.sin(math.radians(a)) for a in (22, 45, 67, 85)]
    rad = [R, R] + [R * math.cos(math.radians(a)) for a in (22, 45, 67, 85)]

    def pt(k, i, off=0.0):
        a = 2 * math.pi * k / N
        r = rad[i] + off
        return (r * math.cos(a), r * math.sin(a), lat[i] + (off if i >= 2 else 0.0) * 0.3)

    for k in range(N):
        a = 2 * math.pi * k / N
        tx, ty = -math.sin(a), math.cos(a)          # along the ring
        for i in range(len(lat) - 1):
            p0, p1 = pt(k, i, d), pt(k, i + 1, d)
            q0, q1 = pt(k, i, 0), pt(k, i + 1, 0)
            for s in (-1, 1):
                pa = (p0[0] + s * tx * rib / 2, p0[1] + s * ty * rib / 2, p0[2])
                pb = (p1[0] + s * tx * rib / 2, p1[1] + s * ty * rib / 2, p1[2])
                qa = (q0[0] + s * tx * rib / 2, q0[1] + s * ty * rib / 2, q0[2])
                qb = (q1[0] + s * tx * rib / 2, q1[1] + s * ty * rib / 2, q1[2])
                lm.split_quad(frame, qa, qb, pb, pa, 'kr_ghrib', (s * tx, s * ty, 0))
            fa = (p0[0] - tx * rib / 2, p0[1] - ty * rib / 2, p0[2])
            fb = (p0[0] + tx * rib / 2, p0[1] + ty * rib / 2, p0[2])
            fc = (p1[0] + tx * rib / 2, p1[1] + ty * rib / 2, p1[2])
            fd = (p1[0] - tx * rib / 2, p1[1] - ty * rib / 2, p1[2])
            lm.split_quad(frame, fa, fb, fc, fd, 'kr_ghrib', (math.cos(a), math.sin(a), 0.3))
    # rings: a band at the drum's top and at each dome latitude
    for i in (1, 2, 3):
        r_out, z = rad[i] + d, lat[i]
        ring0 = lm.ngon(0, 0, z - 32, r_out, N, 0)
        ring1 = lm.ngon(0, 0, z + 32, r_out - (8 if i >= 2 else 0), N, 0)
        lm.loft(frame, [ring0, ring1], 'kr_ghtrim')
    # the glazing: one face a bay and band, just inside the ribs' line
    for k in range(N):
        for i in range(len(lat) - 1):
            a, b = pt(k, i, -8), pt((k + 1) % N, i, -8)
            c, e = pt((k + 1) % N, i + 1, -8), pt(k, i + 1, -8)
            lm.split_quad(glass, a, b, c, e, 'kr_ghpane', lm.centroid([a, b, c, e]))
    # the cap and the lantern
    top_ring = [pt(k, len(lat) - 1, d) for k in range(N)]
    lm.loft(frame, [top_ring, lm.ngon(0, 0, HT - 260, 260, N, 0)], 'kr_ghtrim')
    lm.loft(frame, [lm.ngon(0, 0, HT - 260, 200, 8, 0), lm.ngon(0, 0, HT - 40, 200, 8, 0)], 'kr_ghrib')
    lm.pyramid(frame, lm.ngon(0, 0, HT - 40, 240, 8, 0), (0, 0, HT + 120), 'kr_ghtrim')
    # the door: a portal on the -y side through the dado and drum (sealed: K-5)
    f = (R + 32) * math.cos(math.pi / N)
    outer = lm.arch_points(0.0, -64.0, 448.0, 900.0, 1240.0, steps=4)
    inner = lm.arch_points(0.0, -64.0, 352.0, 820.0, 1120.0, steps=4)
    hw = 512.0
    y_front = -f - 160.0
    first = frame.count()
    lm.wall_with_opening(frame, -hw, hw, y_front, -64.0, 1344.0, outer, 'kr_ghtrim', facing=-1)
    for x, s in ((-hw, -1), (hw, 1)):
        frame.face([(x, y_front, -64), (x, -f + 96, -64), (x, -f + 96, 1344), (x, y_front, 1344)], 'kr_ghtrim',
                   out=(s, 0, 0))
    frame.face([(-hw, y_front, 1344), (hw, y_front, 1344), (hw, -f + 96, 1344), (-hw, -f + 96, 1344)], 'kr_ghtrim',
               out=(0, 0, 1))
    yb = lm.portal(frame, 0.0, y_front, -64.0, outer, inner, 128.0, frame='kr_ghtrim', reveal='kr_ghtrim', back=None)
    lm.unjoin_halves(frame, first, frame.count())
    door.face([(x, yb - 4.0, z) for x, z in inner], 'kr_ghgate', out=(0, -1, 0),
              uvs=[((x + 352.0) / 704.0, (z + 64.0) / 1184.0) for x, z in inner])
    lm.export(out('kr_aviary_dome'), [frame, door])
    lm.export(out('kr_aviary_dome_glass'), [glass])


spire('kr_apiary_spire', 640.0)
spire('kr_apiary_spire_door', 800.0, door=True)
wax_cap()
aqueduct()
aqueduct_wall()
for halves in (12, 2, 4, 6, 8, 10, 11):
    lock_wall(halves)
lock_gate()
aviary()
