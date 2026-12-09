"""MM7 Arcane guild (Harmondale and the Bracada Desert): a wizard tower in the Bracada language of the Master Guild
of Water (`tower3E`): storeys of `HWR1B` (a carved plank band over rubble sandstone), a wider ground storey with
niche windows and a double door of the `HWR1D` kind, a pointed roof; the Arcane pieces are violet niche windows,
the star-window door, a violet glazed roof and a hanging sign with the eye, like Harmondale's guild signs.

`variant`: "harmondale" (a 640-wide base, three tower storeys; the H1 terrace leaves about 400 to each neighbour) or
"bracada" (seven tower storeys, near the Water guild's 2500).

Authored at the origin, door facing south (-y), ground at z 0, the base walls reaching PLINTH_DEPTH below it.
"""

from kit import Model

PANEL, STOREY = 128, 256
PLINTH_DEPTH = 96
TEX = {"wall": "hwr1b", "window": "arc7win", "door_left": "arc7dorl", "door_right": "arc7dorr",
       "roof": "arc7roof", "ledge": "trim2_32a", "sign": "arc7sign", "post": "7t1butts", "base": "hwm2wall"}
STAND_IN = {"arc7win": "hwr1bw", "arc7dorl": "hwr1dl", "arc7dorr": "hwr1dr", "arc7roof": "hem1rfa",
            "arc7sign": "sgfire"}
VARIANTS = {"harmondale": {"base": 640, "tower": 384, "storeys": 3},
            "bracada": {"base": 768, "tower": 512, "storeys": 7}}


def texture(role, stand_in):
    name = TEX[role]
    return STAND_IN.get(name, name) if stand_in else name


def square_walls(model, half, z0, roles_per_side, stand_in):
    """Walls of a square (half-size `half`) from z0, one PANEL-wide face per role; sides south, east, north, west
    (counter-clockwise from above). A side whose roles are None is left out (the front, built by front_wall)."""
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    for side in range(4):
        (ax, ay), (bx, by) = corners[side], corners[(side + 1) % 4]
        roles = roles_per_side[side]
        if roles is None:
            continue
        count = len(roles)
        for i, role in enumerate(roles):
            p = (ax + (bx - ax) * i / count, ay + (by - ay) * i / count)
            q = (ax + (bx - ax) * (i + 1) / count, ay + (by - ay) * (i + 1) / count)
            model.wall(p, q, z0, z0 + STOREY, texture(role, stand_in), width=PANEL)


