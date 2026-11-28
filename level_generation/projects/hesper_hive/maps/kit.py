"""Lane KD's Hive kit for the map-1 dungeons (D04, D06, D07, the Hall's wings): the MM6 Hive pattern as geometry.

The look (lanes/KD.md, concept/art/ref_mm6_hive.png, concept/kreegfall_art/materials/m02_dungeon_wall.png):
purple-black chitin triangle plates and girders as the dominant structure, red flesh membrane only as framed infill
panels between them, basalt at the foot, bone ribs over the ceilings, varied heights and niches; no texture on more
than about 45 % of a room's wall area.

- `hive_bays`: each wall cut into bays; a waisted chitin pier (two stacked platforms, bone on its flanks) stands against
  the wall between bays, a calm flesh panel framed by girder strips fills each bay, chitin plates above, a girder frieze
  under the ceiling. Piers and panels keep clear of the room's openings (`door_spans`).
- `rib_vault`: a raised hipped vault over a rectangular room with bone ribs springing from the piers.
- `dome_ribs`: bone ribs up a polygon room's cone ceiling from piers at its side middles.
- `horn`: a tapering horn or tusk (two stacked platforms in `hh_horn`).
"""
import math

from common import (GRID, q, surf, rect, ngon, edge_normal_deg, wall_grid, wall_line, module, lay_surface,  # noqa: F401,E501
                    wall_rects, wall_index,
                    ray_points,
                    _tileable, _free as _seam_free)

CHITIN = surf('hh_chitpan', 256, 256)
GIRDER = surf('hh_chitgir', 256, 64)
CALM = surf('hh_fleshcm', 256, 256)
FLESH = surf('hh_fleshwl', 256, 256)
SKIN = surf('hh_skin', 256, 256)
BONE = surf('hh_bone', 256, 256)
HORN = surf('hh_horn', 128, 256)
BASALT = surf('hh_basraw', 256, 256)
DRESSED = surf('hh_basblk', 256, 256)
FLOOR = surf('hh_chitfl', 256, 256)
OBSIDIAN = surf('hh_obsflr', 256, 256)
CRUST = surf('hh_lavacrt', 256, 256)
GRATE = surf('hh_grate', 128, 128)
FLESH_FLOOR = surf('hh_fleshfl', 256, 256)
IVORY = surf('hh_ivory', 256, 256)          # V-T's smooth ivory (lane V-DL: ribs, tusks, bars instead of the busy bone)
VEINED = surf('hh_fleshvn', 256, 256)       # lane V-DL: darker veined membrane for the big panels (instead of SKIN)
EMBER = surf('hh_obsembr', 256, 256)        # lane V-DL: obsidian floor with faint molten seams
IRIS = surf('hh_iris', 256, 256, fit=True)
JAW = surf('hh_jawdoor', 256, 256, fit=True)
# Hesper's liquids (art/liquids_hesper.yml): the glowing hive ichor, the Gullet's bile and the black tar.
ICHOR = {'texture': 'hh_ichor', 'size': [128, 128], 'liquid': 'liquid'}
BILE = {'texture': 'hh_bile', 'size': [128, 128], 'liquid': 'liquid'}
TAR = {'texture': 'hh_tar', 'size': [128, 128], 'liquid': 'liquid'}
LAVA = {'texture': 'lavatyl', 'size': [128, 128], 'liquid': 'lava'}
# Lane V-DL: a lava fall or pour (art/liquids_hesper.yml lava_hesper_fall: molten, without the pool's crust plates).
FALL = {'texture': 'hh_lavafl', 'size': [128, 128], 'liquid': 'lava', 'flow': 'down'}


def _edges(poly):
    for i in range(len(poly)):
        p0, p1 = poly[i], poly[(i + 1) % len(poly)]
        yield i, p0, p1


