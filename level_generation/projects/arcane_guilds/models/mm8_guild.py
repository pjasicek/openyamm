"""MM8 Arcane guild (Ravenshore, survey site 1): the Ravenshore house language of Vexation's Hexes and Caori's
Curios (the `t14` kit): a two-storey rubble hall with timber corner posts, a thatch band under the eaves and a
shingle gable roof, and behind it a round rubble tower like Caori's under a violet slate cone, the school's mark.
The Arcane pieces are the star door, the violet leaded windows, the slate cone and a sign board on the wall like the
Hexes' sign.

Authored at the origin, door facing south (-y), floor and street at z 0. Site 1's ground falls 64 from the street to
the back, so every wall reaches PLINTH_DEPTH below the floor (the rubble continues).
"""
import math

from kit import Model

PANEL, STOREY = 128, 256
PLINTH_DEPTH = 128
HALL = (-448, -256, 448, 256)        # 7 x 4 panels
ROOF_RISE = 224
TOWER_CENTRE = (0.0, 160.0)
TOWER_SIDES = 12
TOWER_RADIUS = 248.0                 # side about 128: one panel per side
TOWER_TOP = 1152
CONE_RISE = 560
TEX = {"wall": "t14c01", "band": "t14d01", "window": "arc8win", "door": "arc8door", "roof": "t14b05",
       "cone": "arc8roof", "post": "t14abcd10", "sign": "arc8sign"}
STAND_IN = {"arc8win": "t14c01", "arc8door": "t14c03", "arc8roof": "t14b05", "arc8sign": "sgspell"}


def texture(role, stand_in):
    name = TEX[role]
    return STAND_IN.get(name, name) if stand_in else name


def panel_walls(model, a, b, z0, roles, stand_in, below=0):
    """A wall from a to b, one PANEL per role, from z0 - below to z0 + STOREY (the texture's top at the storey top,
    so a plinth part below the floor continues the panel's bottom rows). The door panel stops at the floor and a
    rubble face fills below it."""
    count = len(roles)
    for i, role in enumerate(roles):
        p = (a[0] + (b[0] - a[0]) * i / count, a[1] + (b[1] - a[1]) * i / count)
        q = (a[0] + (b[0] - a[0]) * (i + 1) / count, a[1] + (b[1] - a[1]) * (i + 1) / count)
        top = z0 + STOREY
        if role == "door":
            model.wall(p, q, z0, top, texture("door", stand_in), width=PANEL, event=model.door_event)
            if below:
                model.wall(p, q, z0 - below, z0, texture("wall", stand_in), top=z0 + STOREY, width=PANEL)
            continue
        model.wall(p, q, z0 - below, top, texture(role, stand_in), top=top, width=PANEL)


def post(model, x, y, z0, z1, stand_in, half=16):
    """A square timber corner post; the 32 x 128 post texture repeats up it."""
    ring = [(x - half, y - half), (x + half, y - half), (x + half, y + half), (x - half, y + half)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        model.wall(a, b, z0, z1, texture("post", stand_in))
    model.surface([(px, py, z1) for px, py in ring], texture("post", stand_in))


def gable_roof(model, rect, z, rise, stand_in):
    """Shingle roof over rect, ridge along x, rubble gable triangles at the east and west ends."""
    x0, y0, x1, y1 = rect
    ym = (y0 + y1) / 2
    eave = 40
    roof, wall = texture("roof", stand_in), texture("wall", stand_in)
    model.surface([(x0 - eave, y0 - eave, z - 16), (x1 + eave, y0 - eave, z - 16), (x1 + eave, ym, z + rise),
                   (x0 - eave, ym, z + rise)], roof)
    model.surface([(x1 + eave, y1 + eave, z - 16), (x0 - eave, y1 + eave, z - 16), (x0 - eave, ym, z + rise),
                   (x1 + eave, ym, z + rise)], roof)
    model.surface([(x1, y0, z), (x1, y1, z), (x1, ym, z + rise)], wall)
    model.surface([(x0, y1, z), (x0, y0, z), (x0, ym, z + rise)], wall)


def build(door_event=0, sign_event=0, stand_in=False):
    guild = Model("arcane_guild")
    guild.door_event = door_event
    x0, y0, x1, y1 = HALL
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    # Hall, outline counter-clockwise from above: south (door), east, north, west. Ground storey with the plinth
    # below it, then the upper storey with the thatch band under the eaves.
    ground = [["wall", "window", "wall", "door", "wall", "window", "wall"],
              ["wall", "window", "window", "wall"],
              ["wall"] * 7,
              ["wall", "window", "window", "wall"]]
    for side in range(4):
        a, b = corners[side], corners[(side + 1) % 4]
        panel_walls(guild, a, b, 0, ground[side], stand_in, below=PLINTH_DEPTH)
        panel_walls(guild, a, b, STOREY, ["band"] * len(ground[side]), stand_in)
    for x, y in corners:
        post(guild, x, y, -PLINTH_DEPTH, 2 * STOREY, stand_in)
    gable_roof(guild, HALL, 2 * STOREY, ROOF_RISE, stand_in)

    # Round tower behind the door, rising through the roof: rubble, a band of windows facing the four ways at the
    # top, the violet slate cone. Sides start at -15 degrees so sides 0, 3, 6, 9 face east, north, west, south.
    cx, cy = TOWER_CENTRE
    ring = [(cx + TOWER_RADIUS * math.cos(math.radians(-15 + 30 * i)),
             cy + TOWER_RADIUS * math.sin(math.radians(-15 + 30 * i))) for i in range(TOWER_SIDES)]
    window_z = TOWER_TOP - STOREY
    u = 0.0
    for i in range(TOWER_SIDES):
        a, b = ring[i], ring[(i + 1) % TOWER_SIDES]
        # From the plinth up: half the tower stands behind the hall's back wall.
        guild.wall(a, b, -PLINTH_DEPTH, window_z, texture("wall", stand_in), top=window_z, u0=u)
        u += math.dist(a, b)
        role = "window" if i % 3 == 0 else "wall"
        guild.wall(a, b, window_z, TOWER_TOP, texture(role, stand_in), width=PANEL)
    flare = 40 / TOWER_RADIUS
    apex = (cx, cy, TOWER_TOP + CONE_RISE)
    for i in range(TOWER_SIDES):
        a, b = ring[i], ring[(i + 1) % TOWER_SIDES]
        ea = (cx + (a[0] - cx) * (1 + flare), cy + (a[1] - cy) * (1 + flare), TOWER_TOP - 24)
        eb = (cx + (b[0] - cx) * (1 + flare), cy + (b[1] - cy) * (1 + flare), TOWER_TOP - 24)
        guild.surface([ea, eb, apex], texture("cone", stand_in))

    # Sign: a board on the upper storey over the door, like the Hexes' sign; the hint event on it.
    sign = Model("arcane_guild_sign")
    sy = y0 - 2
    sign.fitted([(-56, sy, STOREY + 48), (56, sy, STOREY + 48), (56, sy, STOREY + 160), (-56, sy, STOREY + 160)],
                texture("sign", stand_in), (64, 64), event=sign_event)
    return [guild, sign]
