"""MM6 Arcane guild (New Sorpigal and Free Haven): the Enroth guild language of New Sorpigal's Initiate Guild of
the Elements (red brick panels with a carved figure frieze, pilasters, a stained-glass door panel, shingle roofs),
around an octagonal tower with a violet slate spire, the school's mark. `variant="freehaven"` builds Free Haven's
guild in that town's own style instead (see build_free_haven).

Authored at the origin, door facing south (-y), ground at z 0; the plinth reaches PLINTH_DEPTH below it so the
building sits on sloping ground. 768 x 768 like the Elements guild (the New Sorpigal site's size).

Textures (TEX): the TH set's own corner panels (`thle`, `thre`) and the new Arcane set made by Codex from the TH set
and the Free Haven emblems (textures/art.json).
`--stand-in` maps them to the original textures they are drawn from, for geometry checks before the art exists.
"""
import math

from kit import Model

PANEL = 128          # wall panel width (TH set: 128 x 256)
WALL = 256           # wall height (one panel)
PLINTH = 32          # visible plinth height
PLINTH_DEPTH = 96    # plinth below ground, for slopes

TEX = {
    "wall_left": "thle", "wall_right": "thre", "wall": "arc6ctr", "window": "arc6win",
    "door": "arc6door", "emblem": "arc6emb", "spire": "arc6roof", "roof": "pxshings", "plinth": "pbrst",
    "trim": "trim", "post": "bemhwal", "gable": "cbmxbrck",
}
STAND_IN = {"arc6ctr": "thctr", "arc6win": "thctrw2", "arc6door": "thlgdr",
            "arc6emb": "elemair", "arc6roof": "roof", "arc6fhdr": "strdr2", "arc6fhwin": "strwin1"}

# Hall: x -320..320, y -256..320; porch: x -160..160, y -384..-256; tower: octagon about (0, 64).
HALL = (-320, -256, 320, 320)
PORCH = (-160, -384, 160, -256)
TOWER_CENTRE = (0.0, 64.0)
TOWER_RADIUS = 192.0
TOWER_TOP = 576
SPIRE_TOP = 896
ROOF_RISE = 160


def texture(role, stand_in):
    name = TEX[role]
    return STAND_IN.get(name, name) if stand_in else name


def panel_row(model, a, b, z0, kinds, stand_in, top=None):
    """A wall from a to b split into PANEL-wide faces; kinds: one role per panel."""
    ax, ay = a
    bx, by = b
    length = math.hypot(bx - ax, by - ay)
    count = len(kinds)
    for i, role in enumerate(kinds):
        p = (ax + (bx - ax) * i / count, ay + (by - ay) * i / count)
        q = (ax + (bx - ax) * (i + 1) / count, ay + (by - ay) * (i + 1) / count)
        model.wall(p, q, z0, z0 + WALL, texture(role, stand_in), top=top, width=PANEL if length / count != PANEL
                   else None)


def kinds_for(count, windows=()):
    roles = ["wall"] * count
    roles[0], roles[-1] = "wall_left", "wall_right"
    for i in windows:
        roles[i] = "window"
    return roles