def _along(p0, p1):
    ln = math.dist(p0, p1)
    return (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln, ln


def door_spans(rooms, openings):
    """Where each wall opening lies: {room id: [(edge, lo, hi, bottom, top)]}, lo/hi along the edge from its start
    corner, bottom/top above that room's floor. Found as the Studio finds them: the facing parallel walls 1-512 apart
    with the longest shared stretch, the opening's middle at `along` (default 0.5) of it."""
    by = {r['id']: r for r in rooms}
    spans = {r['id']: [] for r in rooms}
    for o in openings:
        if o.get('in') == 'floor':
            continue
        a, b = by[o['from']], by[o['to']]
        best = None
        for i, p0, p1 in _edges(a['outline']):
            ux, uy, ln = _along(p0, p1)
            nx, ny = uy, -ux                         # outward normal of a counter-clockwise outline
            for j, r0, r1 in _edges(b['outline']):
                vx, vy, lb = _along(r0, r1)
                if ux * vx + uy * vy > -0.999:
                    continue
                gap = (r0[0] - p0[0]) * nx + (r0[1] - p0[1]) * ny
                if not 0.5 <= gap <= 512.5:
                    continue
                t0 = (r0[0] - p0[0]) * ux + (r0[1] - p0[1]) * uy
                t1 = (r1[0] - p0[0]) * ux + (r1[1] - p0[1]) * uy
                lo, hi = max(0.0, min(t0, t1)), min(ln, max(t0, t1))
                if hi - lo > 1 and (best is None or hi - lo > best[0]):
                    best = (hi - lo, i, j, lo, hi, p0, (ux, uy), r0, (vx, vy))
        if best is None:
            continue
        _, i, j, lo, hi, p0, (ux, uy), r0, (vx, vy) = best
        width = o['width']
        mid = lo + (hi - lo) * o.get('along', 0.5)
        half = (hi - lo) / 2 if width == 'full' else width / 2
        floor = max(a.get('floor', 0), b.get('floor', 0))
        bottom = floor + o.get('sill', 0)
        height = o.get('apex', o['height'])
        top = min(a['ceiling'], b['ceiling']) if height == 'full' else bottom + height
        spans[a['id']].append((i, mid - half, mid + half, bottom - a.get('floor', 0), top - a.get('floor', 0)))
        # The same stretch seen from the other room, along its own edge.
        px, py = p0[0] + ux * mid, p0[1] + uy * mid
        mid_b = (px - r0[0]) * vx + (py - r0[1]) * vy
        spans[b['id']].append((j, mid_b - half, mid_b + half, bottom - b.get('floor', 0), top - b.get('floor', 0)))
    return spans


def _free(lo, hi, taken, margin=0.0):
    return all(hi + margin <= a or lo - margin >= b for a, b in taken)


# The wall grid (common.wall_grid): kit pieces sit on lines `step` apart counted from the wall's left end (its end
# corner seen from the start corner), where the wall's texture starts; `a` is a place along the wall from its start
# corner, as panel offsets are.
def _grid_up(a, org, step):
    """The first grid line at or past `a` (grid lines at `org - k * step`: common.wall_line)."""
    return org - math.floor(round((org - a) / step, 6)) * step


def _grid_down(a, org, step):
    """The last grid line at or before `a`."""
    return org - math.ceil(round((org - a) / step, 6)) * step


def _grid_near(a, org, step):
    """The grid line nearest `a`."""
    return org - round(round((org - a) / step, 6)) * step


def _half_grid(a, org, step):
    """The middle of the grid module that holds `a`."""
    return org - (math.floor(round((org - a) / step, 6)) + 0.5) * step


def pier_shape(width, height, waist=0.5, narrow=0.55, whole_waist=False):
    """A pier about `width` wide and `height` tall laid out on its own picture module (near width / round(width /
    GRID), so a 96 pier keeps its width): whole modules across and up. Returns (width, narrow width, waist height,
    picture scale). `whole_waist`: the waist on a module line too (a lower block of another surface ends whole)."""
    n_u = max(1, round(width / GRID))
    n_v = max(1, round(height / (width / n_u)))
    m = height / n_v
    wide = q(n_u * m)
    thin = wide - 2 * q(wide * (1 - narrow) / 2)
    h1 = q(height * waist)
    if whole_waist and n_v > 1:
        h1 = q(min(max(1, round(height * waist / m)), n_v - 1) * m)
    return wide, thin, h1, m / GRID


def pier_surfaces(surface, wide, narrow, h1, height, scale, base=None):
    """The front surfaces (lower block, upper block) of a pier from pier_shape: the picture continues from the lower
    block into the upper one, v counted from the pier's foot. `base`: another surface for the lower block."""
    lower = base or surface
    if not _tileable(lower) or _seam_free(lower):
        low = lower
    else:
        sc = scale if any(module(lower['texture'], lower['size'])) else 1.0
        low = lay_surface(lower, sc, 0, -h1 / sc)
    if not _tileable(surface) or _seam_free(surface):
        return low, surface
    sc = scale if any(module(surface['texture'], surface['size'])) else 1.0
    return low, lay_surface(surface, sc, (wide - narrow) / 2 / sc, -height / sc)


def hive_bays(room, spans, bay=384, pier=(96, 40), panel=CALM, frieze=64, band=64, frame=24, skip=(),
              pier_surface=CHITIN, flank=BONE, waist=0.5, panel_inset=24, panel_top=None, min_length=200,
              piers=True, panels=True, pier_base=None, split=False, panel_alt=None, frame_surface=GIRDER,
              frieze_surface=GIRDER):
    """The MM6 Hive wall on every straight wall of `room` (its theme's wall should be chitin plates, its band basalt).
    Returns the pier positions [(edge, along, x, y, inward normal angle)] for ribs. `pier`: width along the wall and
    depth; `band`: the theme band's height at the foot (panels start above it); `frame`: girder strips above and
    under each flesh panel; `panel_top`: the panels' top above the floor (default under the frieze, leaving a course of
    chitin plates). Lane KD2's options, off by default: `pier_base` the surface of each pier's lower block (a basalt
    base); `split` cuts a bay's panel round the openings in it instead of leaving the bay bare; `panel_alt` the panel
    of every other bay. `frame_surface`, `frieze_surface`: the trims of the panels and under the ceiling.

    Tiling (lane KT): everything sits on the wall's grid (common.wall_grid, the module of the wall's plates, which the
    seam pass scales the wall's texture to): piers stand on the middles of grid modules, panel sides fall on the grid
    line half a module from each pier's middle (`panel_inset` rounds to whole modules), a doorway in a bay cuts its
    panel round it (as `split`), and each pier is whole picture modules across and up (`pier_shape`). A wall where no pier stands keeps its panels as laid before the grid (the seam pass frames
    them)."""
    poly = room['outline']
    floor = room.get('floor', 0)
    height = room['ceiling'] - floor
    top = height - frieze
    walls = room.setdefault('walls', [])
    platforms = room.setdefault('platforms', [])
    holes = spans.get(room['id'], [])
    sloped = 'slope' in room
    out = []
    pw, pd = pier
    ptop = panel_top if panel_top is not None else max(band + 2 * frame + 64, top - 96)
    for i, p0, p1 in _edges(poly):
        if i in skip:
            continue
        ux, uy, ln = _along(p0, p1)
        if ln < min_length:
            continue
        step, org = wall_line(poly, i)
        step = step or GRID
        taken = [(lo, hi) for e, lo, hi, _, _ in holes if e == i]
        # Panels already on this wall (an exit's jambs and head) are kept clear like openings.
        laid = [(lo, hi, b, t) for w in walls if w['wall'] == i or (isinstance(w['wall'], str)
                                                                    and wall_index(poly, w['wall']) == i)
                for lo, hi, b, t in wall_rects(poly, {**w, 'wall': i})]
        taken += [(lo, hi) for lo, hi, b, t in laid]
        holes = holes + [(i, lo, hi, max(b, 0) if b > -1e8 else 0, t if t < 1e8 else height)
                         for lo, hi, b, t in laid]
        panels_out = []
        if frieze and not sloped:
            # The frieze runs the wall's length, broken round openings that reach it.
            cuts = sorted((lo, hi) for e, lo, hi, b, t in holes if e == i and t >= top - 16)
            x = 0.0
            for lo, hi in cuts + [(ln, ln)]:
                if lo - x >= 16:
                    panels_out.append({'offset': q(x), 'length': q(lo) - q(x), 'bottom': top, 'height': frieze,
                                       'surface': frieze_surface})
                x = max(x, hi)
        n = max(1, round(ln / bay))
        # Pier centres on the middles of grid modules, as near the even division as the grid allows.
        bounds = []
        for k in range(1, n):
            s = _half_grid(k * ln / n, org, step)
            if step / 2 <= s <= ln - step / 2 and (not bounds or s - bounds[-1] >= 2 * step):
                bounds.append(s)
        nx, ny = -uy, ux                              # inward normal
        a_deg = math.degrees(math.atan2(uy, ux))
        ht = q(top - 8)
        wide, narrow, h1, pscale = pier_shape(pw, ht, waist, whole_waist=pier_base is not None)
        placed = []
        if piers and not sloped:
            front_lo, front_hi = pier_surfaces(pier_surface, wide, narrow, h1, ht, pscale, pier_base)
            for s in bounds:
                if not _free(s - wide / 2, s + wide / 2, taken, 24):
                    continue
                placed.append(s)
                cx = p0[0] + ux * s + nx * (pd / 2 + 1)
                cy = p0[1] + uy * s + ny * (pd / 2 + 1)
                facing = round(a_deg % 180, 2)
                platforms.append({'at': [q(cx), q(cy)], 'size': [wide, pd], 'top_size': [narrow, pd], 'rise': h1,
                                  'facing': facing, 'surface': front_lo, 'end_surface': flank,
                                  'top_surface': pier_surface})
                platforms.append({'at': [q(cx), q(cy)], 'size': [narrow, pd], 'top_size': [wide, pd], 'base': h1,
                                  'rise': ht - h1, 'facing': facing, 'surface': front_hi,
                                  'end_surface': flank, 'top_surface': pier_surface})
                out.append((i, s, cx, cy, math.atan2(ny, nx)))
        if panels and not placed:
            # A wall without piers keeps the bays and panels it had before the grid (KD/KD2's texture share): the
            # seam pass frames the panels' sides where they cut the wall's plates.
            even = [k * ln / n for k in range(1, n)]
            marks = [0.0] + even + [ln]
            for k in range(len(marks) - 1):
                lo = marks[k] + (pw / 2 if k > 0 else 0) + panel_inset
                hi = marks[k + 1] - (pw / 2 if k + 1 < len(marks) - 1 else 0) - panel_inset
                if k == 0:
                    lo = marks[0] + panel_inset + 24
                if k + 1 == len(marks) - 1:
                    hi = marks[-1] - panel_inset - 24
                surface = panel_alt if panel_alt is not None and k % 2 else panel
                if split:
                    cuts = sorted((a - 16, b + 16) for e, a, b, ob, ot in holes
                                  if e == i and (sloped or (ob < ptop + frame and ot > band)))
                    pieces, x = [], lo
                    for a, b in cuts + [(hi, hi)]:
                        if min(a, hi) - x >= 96:
                            pieces.append((x, min(a, hi)))
                        x = max(x, b)
                else:
                    pieces = [(lo, hi)] if hi - lo >= 96 and _free(lo, hi, taken, 16) else []
                for lo, hi in pieces:
                    lo, hi = q(lo), q(hi)
                    if sloped:
                        panels_out.append({'offset': lo, 'length': hi - lo, 'surface': surface})
                        continue
                    b0 = band + frame
                    panels_out.append({'offset': lo, 'length': hi - lo, 'bottom': band, 'height': frame,
                                       'surface': frame_surface})
                    panels_out.append({'offset': lo, 'length': hi - lo, 'bottom': b0, 'height': ptop - b0,
                                       'surface': surface})
                    panels_out.append({'offset': lo, 'length': hi - lo, 'bottom': ptop, 'height': frame,
                                       'surface': frame_surface})
        elif panels:
            edges = [0.0] + bounds + [ln]
            inset = round(panel_inset / step) * step
            for k in range(len(edges) - 1):
                # Panel sides on grid lines: the first line past the pier's middle (half a module on, at the pier's
                # side or under it), or the line nearest the corner's margin; a whole-module inset more if asked.
                lo = (edges[k] + step / 2 if k > 0 else _grid_near(24 + panel_inset, org, step)) + inset
                hi = (edges[k + 1] - step / 2 if k + 1 < len(edges) - 1
                      else _grid_near(ln - 24 - panel_inset, org, step)) - inset
                surface = panel_alt if panel_alt is not None and k % 2 else panel
                # A doorway inside the bay cuts the panel round it instead of dropping the bay's panel.
                if split or not _free(lo, hi, taken, 16):
                    # The bay's panel in the pieces the openings leave (an opening below or above it does not cut).
                    cuts = sorted((a - 16, b + 16) for e, a, b, ob, ot in holes
                                  if e == i and (sloped or (ob < ptop + frame and ot > band)))
                    pieces, x = [], lo
                    for a, b in cuts + [(hi, hi)]:
                        end = _grid_down(min(a, hi), org, step)
                        if end - x >= max(96, step) - 2:
                            pieces.append((x, end))
                        x = max(x, _grid_up(b, org, step))
                else:
                    pieces = [(lo, hi)] if hi - lo >= max(96, step) - 2 and _free(lo, hi, taken, 16) else []
                for lo, hi in pieces:
                    lo, hi = q(lo), q(hi)
                    if sloped:
                        panels_out.append({'offset': lo, 'length': hi - lo, 'surface': surface})
                        continue
                    b0 = band + frame
                    panels_out.append({'offset': lo, 'length': hi - lo, 'bottom': band, 'height': frame,
                                       'surface': frame_surface})
                    panels_out.append({'offset': lo, 'length': hi - lo, 'bottom': b0, 'height': ptop - b0,
                                       'surface': surface})
                    panels_out.append({'offset': lo, 'length': hi - lo, 'bottom': ptop, 'height': frame,
                                       'surface': frame_surface})
        if panels_out:
            walls.append({'wall': i, 'panels': panels_out})
    return out


def rib_vault(room, rise, ribs_at, axis='y', gap=128, scale=0.3, width=56, depth=40, spring=96, surface=None,
              ceiling_surface=None, edge=None, bounds=None, ribs=True):
    """A hipped vault over a rectangular room: the ceiling rises `rise` over the middle, leaning in across `axis`'s
    other direction (axis 'y': the ridge runs north-south, the ribs east-west). `ribs_at`: positions along the ridge
    axis where bone ribs cross, springing from the walls `spring` under the ceiling (on the piers) and following the
    vault up and over. Lane V-DL (LOOK_BACKLOG #1): the ribs' default is smooth ivory, not the busy bone weave."""
    surface = surface or IVORY
    xs = [p[0] for p in room['outline']]
    ys = [p[1] for p in room['outline']]
    # `bounds` (x0, x1, y0, y1): the walls the ribs spring from, for a room that is not a rectangle (an octagon's
    # straight sides).
    x0, x1, y0, y1 = bounds or (min(xs), max(xs), min(ys), max(ys))
    c = room['ceiling']
    level = {'outline': rect(x0 + gap, y0 + gap, x1 - gap, y1 - gap), 'ceiling': c + rise,
             'top_scale': [scale, 1] if axis == 'y' else [1, scale]}
    if ceiling_surface:
        level['surface'] = ceiling_surface
    if edge:
        level['edge'] = edge
    room.setdefault('ceiling_levels', []).append(level)
    if not ribs:
        # Lane V-DL: the vault alone; the gen hangs curved rib decorations under it (maps/vdl.py).
        return
    beams = room.setdefault('beams', [])
    lo, hi = (x0, x1) if axis == 'y' else (y0, y1)
    span = hi - lo - 2 * gap
    top_half = span * scale / 2
    mid = (lo + hi) / 2
    pad = 10
    for t in ribs_at:
        def pt(u):
            return [q(u), q(t)] if axis == 'y' else [q(t), q(u)]
        for sgn in (-1, 1):
            wall_u = mid + sgn * ((hi - lo) / 2 - 2)
            edge_u = mid + sgn * ((hi - lo) / 2 - gap)
            ridge_u = mid + sgn * top_half
            # wall -> under the flat border, then up the leaning side to the ridge's flat top
            beams.append({'path': [pt(wall_u), pt(edge_u)], 'width': width, 'depth': depth,
                          'bottom': c - spring, 'bottom_end': c - depth - pad, 'surface': surface})
            beams.append({'path': [pt(edge_u), pt(ridge_u)], 'width': width, 'depth': depth,
                          'bottom': c - depth - pad, 'bottom_end': c + rise - depth - pad, 'surface': surface})
        beams.append({'path': [pt(mid - top_half), pt(mid + top_half)], 'width': width, 'depth': depth,
                      'bottom': c + rise - depth - pad, 'surface': surface})


def dome_ribs(centre, radius, sides, wall_top, apex, top_scale, surface=None, width=56, depth=44, spring=160,
              count=None, start_angle=90.0, crown=True):
    """Bone ribs from a polygon room's walls up its whole-ceiling cone (`ceiling_levels: [{ceiling: apex, top_scale}]`)
    to the flat crown, one per side middle (or `count` evenly), each springing `spring` under the wall top; with a
    ring under the crown's edge. (Default surface smooth ivory, lane V-DL.)"""
    surface = surface or IVORY
    ap = radius * math.cos(math.pi / sides)
    top_r = ap * top_scale
    pad = 12
    beams = []
    count = count or sides

    def z_at(r):
        return wall_top + (apex - wall_top) * (ap - r) / (ap - top_r)
    for k in range(count):
        a = math.radians(start_angle + k * 360.0 / count)
        # The rib's stretches exactly on one line (whole-unit points): one plane, so its picture runs on.
        (p_wall, p_edge, p_top), (r_wall, r_edge, r_top) = ray_points(centre, a, (ap - 4, ap - 24, top_r + 20))
        beams.append({'path': [p_wall, p_edge],
                      'width': width, 'depth': depth, 'bottom': q(wall_top - spring),
                      'bottom_end': q(z_at(r_edge) - depth - pad), 'surface': surface})
        beams.append({'path': [p_edge, p_top],
                      'width': width, 'depth': depth, 'bottom': q(z_at(r_edge) - depth - pad),
                      'bottom_end': q(z_at(r_top) - depth - pad), 'surface': surface})
    if crown:
        ring = ngon(centre, top_r / math.cos(math.pi / sides) - 4, sides)
        for k in range(sides):
            beams.append({'path': [ring[k], ring[(k + 1) % sides]], 'width': 40, 'depth': 32,
                          'bottom': q(apex - 32 - pad - 40), 'surface': surface})
    return beams


def ngon_piers(room, centre, radius, sides, pier=(112, 48), frieze=64, pier_surface=CHITIN, flank=BONE, skip=()):
    """Waisted chitin piers at the middle of each side of a polygon room (not on the sides in `skip`), whole picture
    modules across and up (`pier_shape`)."""
    ap = radius * math.cos(math.pi / sides)
    floor = room.get('floor', 0)
    top = room['ceiling'] - floor - frieze
    pw, pd = pier
    ht = q(top - 8)
    for k in range(sides):
        if k in skip:
            continue
        a = math.radians(90.0 + k * 360.0 / sides)
        r = ap - pd / 2 - 1
        cx, cy = centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)
        facing = round((math.degrees(a) + 90.0) % 180, 2)
        # A tapering block on a slanting side cannot keep its faces flat on whole units: a wide plinth and a narrower
        # shaft instead (a stepped pier); square sides keep the waisted taper.
        square = abs(facing % 90) < 0.01
        wide, narrow, h1, scale = pier_shape(pw, ht, 0.5 if square else 0.3, 0.6)
        front_lo, front_hi = pier_surfaces(pier_surface, wide, narrow, h1, ht, scale)
        lower = {'at': [q(cx), q(cy)], 'size': [wide, pd], 'rise': h1, 'facing': facing, 'surface': front_lo,
                 'end_surface': flank, 'top_surface': pier_surface}
        upper = {'at': [q(cx), q(cy)], 'size': [narrow, pd], 'base': h1, 'rise': ht - h1, 'facing': facing,
                 'surface': front_hi, 'end_surface': flank, 'top_surface': pier_surface}
        if square:
            lower['top_size'] = [narrow, pd]
            upper['top_size'] = [wide, pd]
        room.setdefault('platforms', []).extend([lower, upper])


