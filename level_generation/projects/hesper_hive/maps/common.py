"""Shared geometry helpers of lane D's generators (maps/<key>/gen.py)."""
import math

import yaml


def q(v):
    """A coordinate: whole map units (the studio refuses fractions)."""
    return int(round(v))


def rect(x0, y0, x1, y1):
    """Axis-aligned rectangle, counter-clockwise."""
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def ngon(c, r, n, flat=90.0):
    """Regular n-gon round c with corner radius r, counter-clockwise, one side's normal at `flat` degrees."""
    out = []
    for k in range(n):
        a = math.radians(flat + 180.0 / n + k * 360.0 / n)
        out.append([q(c[0] + r * math.cos(a)), q(c[1] + r * math.sin(a))])
    return out


def side_mid(c, r, n, angle_deg):
    """Middle of the n-gon's side whose outward normal is at angle_deg: (x, y, normal angle in radians)."""
    a = math.radians(angle_deg)
    ap = r * math.cos(math.pi / n)
    return c[0] + ap * math.cos(a), c[1] + ap * math.sin(a), a


def rot_rect(mid, a, d0, d1, width):
    """Rectangle from d0 to d1 along the normal angle a from mid, `width` across, counter-clockwise."""
    nx, ny = math.cos(a), math.sin(a)
    tx, ty = -ny, nx
    h = width / 2.0
    pts = [(d0, -h), (d1, -h), (d1, h), (d0, h)]
    return [[q(mid[0] + nx * d + tx * w), q(mid[1] + ny * d + ty * w)] for d, w in pts]


# Tiling and seams (MAP2_PLAN.md, lane KT): how each Hesper face texture may be cut. One source for the kit, the
# seam pass (`seam_grid`, run by `dump` on every rooms.yml) and tests/seams_blv.py.
# - MODULE: the texture's visible tile lines in texels [u, v] (chitin plates every 128, brick courses every 64); a cut
#   between two of them shows a part tile. 0: no lines that way (bricks are cut anywhere along a course).
# - ORGANIC: no tile lines at all (flesh, skin, bone, raw basalt, lava): a cut anywhere is invisible, only a step in
#   the pattern (phase) shows.
# - STRUCTURAL: girders, trims, horn and bone strips: a join onto them is a structural line; strips of them are scaled
#   to show one whole course across their short side.
# - SPECIAL: pictures meant whole (doors, irises, hatches, the portal, lamp mounts).
MODULE = {'hh_chitpan': (128, 128), 'hh_chitfl': (128, 128), 'hh_wariron': (128, 128), 'hh_forgeir': (128, 128),
          'hh_obsgilt': (128, 128), 'hh_alovgfl': (128, 128), 'hh_alloyfl': (128, 128), 'hh_spirevn': (128, 256),
          'hh_basblk': (0, 64), 'hh_grate': (32, 32), 'hh_alloywl': (256, 256), 'hh_alovgwl': (256, 256),
          'hh_hullbur': (256, 256), 'hh_graft': (512, 256), 'hh_chitgir': (0, 64), 'hh_alloytr': (64, 64),
          'hh_alwin': (256, 64), 'hh_horn': (128, 0), 'hh_obsembr': (128, 128)}
ORGANIC = {'hh_fleshcm', 'hh_fleshwl', 'hh_fleshvn', 'hh_skin', 'hh_bone', 'hh_bonegld', 'hh_ivory', 'hh_basraw', 'hh_obsflr', 'hh_glascl',
           'hh_molten', 'hh_sulphur', 'hh_resinfl', 'hh_fleshfl', 'hh_lavacrt', 'hh_wardray'}
STRUCTURAL = {'hh_chitgir', 'hh_alloytr', 'hh_horn', 'hh_bone', 'hh_bonegld', 'hh_ivory', 'hh_alwin', 'hh_grate'}
SPECIAL = {'hh_jawdoor', 'hh_iris', 'hh_hatch', 'hh_portal', 'hh_alloylt'}
# Atlas pieces laid by hand against a base wall texture (the Derelict's lamp mounts in the hull's tile, the graft's
# steel ends): {texture: base}. A wall that carries one keeps its laying as written (tests/texture_joins.py checks
# those joins), and the checker accepts such a piece where it continues its base's picture at its corners.
DECAL = {'hh_alloylt': 'hh_alloywl', 'hh_graft': 'hh_alloywl'}
# The picture of a special texture that is meant whole, where it is not the whole tile: [u0, v0, u1, v1] texels
# (the lamp mount in the hull's tile, tests/texture_joins.py).
PICTURE = {'hh_alloylt': (64, 48, 160, 240)}
GRID = 128          # the wall grid every kit piece snaps to: the plate module of the 256 wall textures


def module(texture, size=(256, 256)):
    """(u, v) tile module of a texture in texels; (0, 0) for an organic one (cut anywhere)."""
    if texture in ORGANIC:
        return (0, 0)
    return MODULE.get(texture, tuple(size))