def plinth(model, rect, stand_in, top=PLINTH):
    x0, y0, x1, y1 = rect
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        model.wall(a, b, -PLINTH_DEPTH, top, texture("plinth", stand_in))
    model.surface([(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], texture("plinth", stand_in))


def gable_roof(model, rect, z, rise, axis, stand_in, back_gable=True):
    """A gabled roof over rect with its ridge along axis ('x' or 'y'), gable ends as triangles of plain brick (a
    tiling brick with the TH panels' 13-unit course: the panel texture would repeat its figure frieze up the gable)."""
    x0, y0, x1, y1 = rect
    roof, wall = texture("roof", stand_in), texture("gable", stand_in)
    eave = 16
    if axis == "y":
        xm = (x0 + x1) / 2
        model.surface([(x0 - eave, y0 - eave, z - 8), (xm, y0 - eave, z + rise), (xm, y1 + eave, z + rise),
                       (x0 - eave, y1 + eave, z - 8)], roof)
        model.surface([(x1 + eave, y0 - eave, z - 8), (x1 + eave, y1 + eave, z - 8), (xm, y1 + eave, z + rise),
                       (xm, y0 - eave, z + rise)], roof)
        model.surface([(x0, y0, z), (x1, y0, z), (xm, y0, z + rise)], wall)
        if back_gable:
            model.surface([(x1, y1, z), (x0, y1, z), (xm, y1, z + rise)], wall)
    else:
        ym = (y0 + y1) / 2
        model.surface([(x0 - eave, y0 - eave, z - 8), (x1 + eave, y0 - eave, z - 8), (x1 + eave, ym, z + rise),
                       (x0 - eave, ym, z + rise)], roof)
        model.surface([(x1 + eave, y1 + eave, z - 8), (x0 - eave, y1 + eave, z - 8), (x0 - eave, ym, z + rise),
                       (x1 + eave, ym, z + rise)], roof)
        model.surface([(x1, y0, z), (x1, y1, z), (x1, ym, z + rise)], wall)
        model.surface([(x0, y1, z), (x0, y0, z), (x0, ym, z + rise)], wall)


def build(door_event=0, sign_event=0, stand_in=False, variant=None):
    if variant == "freehaven":
        return build_free_haven(door_event, sign_event, stand_in)
    guild = Model("arcane_guild")
    base = PLINTH
    plinth(guild, (HALL[0] - 32, PORCH[1] - 96, HALL[2] + 32, HALL[3] + 32), stand_in)

    # Hall walls, outline counter-clockwise from above (outside on the right): south wall in two parts round the
    # porch, east, north, west. Window panels symmetrical.
    x0, y0, x1, y1 = HALL
    panel_row(guild, (x0, y0), (PORCH[0], y0), base, ["wall_left"], stand_in)  # pilasters on the outer corners
    panel_row(guild, (PORCH[2], y0), (x1, y0), base, ["wall_right"], stand_in)
    panel_row(guild, (x1, y0), (x1, y1), base, kinds_for(4, windows=(1, 2)), stand_in)
    panel_row(guild, (x1, y1), (x0, y1), base, kinds_for(5, windows=(1, 3)), stand_in)
    panel_row(guild, (x0, y1), (x0, y0), base, kinds_for(4, windows=(1, 2)), stand_in)
    gable_roof(guild, (x0, y0, x1, y1), base + WALL, ROOF_RISE, "x", stand_in)

    # Porch: door panel 256 wide in the middle of its 320-wide front, side walls, a gable towards the street. The
    # 32-wide strips beside the door show the corner panels' pilasters at 1:1 (thle's first 32 texels, thre's last).
    px0, py0, px1, py1 = PORCH
    guild.wall((px0, py0), (-128, py0), base, base + WALL, texture("wall_left", stand_in))
    guild.fitted([(-128, py0, base), (128, py0, base), (128, py0, base + WALL), (-128, py0, base + WALL)],
                 texture("door", stand_in), (256, 256), event=door_event)
    guild.wall((128, py0), (px1, py0), base, base + WALL, texture("wall_right", stand_in), u0=PANEL - 32)
    panel_row(guild, (px1, py0), (px1, py1), base, ["wall"], stand_in)
    panel_row(guild, (px0, py1), (px0, py0), base, ["wall"], stand_in)
    gable_roof(guild, PORCH, base + WALL, ROOF_RISE + 40, "y", stand_in, back_gable=False)
    # The school's emblem in the porch gable.
    ez = base + WALL + 36
    guild.fitted([(-48, py0 - 2, ez), (48, py0 - 2, ez), (48, py0 - 2, ez + 96), (-48, py0 - 2, ez + 96)],
                 texture("emblem", stand_in), (64, 64))

    # Tower: eight walls from inside the hall up to TOWER_TOP, windows on the diagonals, then the spire.
    cx, cy = TOWER_CENTRE
    corners = [(cx + TOWER_RADIUS * math.cos(math.radians(22.5 + 45 * i)),
                cy + TOWER_RADIUS * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    for i in range(8):
        a, b = corners[i], corners[(i + 1) % 8]
        upper = TOWER_TOP - WALL
        guild.wall(a, b, base + WALL, upper, texture("wall", stand_in), top=upper, width=PANEL)
        role = "window" if i % 2 == 1 else "wall"
        guild.wall(a, b, upper, TOWER_TOP, texture(role, stand_in), width=PANEL)
    spire = texture("spire", stand_in)
    apex = (cx, cy, SPIRE_TOP)
    flare = 24
    for i in range(8):
        a, b = corners[i], corners[(i + 1) % 8]
        ea = (cx + (a[0] - cx) * (1 + flare / TOWER_RADIUS), cy + (a[1] - cy) * (1 + flare / TOWER_RADIUS))
        eb = (cx + (b[0] - cx) * (1 + flare / TOWER_RADIUS), cy + (b[1] - cy) * (1 + flare / TOWER_RADIUS))
        guild.surface([(ea[0], ea[1], TOWER_TOP - 8), (eb[0], eb[1], TOWER_TOP - 8), apex], spire)

    # Sign: a post with the emblem board beside the porch, the hint event on the board.
    sign = Model("arcane_guild_sign")
    sx, sy = -280, PORCH[1] - 120
    post = texture("post", stand_in)
    w = 10
    ring = [(sx - w, sy - w), (sx + w, sy - w), (sx + w, sy + w), (sx - w, sy + w)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        sign.wall(a, b, -PLINTH_DEPTH, 288, post)
    board = [(sx - 56, sy - w - 2, 160), (sx + 56, sy - w - 2, 160), (sx + 56, sy - w - 2, 272),
             (sx - 56, sy - w - 2, 272)]
    sign.fitted(board, texture("emblem", stand_in), (64, 64), event=sign_event)
    back = [(x, y + 2 * w + 4, z) for x, y, z in board]
    sign.fitted([back[1], back[0], back[3], back[2]], texture("emblem", stand_in), (64, 64), event=sign_event)
    return [guild, sign]


# Free Haven variant ----------------------------------------------------------------------------------------------
# Free Haven's Adept guilds are low one-storey halls (400-512 high) in the town's own kit: fieldstone walls (the STR
# set of the Fire and Spirit guilds and the houses around the site), wooden shingle hip roofs (Air, Earth, Body,
# Mind), a stepped dark stone platform (Fire), obelisks flanking the front (Air), a roof cap in another material
# (Earth's lantern) and a small emblem board near the door. The Arcane guild there: a 512 x 512 fieldstone hall with
# a gabled porch, a shingle hip roof whose top is the violet slate of the school, violet leaded windows and door
# glass, the emblem in the porch gable and on a low board, on a two-step platform with two obelisks.
FH_FLOOR = 64                          # two 32-high platform steps
FH_OUTER = (-448, -480, 448, 416)      # outer step, 896 x 896 like the Fire guild's platform
FH_INNER = (-384, -416, 384, 352)
FH_HALL = (-256, -256, 256, 256)
FH_PORCH = (-160, -384, 160, -256)
FH_PITCH = 1.0                         # roof rise per unit run (45 degrees, as the Spirit guild), hall and porch
FH_CROWN = 80                          # half width of the violet slate cap at its base


def fh_texture(name, stand_in):
    return STAND_IN.get(name, name) if stand_in else name


def fh_step(model, rect, top, stand_in):
    """A platform step: gset05 stone risers from below the ground to top, a gset07 stone top."""
    x0, y0, x1, y1 = rect
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        model.wall(a, b, -PLINTH_DEPTH, top, fh_texture("gset05", stand_in))
    model.surface([(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)], fh_texture("gset07", stand_in))


def fh_obelisk(model, x, y, z, stand_in, base=32, tip=16, height=256, cap=32):
    """A granite obelisk like the Air guild's: four tapering sides and a pyramid cap."""
    low = [(x - base, y - base), (x + base, y - base), (x + base, y + base), (x - base, y + base)]
    high = [(x - tip, y - tip), (x + tip, y - tip), (x + tip, y + tip), (x - tip, y + tip)]
    granite = fh_texture("bemob1", stand_in)
    for i in range(4):
        j = (i + 1) % 4
        model.surface([(*low[i], z), (*low[j], z), (*high[j], z + height), (*high[i], z + height)], granite)
    for i in range(4):
        j = (i + 1) % 4
        model.surface([(*high[i], z + height), (*high[j], z + height), (x, y, z + height + cap)], granite)


def build_free_haven(door_event, sign_event, stand_in):
    guild = Model("arcane_guild")
    t = lambda name: fh_texture(name, stand_in)  # noqa: E731
    fh_step(guild, FH_OUTER, FH_FLOOR - 32, stand_in)
    fh_step(guild, FH_INNER, FH_FLOOR, stand_in)
    z0, z1 = FH_FLOOR, FH_FLOOR + WALL

    # Hall walls, counter-clockwise from above: the south wall in two strips beside the porch, east, north, west.
    x0, y0, x1, y1 = FH_HALL
    px0, py0, px1, py1 = FH_PORCH
    guild.wall((x0, y0), (px0, y0), z0, z1, t("strle"))
    guild.wall((px1, y0), (x1, y0), z0, z1, t("strre"), u0=PANEL - (x1 - px1))
    sides = [((x1, y0), (x1, y1), ["strle", "arc6fhwin", "arc6fhwin", "strre"]),
             ((x1, y1), (x0, y1), ["strle", "strctr", "strctr", "strre"]),
             ((x0, y1), (x0, y0), ["strle", "arc6fhwin", "arc6fhwin", "strre"])]
    for a, b, names in sides:
        for i, name in enumerate(names):
            p = (a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4)
            q = (a[0] + (b[0] - a[0]) * (i + 1) / 4, a[1] + (b[1] - a[1]) * (i + 1) / 4)
            guild.wall(p, q, z0, z1, t(name))

    # Porch: the door (256 wide, its fieldstone surround painted in) between two 64-wide fieldstone strips, plain
    # side walls, a gable towards the street with the emblem in it.
    door_half = 128
    guild.wall((px0, py0), (-door_half, py0), z0, z1, t("strle"))
    guild.fitted([(-door_half, py0, z0), (door_half, py0, z0), (door_half, py0, z1), (-door_half, py0, z1)],
                 t("arc6fhdr"), (256, 256), event=door_event)
    guild.wall((door_half, py0), (px1, py0), z0, z1, t("strre"), u0=PANEL - (px1 - door_half))
    guild.wall((px1, py0), (px1, py1), z0, z1, t("strctr"))
    guild.wall((px0, py1), (px0, py0), z0, z1, t("strctr"))

    # Hip roof over the hall: shingle trapezoids from the eaves up to the cap, the cap in violet slate.
    eave_z = z1  # no overhang, as on the town's guilds
    e = x1
    crown_z = eave_z + (e - FH_CROWN) * FH_PITCH
    apex = (0.0, 0.0, eave_z + e * FH_PITCH)
    eaves = [(-e, -e), (e, -e), (e, e), (-e, e)]
    ring = [(-FH_CROWN, -FH_CROWN), (FH_CROWN, -FH_CROWN), (FH_CROWN, FH_CROWN), (-FH_CROWN, FH_CROWN)]
    for i in range(4):
        j = (i + 1) % 4
        guild.surface([(*eaves[i], eave_z), (*eaves[j], eave_z), (*ring[j], crown_z), (*ring[i], crown_z)],
                      t("roof1"))
        guild.surface([(*ring[i], crown_z), (*ring[j], crown_z), apex], t("arc6roof"))

    # Porch roof: two shingle slopes from the front eave back to where they meet the hall's front slope (exact
    # valleys: both slopes have the same pitch and eave height).
    pe = px1
    ridge_z = eave_z + pe * FH_PITCH
    ridge_back = -(e - pe)  # where the porch ridge meets the hall's front slope
    front = py0
    guild.surface([(pe, front, eave_z), (pe, -e, eave_z), (0, ridge_back, ridge_z), (0, front, ridge_z)],
                  t("roof1"))
    guild.surface([(-pe, -e, eave_z), (-pe, front, eave_z), (0, front, ridge_z), (0, ridge_back, ridge_z)],
                  t("roof1"))
    guild.surface([(px0, py0, z1), (px1, py0, z1), (0, py0, ridge_z)], t("strctr"))
    ez = z1 + 10
    guild.fitted([(-48, py0 - 2, ez), (48, py0 - 2, ez), (48, py0 - 2, ez + 96), (-48, py0 - 2, ez + 96)],
                 t("arc6emb"), (64, 64))

    # Two obelisks flanking the front on the upper step.
    for x in (-320, 320):
        fh_obelisk(guild, x, -368, FH_FLOOR, stand_in)

    # Sign: a low emblem board on a short post before the platform, like the Fire and Earth guilds' boards.
    sign = Model("arcane_guild_sign")
    sx, sy = -304, FH_OUTER[1] - 64
    w = 8
    post = t("bdksv16a")
    ring = [(sx - w, sy - w), (sx + w, sy - w), (sx + w, sy + w), (sx - w, sy + w)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        sign.wall(a, b, -PLINTH_DEPTH, 64, post)
    board = [(sx - 48, sy - w - 2, 56), (sx + 48, sy - w - 2, 56), (sx + 48, sy - w - 2, 152),
             (sx - 48, sy - w - 2, 152)]
    sign.fitted(board, t("arc6emb"), (64, 64), event=sign_event)
    back = [(x, y + 2 * w + 4, z) for x, y, z in board]
    sign.fitted([back[1], back[0], back[3], back[2]], t("arc6emb"), (64, 64), event=sign_event)
    return [guild, sign]
