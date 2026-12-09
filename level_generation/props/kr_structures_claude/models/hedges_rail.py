"""Kore's hedge walls and the Arrival Terrace's balustrade (lane P, route S; P_INVENTORY.md section 1):

- kr_hedge_wall: 512 long, 256 thick, 384 tall (outdoor.md "Vegetation"): solid, over the party's eye (176) so the
  Parterre is a maze. The leaf picture (kr_hedgewl) runs once up each side, so its alpha-cut top edge (outdoor faces
  cut texels at alpha 0.1 and below) ragged the hedge's crest; the flat top (kr_hedgetp) sits 32 under the crest.
  7 faces (budget 10); the two leaning fringe faces of wave 0 are gone (they read as dashed lines from afar).
- kr_hedge_wall_thin: the breakable thin hedge (120 hit points, a structure of its own): the same panel 192 thick
  with brown, sparse leaves (kr_hedgebr).
- kr_terrace_rail (and kr_terrace_rail_l<length>, 256 to 1,536 in steps of 64, each with an _ns twin): one
  balustrade module about 100 tall (waist height; since stint 4 an invisible plane to 256 stops the party, which steps 128): its post
  at the start, plinth, balusters every 128, a top rail and an invisible collision plane (material kr_railblk,
  mapped invisible by the hook) so nobody slips between the balusters; the bars end open inside the next post, so
  neighbours never overlap (stint 2, after lane O's kr_p1 round 2). kr_terrace_rail_post closes a run;
  kr_terrace_rail_s<drop> are the ramp's one-cell modules.

Frame: map units, x along the panel, symmetric about y = 0, z up from the ground line, a skirt below it (place with
raise = -skirt). The lift door's frame is wave 1.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
HEDGE_SKIRT = 32.0
RAIL_SKIRT = 64.0


def hedge(name, thick, side_mat, top_mat, crest_drop=88.0):
    """crest_drop: the flat top's depth under the panel's 384. The _ns variants (north-south panels) sit 8 lower,
    so where two panels cross at a corner their tops do not lie in one plane (Studio: z-fighting).
    Stint 3 (lane O's round 3d, the dashed lines over the hedges): lane T's side pictures are fully transparent in
    their top tenth and ragged to a fifth (kr_hedgewl: opaque from z 301; kr_hedgebr: from z 280), so a top at 352
    floated over the leaves and read, edge-on, as a dark line with sky under it. The top now lies under the leaves'
    solid edge (296; the thin hedge 272), and the ragged crest rises over it."""
    p = lm.Part(name)
    L, H = 512.0, 384.0
    x0, x1, y0, y1, z0 = -L / 2, L / 2, -thick / 2, thick / 2, -HEDGE_SKIRT
    crest = H - crest_drop

    def side_uv(pts, along):
        # u along the panel by world distance (256 a repeat), v once over the whole height.
        return [((pt[along] - (x0 if along == 0 else y0)) / 256.0, (pt[2] - z0) / (H - z0)) for pt in pts]

    for y, s in ((y0, -1), (y1, 1)):
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, H), (x0, y, H)]
        p.face(pts, side_mat, out=(0, s, 0), uvs=side_uv(pts, 0))
    for x, s in ((x0, -1), (x1, 1)):
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, H), (x, y0, H)]
        p.face(pts, side_mat, out=(s, 0, 0), uvs=side_uv(pts, 1))
    p.face([(x0, y0, crest), (x1, y0, crest), (x1, y1, crest), (x0, y1, crest)], top_mat, out=(0, 0, 1))
    # (stint 2) No fringe faces: seen edge-on from middle distance their alpha-cut leaves broke into dashed lines
    # over the hedge tops (lane O's kr_p1 round 3, station D); the sides' own ragged crest stays.
    lm.export(os.path.join(OUTDIR, name + '.glb'), [p])


def bar(p, xa, xb, y0, y1, z0, z1, mat, bottom=False):
    """A rail bar along x with open ends (its ends lie inside the posts): front, back, top (and bottom)."""
    p.face([(xa, y0, z0), (xb, y0, z0), (xb, y0, z1), (xa, y0, z1)], mat, out=(0, -1, 0))
    p.face([(xa, y1, z0), (xb, y1, z0), (xb, y1, z1), (xa, y1, z1)], mat, out=(0, 1, 0))
    p.face([(xa, y0, z1), (xb, y0, z1), (xb, y1, z1), (xa, y1, z1)], mat, out=(0, 0, 1))
    if bottom:
        p.face([(xa, y0, z0), (xb, y0, z0), (xb, y1, z0), (xa, y1, z0)], mat, out=(0, 0, -1))


# Balustrade, stint 3 (the orchestrator's read of Firstleaf round 1 against first_v1_arrival and first_v2: "a cream
# balustrade with oval openings and a moss-softened coping, close and low"; the first one read blocky and grey): a
# plinth, a band pierced by elongated octagonal openings every 160 and a wider coping whose top is the mossy panel
# (kr_hullms). No balusters, no invisible plane (the openings are too small to pass).
# Stint 4 (the orchestrator, from Firstleaf round 2: "waist height, as first_v1_arrival paints it"; at 160 an eye at
# its true 176 saw no valley): about 100 tall, and an invisible plane (kr_railblk) along its middle from the coping
# to 256, so the party (which steps 128) cannot climb over it.
PLINTH, BAND, COPE = 24.0, 76.0, 100.0          # tops over the ground line
HOLE_W, HOLE_H, HOLE_C, HOLE_STEP = 112.0, 32.0, 10.0, 160.0
BLOCK_TOP = 256.0


def band_with_holes(p, xa, xb, y, out_y, zb, zt, holes, mat):
    """The band's face on the plane y between xa..xb, zb..zt, cut by octagonal holes centred at (cx, zc): convex
    strips (between holes, and over and under each hole's three spans)."""
    xs = [xa]
    pieces = []
    for cx, zc in holes:
        h, c, v = HOLE_W / 2, HOLE_C, HOLE_H / 2
        x0, x1, x2, x3 = cx - h, cx - h + c, cx + h - c, cx + h
        pieces.append((xs[-1], x0))
        # under and over the hole's three spans
        for (pa, pb, za, zb2) in ((x0, x1, zc - v + c, zc - v), (x1, x2, zc - v, zc - v), (x2, x3, zc - v, zc - v + c)):
            p.face([(pa, y, zb), (pb, y, zb), (pb, y, zb2), (pa, y, za)], mat, out=(0, out_y, 0))
        for (pa, pb, za, zb2) in ((x0, x1, zc + v - c, zc + v), (x1, x2, zc + v, zc + v), (x2, x3, zc + v, zc + v - c)):
            p.face([(pa, y, za), (pb, y, zb2), (pb, y, zt), (pa, y, zt)], mat, out=(0, out_y, 0))
        xs.append(x3)
    pieces.append((xs[-1], xb))
    for pa, pb in pieces:
        if pb - pa > 1:
            p.face([(pa, y, zb), (pb, y, zb), (pb, y, zt), (pa, y, zt)], mat, out=(0, out_y, 0))


def hole_reveals(p, holes, y0, y1, mat):
    for cx, zc in holes:
        h, c, v = HOLE_W / 2, HOLE_C, HOLE_H / 2
        ring = [(cx - h + c, zc - v), (cx + h - c, zc - v), (cx + h, zc - v + c), (cx + h, zc + v - c),
                (cx + h - c, zc + v), (cx - h + c, zc + v), (cx - h, zc + v - c), (cx - h, zc - v + c)]
        for (xa, za), (xb, zb) in zip(ring, ring[1:] + ring[:1]):
            nx, nz = -(zb - za), (xb - xa)      # into the hole's middle
            if nx * (cx - (xa + xb) / 2) + nz * (zc - (za + zb) / 2) < 0:
                nx, nz = -nx, -nz
            p.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], mat, out=(nx, 0, nz))