def ngon_side_index(sides, angle_deg):
    """Index of the side of `ngon(c, r, sides)` (flat=90) whose outward normal is at angle_deg."""
    return round(((angle_deg - 90.0) % 360) / (360.0 / sides)) % sides


def horn(at, height=280, base=72, surface=HORN, foot=0):
    """A tusk or horn spike: a tapering lower block and a sharp upper one. Lane V-DL (LOOK_BACKLOG #7): hh_horn's
    ivory-to-black picture repeated up a short tusk read as a barber pole, so a horn asked in hh_horn is smooth ivory
    (curved tusks are hh_dungeon_vdl's decorations, maps/vdl.py)."""
    if surface == HORN:
        surface = IVORY
    h1 = q(height * 0.45)
    return [{'at': at, 'size': [base, base], 'top_size': [q(base * 0.6), q(base * 0.6)], 'base': foot, 'rise': h1,
             'surface': surface, 'top_surface': surface},
            {'at': at, 'size': [q(base * 0.6), q(base * 0.6)], 'top_size': [6, 6], 'base': foot + h1,
             'rise': height - h1, 'surface': surface, 'top_surface': surface}]


def arch(o, apex_extra=96):
    """A pointed Hive arch over a plain opening (not a door's)."""
    if o.get('height') not in (None, 'full'):
        o['shape'] = 'arch'
        o['apex'] = o['height'] + apex_extra
    return o
