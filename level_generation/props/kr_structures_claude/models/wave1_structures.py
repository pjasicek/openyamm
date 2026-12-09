"""Wave 1's structures (lane P, route S; P_INVENTORY.md section 1; read by Map Studio through the hook):

- kr_ice_block: the ice round the Fall's canister (150 hit points): an eight-sided leaning block of kr_raice, 640
  across and 512 tall, a faceted top. Origin at its middle; skirt 32.
- kr_lift_door_frame: the Arrival Terrace's lift house against the hull wall (views/decks.yml first_v1: "a low lift
  house with a door against the wall"): 1,536 wide, 448 deep, 1,408 tall in hull panels and trim, a portal 96 deep
  round a pressure hatch 768 x 640 (kr_rahatch; mesh `door`, the click), a canopy slab over it. It has no back face:
  its back (y +224) goes 8 into the wall's face. Skirt 64.
- kr_halt (views/raw/first_v6_tree_halt.png; outdoor.yml monorail): a flagstone platform 1,536 x 1,024, 128 over the
  land, three steps down its front (-y), and a white lens-shaped canopy 1,408 x 896 on four legs curving in from the
  corners (opaque: the shade from the Regard). The signal lamp and the handcar are decorations. Skirt 64.
- kr_glasshouse_s and kr_glasshouse_l (views/raw/first_v3_glasshouse.png): white iron glasshouses with a vaulted
  roof, the long axis along y and the gable with the door at -y; a tiled dado 256 tall all round; mesh `frame` (iron
  ribs, purlins, dado, portal: opaque), mesh `panes` (kr_ghpane, the graded-alpha glazing), and on the large one mesh
  `door` (D04's gate, kr_ghgate 768 x 640, the click) under a glazed fanlight. Small: 1,536 x 3,072 x 1,536; its
  side walls leave nine bays open (east six, west three) for nine kr_glasshouse_pane structures, placed by the hook
  from the registry's slots. Large (D04's): 3,072 x 6,144 x 2,560. Skirt 64.
- kr_glasshouse_pane: one breakable pane (30 hit points): 472 x 24 x 472 of kr_ghpane in a bay's opening.
Frame: map units, x across, y the depth (front -y), z up from the ground line; faces convex and flat.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import lm  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
lm.SIZES.update({'kr_raice': (256, 256), 'kr_ghdado': (256, 256), 'kr_ghflag': (256, 256), 'kr_ghcalm': (256, 256),
                 'kr_ghtile': (256, 256), 'kr_ghfog': (256, 256), 'kr_rahatch': (256, 256), 'kr_ghgate': (256, 256),
                 'kr_ghdoor': (256, 256)})
SKIRT = 64.0


def out(name):
    return os.path.join(OUTDIR, name + '.glb')


# ------------------------------------------------------------------------------------------------- the ice block
def ice_block():
    p = lm.Part('kr_ice_block')
    n, z0, h = 8, -32.0, 512.0
    rb = [(300 + 22 * math.sin(3 * i), 0.0) for i in range(n)]
    base = [(rb[i][0] * math.cos(2 * math.pi * i / n + 0.2), rb[i][0] * math.sin(2 * math.pi * i / n + 0.2), z0)
            for i in range(n)]
    top = [(0.82 * x + 30, 0.82 * y - 20, h - 60 + 40 * math.cos(2 * i)) for i, (x, y, _) in enumerate(base)]
    lm.loft(p, [base, top], 'kr_raice', cap_bottom='kr_raice')
    apex = (40.0, -10.0, h)
    for i in range(n):
        j = (i + 1) % n
        p.face([top[i], top[j], apex], 'kr_raice', out=(0, 0, 1))
    lm.export(out('kr_ice_block'), [p])


# --------------------------------------------------------------------------------------------- the lift house
def lift_door_frame():
    body, door = lm.Part('house'), lm.Part('door')
    W, D, H = 1536.0, 448.0, 1408.0
    yf, yb = -D / 2, D / 2
    hw, hh, depth = 384.0, 640.0, 96.0
    # front face round the portal, the two sides and the roof (no back face: it stands in the wall's face)
    lm.wall_with_opening(body, -W / 2, W / 2, yf, -SKIRT, H - 160,
                         [(-hw - 128, -SKIRT), (-hw - 128, hh + 128), (hw + 128, hh + 128), (hw + 128, -SKIRT)],
                         'kr_hullpn', facing=-1)
    for x, s in ((-W / 2, -1), (W / 2, 1)):
        body.face([(x, yf, -SKIRT), (x, yb, -SKIRT), (x, yb, H - 160), (x, yf, H - 160)], 'kr_hullpn', out=(s, 0, 0))
    # cornice band (trim) all round the top, 160 tall, 48 proud
    c0, c1 = H - 160, H
    lm.box(body, -W / 2 - 48, yf - 48, c0, W / 2 + 48, yb, c1, 'kr_hulltr', top='kr_hullpn', bottom='kr_hulltr')
    # the portal: a frame 1,024 wide and 896 tall, 96 deep, round the hatch (reveal in trim), the hatch at its back
    outer = [(-hw - 128, -SKIRT), (-hw - 128, hh + 128), (hw + 128, hh + 128), (hw + 128, -SKIRT)]
    inner = [(-hw, -SKIRT), (-hw, hh), (hw, hh), (hw, -SKIRT)]
    yback = lm.portal(body, 0.0, yf - depth, -SKIRT, outer, inner, depth, frame='kr_hulltr', reveal='kr_hulltr',
                      back='kr_hullpn')
    door.face([(-hw, yback - 4, 0), (hw, yback - 4, 0), (hw, yback - 4, hh), (-hw, yback - 4, hh)], 'kr_rahatch',
              out=(0, -1, 0), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # canopy slab over the portal
    lm.box(body, -hw - 224, yf - depth - 192, hh + 160, hw + 224, yf + 16, hh + 224, 'kr_hulltr', top='kr_hullpn',
           bottom='kr_hullpn')      # its back 16 inside the front wall, never back to back with it
    lm.export(out('kr_lift_door_frame'), [body, door])


# ---------------------------------------------------------------------------------------------------- the halt
def halt():
    plat, canopy = lm.Part('platform'), lm.Part('canopy')
    W, D, H = 1536.0, 1024.0, 128.0
    lm.box(plat, -W / 2, -D / 2, -SKIRT, W / 2, D / 2, H, 'kr_hullpn', top='kr_ghflag')
    # three steps down the front, 512 wide, in the middle
    lm.stairs(plat, -256, 256, -D / 2 - 3 * 96, 96, -SKIRT, (H + SKIRT) / 3, 3, 'kr_ghflag', 'kr_hullpn',
              face_mat='kr_hulltr', direction=1)
    # the canopy (stint 3, after first_v2 and first_v6): a lens 1,408 x 896, its rim 720 over the platform and its
    # crown 112 higher, 24 thick (opaque: the shade from the Regard), on four legs curving out and up from the
    # platform's corners like the painting's
    RX, RY, rim, crown, thick, n = 704.0, 448.0, H + 720.0, 112.0, 24.0, 16
    rings = [(1.0, 0.0), (0.62, crown * 0.72), (0.0, crown)]
    pts = [[(fr * RX * math.cos(2 * math.pi * i / n), fr * RY * math.sin(2 * math.pi * i / n), rim + dz)
            for i in range(n)] for fr, dz in rings[:2]]
    top_c = (0.0, 0.0, rim + crown)
    for k in range(n):
        j = (k + 1) % n
        canopy.face([pts[0][k], pts[0][j], pts[1][j], pts[1][k]], 'kr_hullpn', out=(0, 0, 1))
        canopy.face([pts[1][k], pts[1][j], top_c], 'kr_hullpn', out=(0, 0, 1))
        lo = [(x, y, z - thick) for x, y, z in (pts[0][k], pts[0][j], pts[1][j], pts[1][k])]
        canopy.face(list(reversed(lo)), 'kr_hulltr', out=(0, 0, -1))
        canopy.face([(pts[1][j][0], pts[1][j][1], pts[1][j][2] - thick), (pts[1][k][0], pts[1][k][1], pts[1][k][2] - thick),
                     (0.0, 0.0, rim + crown - thick)], 'kr_hulltr', out=(0, 0, -1))
        a, b = pts[0][k], pts[0][j]
        nx, ny = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        canopy.face([(a[0], a[1], a[2] - thick), (b[0], b[1], b[2] - thick), b, a], 'kr_hulltr', out=(nx, ny, 0))
    for sx in (-1, 1):            # legs: three tapering segments each, curving from the corner in under the lens
        for sy in (-1, 1):
            path = [(sx * 600, sy * 380, H), (sx * 560, sy * 330, H + 260), (sx * 470, sy * 270, H + 520),
                    (sx * 380, sy * 220, rim - thick + 8)]
            widths = [44, 36, 30, 26]
            for (p0, w0), (p1, w1) in zip(zip(path, widths), zip(path[1:], widths[1:])):
                q0 = [(p0[0] - w0, p0[1] - w0, p0[2]), (p0[0] + w0, p0[1] - w0, p0[2]), (p0[0] + w0, p0[1] + w0, p0[2]),
                      (p0[0] - w0, p0[1] + w0, p0[2])]
                q1 = [(p1[0] - w1, p1[1] - w1, p1[2]), (p1[0] + w1, p1[1] - w1, p1[2]), (p1[0] + w1, p1[1] + w1, p1[2]),
                      (p1[0] - w1, p1[1] + w1, p1[2])]
                lm.loft(canopy, [q0, q1], 'kr_hullpn', axis_out=True)
    lm.export(out('kr_halt'), [plat, canopy])


# ----------------------------------------------------------------------------------------------- glasshouses
def house(name, W, L, Hw, R, door=None, open_bays=(), pane_mat='kr_ghpane'):
    """A vaulted glasshouse: the long axis along y, the gables at y +-L/2, the door (if any) in the -y gable.
    open_bays: (side, bay) pairs (side -1 west, +1 east; bay from the south) left without glass for pane slots."""
    frame, panes, door_part = lm.Part('frame'), lm.Part('panes'), lm.Part('door')
    Hd, bay, rib, off = 256.0, 512.0, 48.0, 6.0
    segs = 10
    nb = int(round(L / bay))

    def arch(x):    # the roof over the eaves: a semi-ellipse, half-width W/2, rise R
        return Hw + R * math.sqrt(max(0.0, 1 - (x / (W / 2)) ** 2))

    # the profile of a rib or a roof band, from the west eave over the top to the east eave
    prof = [(-W / 2, Hd), (-W / 2, Hw)]
    for k in range(1, segs):
        a = math.pi - math.pi * k / segs
        prof.append(((W / 2) * math.cos(a), Hw + R * math.sin(a)))
    prof += [(W / 2, Hw), (W / 2, Hd)]
    ys = [-L / 2 + bay * k for k in range(nb + 1)]
    # glazing: the side walls and the roof, bay by bay (open bays left for the breakable panes)
    for b in range(nb):
        y0, y1 = ys[b], ys[b + 1]
        for k, ((xa, za), (xb, zb)) in enumerate(zip(prof, prof[1:])):
            side = -1 if k == 0 else (1 if k == len(prof) - 2 else 0)
            if side and (side, b) in open_bays:
                continue
            nx, nz = (zb - za), -(xb - xa)
            mx = (xa + xb) / 2
            if nx * mx + nz * ((za + zb) / 2 - Hw) < 0:
                nx, nz = -nx, -nz
            panes.face([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], pane_mat, out=(nx, 0, nz))
    # ribs over the glass at every bay line (an outer strip and an inner strip), purlins at the eaves and the top
    for y in ys:
        ya, yb = max(-L / 2, y - rib / 2), min(L / 2, y + rib / 2)
        for (xa, za), (xb, zb) in zip(prof, prof[1:]):
            nx, nz = (zb - za), -(xb - xa)
            ln = math.hypot(nx, nz)
            nx, nz = nx / ln, nz / ln
            if nx * (xa + xb) / 2 + nz * ((za + zb) / 2 - Hw) < 0:
                nx, nz = -nx, -nz
            for s in (1, -1):
                d = s * off
                frame.face([(xa + nx * d, ya, za + nz * d), (xb + nx * d, ya, zb + nz * d),
                            (xb + nx * d, yb, zb + nz * d), (xa + nx * d, yb, za + nz * d)], 'kr_ghrib',
                           out=(s * nx, 0, s * nz))
    for (x, z) in ((-W / 2, Hw), (W / 2, Hw), (0.0, Hw + R)):
        n = (x / abs(x), 0) if x else (0, 1)
        for s in (1, -1):
            d = s * off * 3      # over the ribs and off the breakable panes' faces (12 off the wall)
            if x:
                frame.face([(x + n[0] * d, -L / 2, z - rib / 2), (x + n[0] * d, L / 2, z - rib / 2),
                            (x + n[0] * d, L / 2, z + rib / 2), (x + n[0] * d, -L / 2, z + rib / 2)], 'kr_ghrib',
                           out=(s * n[0], 0, 0))
            else:
                frame.face([(-rib / 2, -L / 2, z + d), (rib / 2, -L / 2, z + d), (rib / 2, L / 2, z + d),
                            (-rib / 2, L / 2, z + d)], 'kr_ghrib', out=(0, 0, s))
    # the dado all round (outer, top, inner faces), with the door's gap on the -y gable
    t = 64.0
    gap = (door[0] / 2 + 128) if door else (192.0 if not door else 0)
    runs = [((-W / 2, -L / 2), (-W / 2, L / 2), (-1, 0)), ((W / 2, L / 2), (W / 2, -L / 2), (1, 0)),
            ((W / 2, L / 2), (-W / 2, L / 2), (0, 1))]
    runs += [((-W / 2, -L / 2), (-gap, -L / 2), (0, -1)), ((gap, -L / 2), (W / 2, -L / 2), (0, -1))]
    def corner(x, y):
        return abs(abs(x) - W / 2) < 1 and abs(abs(y) - L / 2) < 1

    for (ax, ay), (bx, by), (nx, ny) in runs:
        # a run stops t/2 short of a corner, where a corner pier stands (no top faces overlapping at the corners)
        dx, dy = (bx - ax), (by - ay)
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        if corner(ax, ay):
            ax, ay = ax + ux * t / 2, ay + uy * t / 2
        if corner(bx, by):
            bx, by = bx - ux * t / 2, by - uy * t / 2
        oa = (ax + nx * t / 2, ay + ny * t / 2)
        ob = (bx + nx * t / 2, by + ny * t / 2)
        ia = (ax - nx * t / 2, ay - ny * t / 2)
        ib = (bx - nx * t / 2, by - ny * t / 2)
        frame.face([(*oa, -SKIRT), (*ob, -SKIRT), (*ob, Hd), (*oa, Hd)], 'kr_ghdado', out=(nx, ny, 0))
        frame.face([(*ia, 0), (*ib, 0), (*ib, Hd), (*ia, Hd)], 'kr_ghdado', out=(-nx, -ny, 0))
        frame.face([(*oa, Hd), (*ob, Hd), (*ib, Hd), (*ia, Hd)], 'kr_ghtrim', out=(0, 0, 1))
    for cx in (-W / 2, W / 2):
        for cy in (-L / 2, L / 2):
            lm.box(frame, cx - t / 2 - 8, cy - t / 2 - 8, -SKIRT, cx + t / 2 + 8, cy + t / 2 + 8, Hd + 16, 'kr_ghdado',
                   top='kr_ghtrim')
    # the gables: glass in vertical strips between mullions; the -y gable round the door
    xs = [-W / 2 + W * k / (6 if W > 2000 else 4) for k in range((6 if W > 2000 else 4) + 1)]
    for gy, out_y in ((-L / 2, -1), (L / 2, 1)):
        for xa, xb in zip(xs, xs[1:]):
            mid = (xa + xb) / 2
            pts_top = [(xb, arch(xb))] + [(xa + (xb - xa) * (1 - k / 4), arch(xa + (xb - xa) * (1 - k / 4)))
                                          for k in range(1, 4)] + [(xa, arch(xa))]
            lo = Hd
            if out_y < 0 and door and abs(mid) < door[0] / 2 + 1:
                lo = door[1] + door[2]          # over the fanlight
            poly = [(xa, gy, lo), (xb, gy, lo)] + [(x, gy, z) for x, z in pts_top]
            panes.face(poly, pane_mat, out=(0, out_y, 0))
            for s in (1, -1):        # mullion strips on the gable, over the arch rib's plane
                d = s * off * out_y * 2
                frame.face([(xa - rib / 2, gy + d, Hd), (xa + rib / 2, gy + d, Hd), (xa + rib / 2, gy + d, arch(xa)),
                            (xa - rib / 2, gy + d, arch(xa))], 'kr_ghrib', out=(0, s * out_y, 0))
        # the arch rib round the gable: a band `rib` wide inside the arch, its inner edge offset along each
        # point's normal toward the arch's middle (a vertical offset made slivers on the steep segments)
        arc = prof[1:-1]

        def inward(i):
            x, z = arc[i]
            nx, nz = -x / (W / 2) ** 2, -(z - Hw) / R ** 2
            ln = math.hypot(nx, nz) or 1.0
            return nx / ln, nz / ln
        for i in range(len(arc) - 1):
            (xa, za), (xb, zb) = arc[i], arc[i + 1]
            na, nb = inward(i), inward(i + 1)
            if i == 0:
                na = (1.0, 0.0)
            if i == len(arc) - 2:
                nb = (-1.0, 0.0)
            for s in (1, -1):
                d = s * off * out_y
                frame.face([(xa + na[0] * rib, gy + d, za + na[1] * rib), (xb + nb[0] * rib, gy + d, zb + nb[1] * rib),
                            (xb, gy + d, zb), (xa, gy + d, za)], 'kr_ghrib', out=(0, s * out_y, 0))
    if door:
        dw, dh, fan, pic, click = door
        yf = -L / 2
        # stone portal 96 deep round the door and its fanlight
        outer = [(-dw / 2 - 128, -SKIRT), (-dw / 2 - 128, dh + fan + 96), (dw / 2 + 128, dh + fan + 96),
                 (dw / 2 + 128, -SKIRT)]
        inner = [(-dw / 2, -SKIRT), (-dw / 2, dh + fan), (dw / 2, dh + fan), (dw / 2, -SKIRT)]
        yback = lm.portal(frame, 0.0, yf - 96, -SKIRT, outer, inner, 96, frame='kr_ghcalm', reveal='kr_ghtrim',
                          back=None)
        target = door_part if click else frame
        target.face([(-dw / 2, yback, 0), (dw / 2, yback, 0), (dw / 2, yback, dh), (-dw / 2, yback, dh)], pic,
                    out=(0, -1, 0), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        panes.face([(-dw / 2, yback, dh), (dw / 2, yback, dh), (dw / 2, yback, dh + fan), (-dw / 2, yback, dh + fan)],
                   pane_mat, out=(0, -1, 0))
        frame.face([(-dw / 2, yback - 2, dh - 24), (dw / 2, yback - 2, dh - 24), (dw / 2, yback - 2, dh + 8),
                    (-dw / 2, yback - 2, dh + 8)], 'kr_ghtrim', out=(0, -1, 0))
    # The glazing is its own GLB (`<name>_glass`), placed by the hook as a second structure with `translucent: true`
    # (Studio's see-through faces are per structure; the frame stays opaque).
    lm.export(out(name), [frame] + ([door_part] if door and door[4] else []))
    lm.export(out(name + '_glass'), [panes])


def pane():
    p = lm.Part('kr_glasshouse_pane')
    w, t, h = 472.0, 24.0, 472.0
    lm.box(p, -w / 2, -t / 2, 0, w / 2, t / 2, h, 'kr_ghpane', top='kr_ghtrim', bottom='kr_ghtrim')
    lm.export(out('kr_glasshouse_pane'), [p])


SMALL_OPEN = tuple((1, b) for b in range(6)) + tuple((-1, b) for b in (1, 3, 5))

if __name__ == '__main__':
    ice_block()
    lift_door_frame()
    halt()
    house('kr_glasshouse_s', 1536.0, 3072.0, 768.0, 768.0, door=(384.0, 512.0, 256.0, 'kr_ghdoor', False),
          open_bays=SMALL_OPEN)
    house('kr_glasshouse_l', 3072.0, 6144.0, 1024.0, 1536.0, door=(768.0, 640.0, 384.0, 'kr_ghgate', True))
    pane()