def rail(length, ns=False, name=None):
    """A level balustrade module (neighbours never overlap). The model's x runs from its own post's middle
    (-length / 2) to the next post's middle (+length / 2): its post (128 square, to 176) stands at the start; the
    plinth, the pierced band and the coping run from the post to +length / 2 and end open inside the next module's
    post (or the run's closing post, kr_terrace_rail_post). A module's +x points along its line. `ns`: the variant for
    lines running north-south, everything but the post 8 lower, so where two lines meet in a corner post their faces
    never lie in one plane (as the hedges' _ns)."""
    name = name or f"kr_terrace_rail_l{int(length)}" + ('_ns' if ns else '')
    p = lm.Part(name)
    L, z0, dz = float(length), -RAIL_SKIRT, (8.0 if ns else 0.0)
    xs, xe = -L / 2, L / 2
    lm.box(p, xs - 64, -64, z0, xs + 64, 64, COPE + 8, 'kr_hullpn', top='kr_hullms')
    bar(p, xs + 64, xe, -48, 48, z0, PLINTH - dz, 'kr_hullpn')
    # the invisible plane from post middle to post middle (neighbours meet edge to edge, never overlap)
    p.face([(xs, 0.0, COPE - dz), (xe, 0.0, COPE - dz), (xe, 0.0, BLOCK_TOP - dz), (xs, 0.0, BLOCK_TOP - dz)],
           'kr_railblk', out=(0, -1, 0))
    a, b = xs + 64, xe - 64
    n = max(0, int((b - a - 48 + 48) // HOLE_STEP))
    first = (a + b) / 2 - (n - 1) * HOLE_STEP / 2
    holes = [(first + k * HOLE_STEP, (PLINTH + BAND) / 2 - dz) for k in range(n)]
    for y, s in ((-40.0, -1), (40.0, 1)):
        band_with_holes(p, xs + 64, xe, y, s, PLINTH - dz, BAND - dz, holes, 'kr_hullpn')
    hole_reveals(p, holes, -40.0, 40.0, 'kr_hulltr')
    # the coping: wider than the band, its top the mossy panel, its sides and underside the trim
    xa = xs + 64
    p.face([(xa, -56, COPE - dz), (xe, -56, COPE - dz), (xe, 56, COPE - dz), (xa, 56, COPE - dz)], 'kr_hullms',
           out=(0, 0, 1))
    for y, s in ((-56.0, -1), (56.0, 1)):
        p.face([(xa, y, BAND - dz), (xe, y, BAND - dz), (xe, y, COPE - dz), (xa, y, COPE - dz)], 'kr_hulltr',
               out=(0, s, 0))
    for (ya, yb) in ((-56.0, -40.0), (40.0, 56.0)):
        p.face([(xa, ya, BAND - dz), (xe, ya, BAND - dz), (xe, yb, BAND - dz), (xa, yb, BAND - dz)], 'kr_hulltr',
               out=(0, 0, -1))
    lm.export(os.path.join(OUTDIR, name + '.glb'), [p])


def rail_post():
    """The post that closes a run of modules (128 square, to 176, origin at its middle)."""
    p = lm.Part('kr_terrace_rail_post')
    lm.box(p, -64, -64, -RAIL_SKIRT, 64, 64, COPE + 8, 'kr_hullpn', top='kr_hullms')
    lm.export(os.path.join(OUTDIR, 'kr_terrace_rail_post.glb'), [p])


hedge('kr_hedge_wall', 256.0, 'kr_hedgewl', 'kr_hedgetp', crest_drop=88.0)
hedge('kr_hedge_wall_thin', 192.0, 'kr_hedgebr', 'kr_hedgebr', crest_drop=112.0)
hedge('kr_hedge_wall_ns', 256.0, 'kr_hedgewl', 'kr_hedgetp', crest_drop=96.0)
hedge('kr_hedge_wall_thin_ns', 192.0, 'kr_hedgebr', 'kr_hedgebr', crest_drop=120.0)
def rail_slope(drop, ns=False):
    """One cell of parapet down a ramp: 512 from its post's middle to the next's, falling `drop` toward +x
    (kr_terrace_rail_s<drop>, drops 0 and 32 to 256 in steps of 32; the hook picks the nearest to the land under it
    and turns it downhill). Its upright post (128 square) at the start; a solid sloped wall (the painting's ramp walls
    have no openings) and the mossy coping follow the slope and end open inside the next post. `ns`: 8 lower."""
    name = f'kr_terrace_rail_s{drop}' + ('_ns' if ns else '')
    p = lm.Part(name)
    L, dz = 512.0, (8.0 if ns else 0.0)
    xs, xe = -L / 2, L / 2

    def g(x):
        return -drop * ((x - xs) / L) + drop / 2

    def slab(xa, xb, za, zb, y0, y1, side, top, bottom=None):
        a0, a1, b0, b1 = g(xa) + za, g(xa) + zb, g(xb) + za, g(xb) + zb
        p.face([(xa, y0, a0), (xb, y0, b0), (xb, y0, b1), (xa, y0, a1)], side, out=(0, -1, 0))
        p.face([(xa, y1, a0), (xb, y1, b0), (xb, y1, b1), (xa, y1, a1)], side, out=(0, 1, 0))
        p.face([(xa, y0, a1), (xb, y0, b1), (xb, y1, b1), (xa, y1, a1)], top, out=(0, 0, 1))
        if bottom:
            for (ya, yb) in ((y0, -44.0), (44.0, y1)):
                p.face([(xa, ya, a0), (xb, ya, b0), (xb, yb, b0), (xa, yb, a0)], bottom, out=(0, 0, -1))

    xa = xs + 64
    p.face([(xs, 0.0, g(xs) + COPE - dz), (xe, 0.0, g(xe) + COPE - dz), (xe, 0.0, g(xe) + BLOCK_TOP - dz),
            (xs, 0.0, g(xs) + BLOCK_TOP - dz)], 'kr_railblk', out=(0, -1, 0))
    slab(xa, xe, -RAIL_SKIRT, BAND - dz, -44, 44, 'kr_hullpn', 'kr_hullpn')
    slab(xa, xe, BAND - dz, COPE - dz, -56, 56, 'kr_hulltr', 'kr_hullms', bottom='kr_hulltr')
    z = g(xs)
    # its post 120 square and 16 over the coping: where a ramp run starts at a level run's post (Firstleaf's terrace
    # corners), the two posts never share a plane
    lm.box(p, xs - 60, -60, z - RAIL_SKIRT - drop / 4, xs + 60, 60, z + COPE + 16, 'kr_hullpn', top='kr_hullms')
    lm.export(os.path.join(OUTDIR, name + '.glb'), [p])


rail(1536, name='kr_terrace_rail')       # the inventory's module (the same as kr_terrace_rail_l1536)
for length in range(256, 1537, 64):
    rail(length)
    rail(length, ns=True)
rail_post()
for d in [0] + list(range(32, 257, 32)):
    rail_slope(d)
    rail_slope(d, ns=True)