def front_wall(model, half, stand_in):
    """The south wall of the ground storey with the double door in its middle: from each corner a strip of wall up to
    a whole number of panels, then panels (a niche window next to the door, walls and windows alternating outwards),
    then the two door leaves over x -PANEL..PANEL. Strips show the end of the wall texture where they meet the next
    panel, so the texture runs on across the seam."""
    side = half - PANEL                       # each side of the door
    panels = int(side // PANEL)
    strip = side - panels * PANEL
    y = -half
    x = -half
    if strip:
        model.wall((x, y), (x + strip, y), 0, STOREY, texture("wall", stand_in), u0=PANEL - strip)
        x += strip
    left = ["window" if (panels - 1 - i) % 2 == 0 else "wall" for i in range(panels)]  # window beside the door
    for role in left + ["door_left", "door_right"] + left[::-1]:
        event = model.door_event if role.startswith("door") else 0
        model.wall((x, y), (x + PANEL, y), 0, STOREY, texture(role, stand_in), event=event)
        x += PANEL
    if strip:
        model.wall((x, y), (half, y), 0, STOREY, texture("wall", stand_in))
    assert abs(x + strip - half) < 1e-6


def build(door_event=0, sign_event=0, stand_in=False, variant="harmondale"):
    spec = VARIANTS[variant]
    guild = Model("arcane_guild")
    guild.door_event = door_event
    base_half, tower_half = spec["base"] / 2, spec["tower"] / 2
    count = spec["base"] // PANEL

    # Ground storey: rubble footing below ground, then the panel storey with niche windows and the double door.
    corners = [(-base_half, -base_half), (base_half, -base_half), (base_half, base_half), (-base_half, base_half)]
    for side in range(4):
        guild.wall(corners[side], corners[(side + 1) % 4], -PLINTH_DEPTH, 0, texture("base", stand_in))
    windows = ["wall" if i in (0, count - 1) or i % 2 == 0 else "window" for i in range(count)]
    square_walls(guild, base_half, 0, [None, windows, windows, windows], stand_in)
    front_wall(guild, base_half, stand_in)  # the door centred on the tower above it
    # The ledge: the base's flat roof around the tower, with a trim fascia.
    z = STOREY
    guild.surface([(-base_half - 16, -base_half - 16, z), (base_half + 16, -base_half - 16, z),
                   (base_half + 16, base_half + 16, z), (-base_half - 16, base_half + 16, z)], texture("ledge", stand_in))
    edge = [(-base_half - 16, -base_half - 16), (base_half + 16, -base_half - 16), (base_half + 16, base_half + 16),
            (-base_half - 16, base_half + 16)]
    for side in range(4):
        guild.wall(edge[side], edge[(side + 1) % 4], z - 24, z, texture("ledge", stand_in))

    # Tower storeys; a niche window on each side every other storey, all round on the top storey.
    tcount = int(spec["tower"] // PANEL)
    for storey in range(spec["storeys"]):
        z0 = STOREY * (1 + storey)
        top = storey == spec["storeys"] - 1
        roles = []
        for side in range(4):
            if top:
                roles.append(["window"] * tcount)
            elif storey % 2 == 1:
                roles.append(["window" if i == tcount // 2 else "wall" for i in range(tcount)])
            else:
                roles.append(["wall"] * tcount)
        square_walls(guild, tower_half, z0, roles, stand_in)

    # Pointed roof with eaves.
    z_top = STOREY * (1 + spec["storeys"])
    eave = 40
    rim = [(-tower_half - eave, -tower_half - eave), (tower_half + eave, -tower_half - eave),
           (tower_half + eave, tower_half + eave), (-tower_half - eave, tower_half + eave)]
    apex = (0.0, 0.0, z_top + spec["tower"] * 1.4)
    for side in range(4):
        a, b = rim[side], rim[(side + 1) % 4]
        guild.surface([(a[0], a[1], z_top - 24), (b[0], b[1], z_top - 24), apex], texture("roof", stand_in))
    # Under the eaves, so the roof is closed seen from below.
    guild.surface([(r[0], r[1], z_top - 24) for r in reversed(rim)], texture("ledge", stand_in))

    # Hanging sign: a post, an arm towards the street, the board hanging under it (both faces carry the hint).
    sign = Model("arcane_guild_sign")
    sx, sy = -base_half - 96, -base_half - 96
    post = texture("post", stand_in)
    w = 12
    ring = [(sx - w, sy - w), (sx + w, sy - w), (sx + w, sy + w), (sx - w, sy + w)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        sign.wall(a, b, -PLINTH_DEPTH, 352, post)
    arm = [(sx + w, sy - 6), (sx + 150, sy - 6), (sx + 150, sy + 6), (sx + w, sy + 6)]
    for a, b in zip(arm, arm[1:] + arm[:1]):
        sign.wall(a, b, 328, 344, post)
    sign.surface([(x, y, 344) for x, y in arm], post)
    board = [(sx + 30, sy - 2, 196), (sx + 142, sy - 2, 196), (sx + 142, sy - 2, 308), (sx + 30, sy - 2, 308)]
    sign.fitted(board, texture("sign", stand_in), (64, 64), event=sign_event)
    back = [(x, y + 4, z) for x, y, z in board]
    sign.fitted([back[1], back[0], back[3], back[2]], texture("sign", stand_in), (64, 64), event=sign_event)
    return [guild, sign]