def wall_grid(length):
    """The grid along a wall `length` long: a whole number of GRID modules, each `step` long (step / GRID is the
    scale the seam pass gives patterned surfaces on that wall). Kit pieces sit on multiples of `step` from the wall's
    start corner. None for a wall too short to hold whole modules within 25 % of their size (left unscaled)."""
    # An even number of modules where the scale allows, so pictures of two modules (the 256 alloy and hull panels)
    # end whole too.
    even = 2 * round(length / (2 * GRID))
    if even >= 2 and abs(length / even / GRID - 1) <= 0.15:
        return length / even
    for n in (round(length / GRID), int(length // GRID)):
        if n >= 1 and 0.75 <= length / n / GRID <= 1.34:
            return length / n
    return None


CURVE_TURN = 15.0       # degrees: outline corners turning less than this lie on one wall (a straight line or a curve)


def wall_line(poly, i):
    """Edge i of a counter-clockwise outline as part of its wall: the run of edges round corners that turn less than
    CURVE_TURN (outline corners on a straight wall, the facets of a round room). Returns (grid step, origin): the
    wall's texture runs from the run's left end, so the grid of edge i lies on the places `origin - k * step` along
    the edge from its start corner (origin: the edge's length plus the run's edges after it); step from `wall_grid`
    of the whole run, None as there. A run all the way round starts at corner 0."""
    n = len(poly)

    def unit(k):
        p0, p1 = poly[k % n], poly[(k + 1) % n]
        ln = math.dist(p0, p1)
        return ((p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln, ln) if ln else (0.0, 0.0, 0.0)

    def joined(k):
        """Edges k and k + 1 lie on one wall."""
        ax, ay, la = unit(k)
        bx, by, lb = unit(k + 1)
        return la > 0 and lb > 0 and ax * bx + ay * by >= math.cos(math.radians(CURVE_TURN))
    lengths = [unit(k)[2] for k in range(n)]
    if all(joined(k) for k in range(n)):
        return wall_grid(sum(lengths)), sum(lengths[i:])
    first, last = _line_span(n, i, joined)
    after = sum(lengths[k % n] for k in range(i + 1, last + 1))
    before = sum(lengths[k % n] for k in range(first, i))
    return wall_grid(before + lengths[i] + after), lengths[i] + after


def _line_span(n, i, joined):
    """(first, last) edge numbers (unwrapped) of the run of joined edges round edge i."""
    last = i
    while joined(last) and last + 1 < i + n:
        last += 1
    first = i
    while joined(first - 1) and first - 1 > i - n and first - 1 > last - n:
        first -= 1
    return first, last


def line_edges(poly, i):
    """The outline edges on edge i's wall (`wall_line`'s run), as edge numbers."""
    n = len(poly)

    def joined(k):
        p0, p1, p2 = poly[k % n], poly[(k + 1) % n], poly[(k + 2) % n]
        a = (p1[0] - p0[0], p1[1] - p0[1])
        b = (p2[0] - p1[0], p2[1] - p1[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        return la > 0 and lb > 0 and (a[0] * b[0] + a[1] * b[1]) / (la * lb) >= math.cos(math.radians(CURVE_TURN))
    if all(joined(k) for k in range(n)):
        return list(range(n))
    first, last = _line_span(n, i, joined)
    return [k % n for k in range(first, last + 1)]


def snap(value, step, how=round):
    """value snapped to the nearest (`math.floor`, `math.ceil`) multiple of step."""
    return how(round(value / step, 6)) * step


def surf(texture, w, h, fit=False):
    s = {'texture': texture, 'size': [w, h]}
    if fit:
        s['fit'] = True
    return s


BUTTON_SIZE = 48        # half again MM6 Hive's 32: it reads across a Hesper room
BUTTON_HEIGHT = 128     # the button's middle over its floor


def hive_button(**fields):
    """A switch as MM6 Hive's wall button (lane BT; the user, 2026-11-27: "rather use the buttons from The Hive mm6"):
    a block standing out of the wall, the Hive's purple X stud on its face (`hh_hvbtn` from MM6's hvtrim1, its
    quadrants glowing) and veined flesh sides (`hh_hvbtns`, MM6's hvwl3), pushed in by its event."""
    return {'height': BUTTON_HEIGHT, **fields, 'kind': 'button', 'size': [BUTTON_SIZE, BUTTON_SIZE], 'depth': 16,
            'off': surf('hh_hvbtn', 32, 32, fit=True), 'sides': surf('hh_hvbtns', 64, 64)}


def button_light(switch_id, room, at, height=BUTTON_HEIGHT):
    """A small violet light 48 in front of a Hive button (`at`), so a dark room shows it from its entrance."""
    return {'id': 'light:button_' + switch_id.split(':')[1], 'room': room, 'at': at, 'height': height, 'radius': 260,
            'color': [190, 120, 255]}


def exit_frame(room, edge, jamb, lintel, width=192, jamb_width=16):
    """Flush jambs and head around the native exit, aligned to its physical aperture (`width` wide, 256 high, in the
    middle of the wall). Lane KT: each jamb reaches from the aperture out to a line of the wall's grid (at least
    `jamb_width`), so the wall's plates end whole against it; the head is a trim of whole courses (a jamb's or head's
    own `offset` is dropped: the seam pass lays them)."""
    walls = room.setdefault('walls', [])
    wall = next((part for part in walls if part['wall'] == edge), None)
    if wall is None:
        wall = {'wall': edge}
        walls.append(wall)
    panels = wall.setdefault('panels', [])
    poly = room['outline']
    index = edge if not isinstance(edge, str) else wall_index(poly, edge)
    length = math.dist(poly[index], poly[(index + 1) % len(poly)])
    step, origin = wall_line(poly, index)
    step = step or GRID
    # The aperture's sides from the wall's middle; the frame's outer side on the first grid line past the jamb.
    half = width / 2
    centre = length / 2
    inner = (centre - half, centre + half)
    far = origin - math.floor(round((origin - (inner[1] + jamb_width)) / step, 6)) * step
    near = origin - math.ceil(round((origin - (inner[0] - jamb_width)) / step, 6)) * step
    near = q(near) if near >= 0 else q(inner[0] - jamb_width)
    far = q(far) if far <= length else q(inner[1] + jamb_width)
    jamb = {k: v for k, v in jamb.items() if k != 'offset'}
    lintel = {k: v for k, v in lintel.items() if k != 'offset'}
    for lo, hi in ((near, q(inner[0])), (q(inner[1]), far)):
        panels.append({'offset': lo, 'length': hi - lo, 'bottom': 0, 'height': 256, 'surface': jamb})
    panels.append({'offset': near, 'length': far - near, 'bottom': 256, 'height': 16, 'surface': lintel})


def opening_finishes(rooms, themes, openings, transition_floor, trim_centre=None):
    """Carry matching floor material through a doorway and finish both ends of its jamb moulding."""
    room_by_id = {room['id']: room for room in rooms}
    theme_by_id = {theme['id']: theme for theme in themes}
    for opening in openings:
        front, back = (room_by_id[opening[side]] for side in ('from', 'to'))
        front_theme, back_theme = (theme_by_id[room['theme']] for room in (front, back))
        floor = front_theme['floor']
        opening['threshold'] = floor if floor == back_theme['floor'] else transition_floor
        if trim_centre is None:
            continue
        height = opening['height']
        if height == 'full':
            height = min(front['ceiling'], back['ceiling']) - max(front['floor'], back['floor'])
        trim = front_theme['reveal']
        repeat = trim['size'][1]
        courses = max(1, round(height / repeat))
        opening['reveal'] = {**trim, 'offset': [0, trim_centre], 'scale': height / (courses * repeat)}


def _fall(s):
    """Lava on an upright face is a fall (lane V-DL): art/liquids_hesper.yml's lava_hesper_fall (hh_lavafl), molten
    and flowing down, not the pools' crust plates (lava_hesper_dungeon's `crust`)."""
    if isinstance(s, dict) and s.get('texture') == 'lavatyl':
        return {**s, 'texture': 'hh_lavafl', 'flow': s.get('flow', 'down')}
    return s


def lava_falls(data):
    """Every upright lava face of a rooms.yml (walls, panels, bands, platform and pillar sides, level edges, the
    themes' walls, bands and reveals) becomes a fall (`_fall`); floors, level tops and platform tops stay pools."""
    for t in data.get('themes') or []:
        for key in ('wall', 'reveal'):
            if key in t:
                t[key] = _fall(t[key])
        for band in t.get('bands') or []:
            band['surface'] = _fall(band.get('surface'))
    for r in data['rooms']:
        for w in r.get('walls') or []:
            if 'surface' in w:
                w['surface'] = _fall(w['surface'])
            for p in w.get('panels') or []:
                p['surface'] = _fall(p.get('surface'))
        for band in r.get('bands') or []:
            band['surface'] = _fall(band.get('surface'))
        for p in r.get('platforms') or []:
            for key in ('surface', 'end_surface'):
                if key in p:
                    p[key] = _fall(p[key])
        for p in r.get('pillars') or []:
            if 'surface' in p:
                p['surface'] = _fall(p['surface'])
        for lv in r.get('levels') or []:
            if 'edge' in lv:
                lv['edge'] = _fall(lv['edge'])


def dump(path, data):
    """Write a project file. A rooms.yml (rooms and themes) first gets the seam pass (`seam_grid`), an objects.yml
    after it the doors' part of it (`seam_doors`)."""
    if isinstance(data, dict) and isinstance(data.get('rooms'), list) and 'themes' in data:
        lava_falls(data)
        seam_grid(data)
    elif isinstance(data, dict) and data.get('doors') and _LAID:
        seam_doors(data)
    with open(path, 'w') as f:
        yaml.safe_dump(data, f, sort_keys=False, width=120, default_flow_style=None)


def ngon_side(poly, angle_deg):
    """The side of a counter-clockwise polygon whose outward normal is nearest angle_deg: (p0, p1)."""
    best = None
    for i in range(len(poly)):
        p0, p1 = poly[i], poly[(i + 1) % len(poly)]
        tx, ty = p1[0] - p0[0], p1[1] - p0[1]
        a = math.degrees(math.atan2(-tx, ty))
        d = abs((a - angle_deg + 180) % 360 - 180)
        if best is None or d < best[0]:
            best = (d, p0, p1)
    return best[1], best[2]


def alcove(poly, angle_deg, gap, depth):
    """A room behind the polygon's side at angle_deg, as wide as the side, its near wall exactly parallel
    (whole-unit corners: the near wall is the side moved out by a whole-unit vector)."""
    p0, p1 = ngon_side(poly, angle_deg)
    tx, ty = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(tx, ty)
    nx, ny = ty / ln, -tx / ln
    g = (round(nx * gap), round(ny * gap))
    d = (round(nx * (gap + depth)), round(ny * (gap + depth)))
    return [[p1[0] + g[0], p1[1] + g[1]], [p0[0] + g[0], p0[1] + g[1]],
            [p0[0] + d[0], p0[1] + d[1]], [p1[0] + d[0], p1[1] + d[1]]]


# CALIBRATION.md round 3: the rooms' base darkness (BLV minimum ambient level, 0 bright to 31 dark). 16 is an
# ambient of 0.47 before the bake's ambient_scale (maps/bake.py), so corners go dark and light pools round its source.
ROOM_AMBIENT = 16


WALL_NAMES = {'south': 270.0, 'east': 0.0, 'north': 90.0, 'west': 180.0}


def edge_normal_deg(poly, i):
    """Outward normal angle (degrees) of edge i of a counter-clockwise polygon."""
    p0, p1 = poly[i], poly[(i + 1) % len(poly)]
    return math.degrees(math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1])) % 360


def wall_rects(poly, wall):
    """The (lo, hi, bottom, top) rectangles of a wall's panels, along the wall from its start corner."""
    length = None
    out = []
    for p in wall.get('panels', []):
        if p.get('at') == 'centre':
            if length is None:
                key = wall['wall']
                if isinstance(key, str):
                    key = wall_index(poly, key)
                length = math.dist(poly[key], poly[(key + 1) % len(poly)])
            lo = (length - p['length']) / 2 + p.get('offset', 0)
        elif p.get('from') == 'end':
            key = wall['wall'] if not isinstance(wall['wall'], str) else wall_index(poly, wall['wall'])
            length = math.dist(poly[key], poly[(key + 1) % len(poly)])
            lo = length - p.get('offset', 0) - p['length']
        else:
            lo = p.get('offset', 0)
        bottom = p.get('bottom', -1e9)
        top = bottom + p['height'] if 'height' in p else 1e9
        out.append((lo, lo + p['length'], bottom, top))
    return out


def wall_index(poly, name):
    target = WALL_NAMES[name]
    return min(range(len(poly)), key=lambda i: abs((edge_normal_deg(poly, i) - target + 180) % 360 - 180))


def hive_walls(room, pilaster, frieze, spacing=256, width=96, frieze_height=64, skip=(), ribs=None, rib_width=40,
               full=False):
    """CALIBRATION.md round 4, the MM6 Hive pattern on a room's walls: upright `pilaster`s every `spacing` (`width`
    wide, from the floor to under the frieze), optionally a thinner `ribs` member in the middle of each bay, and a
    `frieze` band under the ceiling; the room's own wall surface (flesh) shows between, its bands (basalt) at the foot.
    Pilasters and ribs show whole picture modules across (`upright`).
    Panels already on a wall (exit frames, hull grafts, lamps) keep their place: new ones go round them. `full`: for a
    room whose floor or ceiling rakes, members run the whole height and there is no frieze."""
    poly = room['outline']
    walls = room.setdefault('walls', [])
    height = room['ceiling'] - room.get('floor', 0)
    top = height - (0 if full else frieze_height)
    for i in range(len(poly)):
        if i in skip:
            continue
        length = math.dist(poly[i], poly[(i + 1) % len(poly)])
        named = [w for w in walls
                 if w['wall'] == i or (isinstance(w['wall'], str) and wall_index(poly, w['wall']) == i)]
        taken = [r for w in named for r in wall_rects(poly, w)]
        panels = []

        def free(lo, hi, bottom, ceiling):
            return all(hi <= a or lo >= b or ceiling <= c or bottom >= d for a, b, c, d in taken)

        def add(lo, hi, bottom, ceiling, surface):
            lo, hi = q(lo), q(hi)
            if hi - lo < 8 or not free(lo, hi, bottom, ceiling):
                return
            panel = {'offset': lo, 'length': hi - lo, 'surface': surface}
            if surface is not frieze:
                panel['surface'] = upright(surface, hi - lo, None if full else ceiling)
            if not full:
                panel.update(bottom=bottom, height=ceiling - bottom)
            panels.append(panel)

        if not full:
            # The frieze runs the wall's length, broken round panels already there.
            cuts = sorted((a, b) for a, b, c, d in taken if not (height <= c or top >= d))
            x = 0.0
            for a, b in cuts + [(length, length)]:
                if a > x:
                    add(x, a, top, height, frieze)
                x = max(x, b)
        count = int(length // spacing)
        if count >= 1:
            gap = (length - count * spacing) / 2
            for k in range(count):
                left = gap + k * spacing + (spacing - width) / 2
                add(left, left + width, 0, top, pilaster)
                if ribs is not None and k + 1 < count:
                    mid = gap + (k + 1) * spacing
                    add(mid - rib_width / 2, mid + rib_width / 2, 0, top, ribs)
        if not panels:
            continue
        wall = named[0] if named else None
        if wall is None:
            wall = {'wall': i}
            walls.append(wall)
        wall.setdefault('panels', []).extend(panels)


def upright(surface, width, top):
    """An upright member's surface (a pilaster, a rib strip): whole picture modules across its `width`, from its own
    left side, v counted from the floor (its top `top` above the floor; None on a raking wall)."""
    if not _tileable(surface) or _free(surface):
        return surface
    mu = module(surface['texture'], surface['size'])[0]
    scale = width / (max(1, round(width / mu)) * mu) if mu else 1.0
    return lay_surface(surface, scale, 0, 0 if top is None else -top / scale)


def ray_points(centre, angle, radii, reach=24):
    """Whole-unit points at `radii` from `centre` along the direction `angle` (radians), exactly on one line (a
    primitive whole-unit step direction within about a degree, components at most `reach`), so the stretches of a rib
    between them lie in one plane and its picture runs on. Returns [(x, y), ...] and the radii they actually have."""
    ca, sa = math.cos(angle), math.sin(angle)
    best = None
    for dx in range(-reach, reach + 1):
        for dy in range(-reach, reach + 1):
            if (dx or dy) and math.gcd(dx, dy) == 1:
                ln = math.hypot(dx, dy)
                err = math.acos(max(-1.0, min(1.0, (dx * ca + dy * sa) / ln)))
                if best is None or err < best[0] - 1e-9 or (abs(err - best[0]) < 1e-9 and ln < best[3]):
                    best = (err, dx, dy, ln)
    _, dx, dy, ln = best
    base = (q(centre[0] + radii[0] * ca), q(centre[1] + radii[0] * sa))
    points, actual = [], []
    for r in radii:
        k = round((r - radii[0]) / ln)
        p = (base[0] + dx * k, base[1] + dy * k)
        points.append([p[0], p[1]])
        actual.append((p[0] - centre[0]) * ca + (p[1] - centre[1]) * sa)
    return points, actual


def cone_ribs(centre, radius, sides, wall_top, apex, top_scale, surface, count=None, width=48, depth=40,
              start_angle=None, inset=24):
    """Raking ribs up the leaning sides of a room's whole-ceiling level (a cone from the walls at `wall_top` to a
    flat top at `apex`, `top_scale` of the outline): one beam per rib, from just inside the wall up to the top's
    edge, its upper face `inset` under the leaning ceiling. Returns beams."""
    apothem = radius * math.cos(math.pi / sides)
    top_r = apothem * top_scale
    beams = []
    count = count or sides
    a0 = start_angle if start_angle is not None else 90.0     # side middles (ngon flat=90): the slope is radial
    for k in range(count):
        a = math.radians(a0 + k * 360.0 / count)
        r_lo, r_hi = apothem - 8, top_r + 16
        def z_at(r):
            return wall_top + (apex - wall_top) * (apothem - r) / (apothem - top_r)
        (p_lo, p_hi), (r_lo, r_hi) = ray_points(centre, a, (r_lo, r_hi))
        beams.append({'path': [p_lo, p_hi], 'width': width, 'depth': depth,
                      'bottom': q(z_at(r_lo) - depth - inset), 'bottom_end': q(z_at(r_hi) - depth - inset),
                      'surface': surface})
    return beams


# --- The seam pass (lane KT) -------------------------------------------------------------------------------------

TRIM_HEIGHT = 64        # a structural texture this tall or less is a trim: each strip shows whole courses of it
# Surfaces the pass lays get the Studio's `anchor: world` (their upright faces take texels from the map's origin), so
# every piece of a plane continues one picture: wall pieces, panels, a flight's step sides, a beam's stretches.
WORLD = True


def _tileable(surface):
    return isinstance(surface, dict) and 'size' in surface and not any(surface.get(k) for k in ('fit', 'liquid',
                                                                                                    'sky'))


def _free(surface):
    """A surface the pass leaves as written: the generator's own `offset`, `scale` or `anchor`, or `seam: False`."""
    return any(k in surface for k in ('offset', 'scale', 'anchor')) or surface.get('seam') is False


def lay_surface(surface, scale, du, dv, world=False):
    """A copy of `surface` at `scale` with its picture moved by (du, dv) texels; `world`: anchored to the map's
    origin (kit constants are shared dicts: never changed in place)."""
    out = dict(surface)
    w, h = surface['size']
    if abs(scale - 1.0) > 1e-6:
        out['scale'] = round(scale, 5)
    u, v = int(round(du)) % w, int(round(dv)) % h
    if world:
        out['anchor'] = 'world'
    if u or v:
        out['offset'] = [u, v]
    return out


def lay_world(surface, scale, u0, z0):
    """`surface` anchored to the world at `scale`, its picture starting (u 0, v 0) where the world u along the face
    is `u0` (map units) and at height `z0` (absolute)."""
    if not WORLD:
        return lay_surface(surface, scale, 0, 0)
    return lay_surface(surface, scale, -u0 / scale, z0 / scale, world=True)


def _trim_scale(texture, size, height):
    """Scale of a trim strip `height` tall: whole courses of its picture across it."""
    th = size[1]
    return height / (max(1, round(height / th)) * th)


def _is_trim(surface):
    return surface['texture'] in STRUCTURAL and surface['size'][1] <= TRIM_HEIGHT


def _patterned(surface):
    return any(module(surface['texture'], surface['size']))


def wall_frame(poly, i):
    """Edge i's place on the world grid: (grid step or None, the world u (along the edge, toward its start corner)
    where its wall's picture starts). Seen from the room a wall's texture runs from the wall's left end toward the
    edge's start corner."""
    p0, p1 = poly[i], poly[(i + 1) % len(poly)]
    ln = math.dist(p0, p1)
    rx, ry = world_right(p0[0] - p1[0], p0[1] - p1[1])
    step, origin = wall_line(poly, i)
    # u at the edge's left end (its end corner) is the length of the wall beyond it (origin - ln): round a curve the
    # picture runs on from facet to facet.
    return step, p1[0] * rx + p1[1] * ry - (origin - ln)


def world_right(dx, dy):
    """The direction the Studio's `anchor: world` runs u in along a face whose u runs toward (dx, dy): on a 64th of a
    turn (IndoorLowering addFace)."""
    turn = 2 * math.pi / 64
    a = round(math.atan2(dy, dx) / turn) * turn
    return math.cos(a), math.sin(a)


def lay_panel(surface, step, u0, z_foot, z_top=None, height=None):
    """A wall panel's surface on its wall's grid: patterned pictures at the wall's grid scale (step / GRID) from the
    wall's left end (`u0`, wall_frame) and its foot `z_foot` (absolute, over the bands); trims (girders) scaled to
    whole courses across a strip `height` tall, hanging from its top `z_top`."""
    if not _tileable(surface) or _free(surface):
        return surface
    if _is_trim(surface) and height:
        # Trims run from the world's origin: strips of one height stacked or end to end continue each other.
        scale = _trim_scale(surface['texture'], surface['size'], height)
        return lay_world(surface, scale, 0, z_top)
    scale = step / GRID if step and _patterned(surface) else 1.0
    return lay_world(surface, scale, u0, z_foot)


_LAID = {}             # the last seam pass: {'rooms': rooms.yml data, (room id, edge): (surface, step, u0, foot)}


def seam_doors(objects):
    """A tiled door leaf (`tile: true`: a secret door, a leaf of the wall's own plates) laid as the wall of the
    opening's `from` room is (the seam pass on rooms.yml, run just before): its plates go on through the leaf."""
    from kit import door_spans
    rooms = _LAID['rooms']
    openings = {o['id']: o for o in rooms.get('openings', [])}
    outlined = [r for r in rooms['rooms'] if 'outline' in r]
    for door in objects.get('doors') or []:
        surface = door.get('surface')
        o = openings.get(door.get('opening'))
        if not door.get('tile') or o is None or not _tileable(surface) or _free(surface) or o.get('in') == 'floor':
            continue
        if not all(any(r['id'] == o[k] for r in outlined) for k in ('from', 'to')):
            continue
        spans = door_spans(outlined, [o]).get(o['from'], [])
        if spans and (o['from'], spans[0][0]) in _LAID:
            _, step, u0, foot = _LAID[(o['from'], spans[0][0])]
            door['surface'] = lay_panel(surface, step, u0, foot)


def seam_grid(data):
    """The seam pass over rooms.yml data, run by `dump`: every coplanar piece of one texture continues one picture,
    patterned pictures hold whole modules along each wall, trims show whole courses.

    Per wall (edge) of a room with an outline: the grid is `wall_line`'s (a whole number of modules over the straight
    line the edge lies on); the wall's patterned surface and the patterned panels on it are scaled to it; all of them
    are anchored to the world (`anchor: world`) with the picture starting at the line's left end and at the wall's foot
    over its bands; trims are scaled to whole courses and hang from their own top; bands become the room's own,
    patterned ones scaled to whole courses and counted from their foot. Platforms, a flight's steps (on a wall's line
    they take that wall's laying), beams, pillars, parapets and level sides are anchored to the world too.
    Surfaces with their own `offset`, `scale` or `anchor`, `fit`, liquids and sky are left as written; `seam: False`
    on a surface keeps it as written too (and is removed here)."""
    themes = {t['id']: t for t in data.get('themes', [])}
    default_theme = (data.get('defaults') or {}).get('theme')
    _LAID.clear()
    _LAID['rooms'] = data
    _SPANS.clear()
    if WORLD and FRAMING:
        from kit import door_spans
        outlined = [r for r in data['rooms'] if 'outline' in r and 'path' not in r]
        ids = {r['id'] for r in outlined}
        for o in data.get('openings', []):
            # Plain rectangular doorways only: an arch's head rakes, a panel may not cut it.
            if o.get('from') in ids and o.get('to') in ids and 'shape' not in o and 'apex' not in o:
                for rid, spans in door_spans(outlined, [o]).items():
                    _SPANS.setdefault(rid, []).extend(spans)
    for room in data['rooms']:
        theme = themes.get(room.get('theme', default_theme), {})
        floor = room.get('floor', 0)
        poly = room.get('outline')
        walls = {}
        if poly and 'path' not in room:
            walls = _lay_walls(room, theme)
        elif 'path' in room:
            # A tunnel's wall panels (strips along it): each patterned strip shows whole modules across.
            for w in room.get('walls', []):
                for p in w.get('panels', []):
                    if 'length' in p and _tileable(p.get('surface')) and not _free(p['surface']) \
                            and _patterned(p['surface']) and p['surface']['texture'] not in STRUCTURAL:
                        p['surface'] = upright(p['surface'], p['length'], None)
        if WORLD:
            _lay_parts(room, theme, floor, walls)
    if WORLD:
        # A doorway's floor (its threshold) as the rooms' floors are laid, not from its own corner.
        for opening in data.get('openings', []):
            if 'threshold' in opening:
                opening['threshold'] = _world(opening['threshold'], 0)
    _strip_seam_marks(data)
    return data


def _lay_bands(bands, floor):
    out = []
    bottom = 0
    for band in sorted(bands, key=lambda b: b['height']):
        surface = band['surface']
        height = band['height'] - bottom
        if _tileable(surface) and not _free(surface):
            if _is_trim(surface):
                surface = lay_world(surface, _trim_scale(surface['texture'], surface['size'], height), 0,
                                    floor + band['height'])
            else:
                mv = module(surface['texture'], surface['size'])[1]
                scale = height / (max(1, round(height / mv)) * mv) if mv and height >= mv / 2 else 1.0
                surface = lay_world(surface, scale, 0, floor + bottom)
        out.append({**band, 'surface': surface})
        bottom = band['height']
    return out


def _lay_walls(room, theme):
    """Lay the walls, bands and panels of a room; returns {edge: (wall surface as laid, step, u0)}."""
    poly = room['outline']
    walls = room.setdefault('walls', [])
    floor = room.get('floor', 0)
    height = room['ceiling'] - floor
    bands = room.get('bands', theme.get('bands', [])) or []
    band_top = max((b['height'] for b in bands), default=0)
    raking = any(k in room for k in ('slope', 'ceiling_slope', 'floor_points', 'ceiling_points', 'floor_plane',
                                     'ceiling_plane'))
    banded = {}
    if bands and WORLD:
        room['bands'] = _lay_bands(bands, floor)
        # A panel of a band's texture (a jamb of the band's stone) is laid as that band, so the two continue.
        banded = {b['surface']['texture']: b['surface'] for b in room['bands'] if not _is_trim(b['surface'])}
    by_edge = {}
    for w in walls:
        key = w['wall'] if not isinstance(w['wall'], str) else wall_index(poly, w['wall'])
        by_edge.setdefault(key, []).append(w)
    laid = {}
    for i in range(len(poly)):
        length = math.dist(poly[i], poly[(i + 1) % len(poly)])
        step, u0 = wall_frame(poly, i)
        entries = by_edge.get(i, [])
        own = next((w for w in entries if 'surface' in w), None)
        surface = own['surface'] if own else theme.get('wall')
        foot = floor + (0 if any(w.get('bands') is False for w in entries) else band_top)
        if any(_has_decal(w, theme) for k in line_edges(poly, i) for w in by_edge.get(k, [{'wall': k}])):
            laid[i] = (surface, None, 0.0, length)       # hand-laid decals: the wall's line stays as written
            continue
        if _tileable(surface) and not _free(surface):
            scale = step / GRID if step and _patterned(surface) else 1.0
            new = lay_world(surface, scale, u0, foot)
            if new != surface:
                if own is None:
                    own = {'wall': i}
                    walls.append(own)
                    entries.append(own)
                own['surface'] = new
                surface = new
        laid[i] = (surface, step, u0, length)
        _LAID[(room['id'], i)] = (surface, step, u0, foot)
        if FRAMING and step and _tileable(surface) and _patterned(surface):
            entries = _frame_wall(room, i, length, wall_line(poly, i)[1], step, foot - floor, height, surface,
                                  entries, by_edge, walls, raking)
        for w in entries:
            for p in w.get('panels', []):
                bottom = p.get('bottom', 0)
                h = p.get('height', height - bottom if 'bottom' in p else None)
                surface = p['surface']
                if isinstance(surface, dict) and surface.get('texture') in banded and _tileable(surface) \
                        and not _free(surface):
                    p['surface'] = banded[surface['texture']]
                else:
                    p['surface'] = lay_panel(surface, step, u0, foot, floor + bottom + (h or 0), h)
    return laid


FRAMING = True         # lane KT: panel and doorway frames, level sides and blocks in whole modules
CORNERS = 30           # most panel sides (or edges) on one wall the framing lets it have (Studio: 20 corners a face)
DRESSED_WALL = 4       # panels on a wall above which its doorways are not framed
FRAME = 16             # the width of a frame strip the pass puts round a panel or a doorway off the wall's grid
FRAME_TEXTURES = {     # (upright strips, level strips) by the wall's texture family
    'hive': ({'texture': 'hh_bone', 'size': [256, 256]}, {'texture': 'hh_chitgir', 'size': [256, 64]}),
    'alloy': ({'texture': 'hh_alloytr', 'size': [256, 64]}, {'texture': 'hh_alloytr', 'size': [256, 64]}),
}


def _panel_span(poly, edge, panel, length):
    """A panel's (start along the wall from its start corner, length)."""
    if panel.get('at') == 'centre':
        lo = (length - panel['length']) / 2 + panel.get('offset', 0)
    elif panel.get('from') == 'end':
        lo = length - panel.get('offset', 0) - panel['length']
    else:
        lo = panel.get('offset', 0)
    return lo, panel['length']


def _frame_wall(room, i, length, origin, step, foot, height, wall_surface, entries, by_edge, walls, raking=False):
    """Frame what would cut the wall's plates off their grid: a panel of another (not structural) texture whose side
    meets the wall's own surface off a grid line, and a doorway whose side or head does, get a FRAME-wide strip (bone
    upright, girder level; alloy trim in the alloy rooms) on that side, inside the panel or outside the doorway, so
    the plates end on a structural member (MAP2_PLAN.md: joins between different textures meet on a structural line).
    Positions along the wall from its start corner; heights above the room's floor. On a raking wall only the
    upright sides of whole-height panels are framed (whole-height strips: a panel there may not cut the raking edge).
    Returns the wall's entries."""
    family = 'alloy' if wall_surface['texture'] in ('hh_alloywl', 'hh_alovgwl', 'hh_hullbur') else 'hive'
    upright, level = FRAME_TEXTURES[family]

    def on_u(a):
        k = (origin - a) / step
        return abs(k - round(k)) * step <= 1.5 or a <= 1.5 or a >= length - 1.5

    def on_v(z):
        k = (z - foot) / step
        return abs(k - round(k)) * step <= 1.5 or z <= 1.5 or z >= height - 1.5

    rects = []
    for w in entries:
        for p in w.get('panels', []):
            lo, span = _panel_span(None, i, p, length)
            b = p.get('bottom', 0)
            rects.append([lo, lo + span, b, b + p.get('height', height - b), p, w])

    def touched(lo, hi, b, t, skip):
        """Another panel covers the whole strip (lo..hi, b..t) beside a side (else a sliver of wall shows there)."""
        if hi - lo > t - b:
            span = [(max(r[0], lo), min(r[1], hi)) for r in rects if r[4] is not skip
                    and r[2] < t - 0.5 and r[3] > b + 0.5 and r[0] < hi - 0.5 and r[1] > lo + 0.5]
            full = hi - lo
        else:
            span = [(max(r[2], b), min(r[3], t)) for r in rects if r[4] is not skip
                    and r[0] < hi - 0.5 and r[1] > lo + 0.5 and r[2] < t - 0.5 and r[3] > b + 0.5]
            full = t - b
        span.sort()
        got, x = 0.0, None
        for a, z in span:
            x = a if x is None else max(x, a)
            if z > x:
                got += z - x
                x = z
        return got >= full - 2

    def free(lo, hi, b, t, skip=None):
        return lo >= -0.5 and hi <= length + 0.5 and all(
            r[4] is skip or hi <= r[0] + 0.5 or lo >= r[1] - 0.5 or t <= r[2] + 0.5 or b >= r[3] - 0.5 for r in rects)

    added = []

    def add(lo, hi, b, t, surface, whole=False):
        strip = {'offset': q(lo), 'length': q(hi) - q(lo), 'surface': surface}
        if not whole:
            strip.update(bottom=q(b), height=q(t) - q(b))
        rects.append([lo, hi, b, t, strip, None])
        added.append(strip)

    for r in list(rects):
        lo, hi, b, t, p, w = r
        surface = p.get('surface')
        if not _tileable(surface) or _free(surface) or any(k in p for k in ('id', 'cover', 'at', 'from')):
            continue
        tex = surface['texture']
        if tex in STRUCTURAL or tex in SPECIAL or tex in DECAL or tex == wall_surface['texture']:
            continue
        if hi - lo < 4 * FRAME or t - b < 4 * FRAME:
            continue

        # Which sides meet the wall's own surface off its grid (nothing else of the wall beyond them).
        # (A side some other panel already touches needs no frame; one with a sliver of wall beside it does.)
        left = not on_u(lo) and not touched(lo - 1.5, lo, b, t, p)
        right = not on_u(hi) and not touched(hi, hi + 1.5, b, t, p)
        # On a raking wall a whole-height panel takes whole-height side strips only; a panel with its own bottom
        # and top (clear of the raking edges) is framed inside itself like any other.
        whole = raking and 'bottom' not in p and 'height' not in p
        under = not whole and b > foot + 1.5 and not on_v(b) and not touched(lo, hi, b - 1.5, b, p)
        over = not whole and t < height - 1.5 and not on_v(t) and not touched(lo, hi, t, t + 1.5, p)
        # The Studio cuts a wall into columns at every panel side and row at every panel edge, and a face that runs
        # the wall's length (a band, the frieze) takes a corner at each: keep a wall under CORNERS of them.
        xs = {round(v) for rr in rects for v in rr[:2]} | {round(v) for sp in _SPANS.get(room['id'], [])
                                                          if sp[0] == i for v in sp[1:3]}
        zs = {round(v) for rr in rects for v in rr[2:4]}
        if left and len(xs | {round(lo + FRAME)}) > CORNERS:
            left = False
        xs.add(round(lo + FRAME)) if left else None
        if right and len(xs | {round(hi - FRAME)}) > CORNERS:
            right = False
        if under and len(zs | {round(b + FRAME)}) > CORNERS:
            under = False
        zs.add(round(b + FRAME)) if under else None
        if over and len(zs | {round(t - FRAME)}) > CORNERS:
            over = False
        if not (left or right or under or over):
            continue
        nlo, nhi = lo + (FRAME if left else 0), hi - (FRAME if right else 0)
        nb, nt = b + (FRAME if under else 0), t - (FRAME if over else 0)
        if left:
            add(lo, nlo, b, t, upright, whole)
        if right:
            add(nhi, hi, b, t, upright, whole)
        if under:
            add(nlo, nhi, b, nb, level)
        if over:
            add(nlo, nhi, nt, t, level)
        p['offset'], p['length'] = q(nlo), q(nhi) - q(nlo)
        if 'bottom' in p or under:
            p['bottom'] = q(nb)
        if 'height' in p or under or over:
            p['height'] = q(nt) - q(nb)
        r[:4] = [nlo, nhi, nb, nt]
    # Doorways in this wall: jambs and a head where their sides and top fall off the grid (not on a dressed wall:
    # the Studio cuts a wall face into at most 20 corners, and a dressed wall frames its doorways itself).
    busy = raking or len(rects) - len(added) > DRESSED_WALL
    for e, lo, hi, b, t in [] if busy else _SPANS.get(room['id'], []):
        if e != i or b < 0 or t > height:
            continue
        head = t < height - FRAME - 1.5 and not on_v(t)
        top = t + FRAME if head else t
        if not on_u(lo) and free(lo - FRAME, lo, b, top):
            add(lo - FRAME, lo, b, top, upright)
        if not on_u(hi) and free(hi, hi + FRAME, b, top):
            add(hi, hi + FRAME, b, top, upright)
        if head and free(lo, hi, t, top):
            add(lo, hi, t, top, level)
    if added:
        entry = entries[0] if entries else None
        if entry is None:
            entry = {'wall': i}
            walls.append(entry)
            entries = entries + [entry]
            by_edge.setdefault(i, entries)
        entry.setdefault('panels', []).extend(added)
    return entries


_SPANS = {}            # door_spans of the rooms.yml the seam pass is laying


def _has_decal(entry, theme):
    surfaces = [entry.get('surface', theme.get('wall'))] + [p.get('surface') for p in entry.get('panels', [])]
    return any(isinstance(x, dict) and x.get('texture') in DECAL for x in surfaces)


def _world(surface, z0):
    if surface is None or not _tileable(surface) or _free(surface):
        return surface
    return lay_world(surface, 1.0, 0, z0)


def _on_line(poly, i, a, b):
    """Both points on the straight line of edge i (within a unit)."""
    p0, p1 = poly[i], poly[(i + 1) % len(poly)]
    ln = math.dist(p0, p1)
    return all(abs((p[0] - p0[0]) * (p1[1] - p0[1]) - (p[1] - p0[1]) * (p1[0] - p0[0])) / ln <= 1.0
               for p in (a, b))


def _lay_parts(room, theme, floor, walls):
    poly = room.get('outline')
    if any(isinstance(lv.get('edge'), dict) and lv['edge'].get('texture') in DECAL for lv in room.get('levels', [])):
        return          # a room built round a hand-laid decal (D03's grafted crack): its parts stay as written
    stacks = {}
    for p in room.get('platforms', []):
        if 'at' in p and 'size' in p and 'rise' in p:
            stacks.setdefault((tuple(p['at']), p.get('facing', 0)), []).append(p)
        elif 'surface' in p:
            p['surface'] = _world(p['surface'], floor + p.get('base', 0))
    for blocks in stacks.values():
        blocks.sort(key=lambda b: b.get('base', 0))
        first = blocks[0]
        foot = floor + first.get('base', 0)
        long_axis = 0 if first['size'][0] >= first['size'][1] else 1
        width = first['size'][long_axis]
        n = max(1, round(width / GRID))
        whole = width / (n * GRID) if 0.7 <= width / (n * GRID) <= 1.4 else None
        for b in blocks:
            surface = b.get('surface')
            if FRAMING and whole and surface is not None and _tileable(surface) and not _free(surface) \
                    and _patterned(surface) and not b.get('top_slope') and not b.get('top_heights'):
                # A block's long sides each start at its corner: whole modules across the stack's widest foot, the
                # upper blocks of a stack continuing the lowest one's picture (v counted from the stack's foot).
                along = b['size'][long_axis]
                top = b.get('base', 0) + b['rise']
                b['surface'] = lay_surface(surface, whole, (width - along) / 2 / whole,
                                           (first.get('base', 0) - top) / whole)
            elif 'surface' in b:
                b['surface'] = _world(b['surface'], foot)
            if 'top_surface' in b:
                b['top_surface'] = _world(b['top_surface'], 0)
            if 'end_surface' in b and b['end_surface'].get('fit') is False:
                b['end_surface'] = _world(b['end_surface'], foot)
    for f in room.get('flights', []):
        # Treads as the room's floor is laid (from the map's origin), not each step from its own corner.
        tread = f.get('tread', theme.get('floor'))
        if tread is not None and _tileable(tread) and not _free(tread):
            f['tread'] = _world(tread, 0)
        if 'riser' in f:
            f['riser'] = _world(f['riser'], floor)
            continue
        # Steps cut in the room's stone: the band's (organic) texture, whose cuts do not show on 32-high risers;
        # else the room's wall, laid as the wall whose line a side lies on, or from the world.
        band = next((b['surface'] for b in sorted(room.get('bands', theme.get('bands', [])) or [],
                                                  key=lambda b: b['height'])
                     if _tileable(b['surface']) and b['surface']['texture'] in ORGANIC), None)
        if band is not None:
            f['riser'] = _world({k: v for k, v in band.items() if k not in ('offset', 'scale', 'anchor')}, floor)
            continue
        width = f.get('width', 192)
        (x0, y0), (x1, y1) = f['from'], f['to']
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / ln * width / 2, (x1 - x0) / ln * width / 2
        riser = None
        for i, (surface, step, u0, length) in (walls or {}).items():
            for sgn in (-1, 1):
                if poly and _on_line(poly, i, (x0 + sgn * nx, y0 + sgn * ny), (x1 + sgn * nx, y1 + sgn * ny)):
                    riser = surface
        wall = riser or theme.get('wall')
        if wall is not None and _tileable(wall):
            f['riser'] = wall if riser is not None else _world(wall, floor)
    for key in ('beams', 'pillars', 'parapets'):
        for part in room.get(key, []):
            if 'surface' in part:
                part['surface'] = _world(part['surface'], floor)
    # A room whose levels carry a decal (D03's graft round its crack) keeps all its level sides as written: they meet.
    decal_levels = any(isinstance(lv.get('edge'), dict) and lv['edge'].get('texture') in DECAL
                       for lv in room.get('levels', []))
    for level in [] if decal_levels else room.get('levels', []):
        if ('edge' in level or 'bank' not in level) and 'outline' in level:
            edge = level.get('edge', theme.get('wall'))
            if edge is not None and _tileable(edge) and not _free(edge) and edge['texture'] not in DECAL:
                level['edge'] = _level_edge(edge, level['outline']) if FRAMING else _world(edge, floor)
    for level in room.get('ceiling_levels', []):
        # Its upright sides (a leaning side keeps its own laying: `anchor` lays only upright faces).
        edge = level.get('edge')
        if edge is not None:
            level['edge'] = _world(edge, room['ceiling'])


def _level_edge(surface, outline):
    """A sunken or raised level's sides (each laid from its own corner): a patterned picture scaled so that as many
    sides as possible hold whole modules."""
    mu = module(surface['texture'], surface['size'])[0]
    if not mu:
        return surface
    sides = [math.dist(outline[k], outline[(k + 1) % len(outline)]) for k in range(len(outline))]
    best = None
    for side in sides:
        for n in (max(1, math.floor(side / mu)), max(1, math.ceil(side / mu))):
            scale = side / (n * mu)
            if not 0.7 <= scale <= 1.4:
                continue
            whole = sum(side2 for side2 in sides
                        if abs(side2 / (scale * mu) - round(side2 / (scale * mu))) * scale * mu <= 1.5)
            key = (whole, -abs(math.log(scale)))
            if best is None or key > best[0]:
                best = (key, scale)
    return surface if best is None else lay_surface(surface, best[1], 0, 0)


def _strip_seam_marks(node):
    if isinstance(node, dict):
        if node.get('seam') is False and 'texture' in node:
            del node['seam']
        for v in node.values():
            _strip_seam_marks(v)
    elif isinstance(node, list):
        for v in node:
            _strip_seam_marks(v)
